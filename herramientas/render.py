import os, sys, math, subprocess, re
from PIL import Image, ImageDraw, ImageFont
import importlib.util
# Uso: python3 render.py <guiones/loteN.py> <carpeta_salida> [preview|full] [slugs...]
_spec = importlib.util.spec_from_file_location("guion", sys.argv[1])
_mod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_mod)
VIDEOS = _mod.VIDEOS
BEAT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "beat.wav")

W, H, FPS = 1080, 1920, 30
BG = (13, 15, 18)
FG = (244, 245, 247)
MUTED = (150, 158, 172)
ACC = (200, 255, 61)
GRID = (40, 44, 52)
BRAND = "CIENCIA DEL FIERRO"
FD = "/usr/share/fonts/opentype/inter/"
def F(name, size): return ImageFont.truetype(FD + name, size)
F_HOOK = F("InterDisplay-Black.otf", 104) if os.path.exists(FD+"InterDisplay-Black.otf") else F("InterDisplay-Bold.otf", 104)
F_TITLE = F("InterDisplay-Bold.otf", 80)
F_BODY = F("Inter-Medium.otf", 50)
F_KICK = F("Inter-Bold.otf", 34)
F_SMALL = F("Inter-Medium.otf", 32)
F_REF = F("Inter-Regular.otf", 34)
F_BRAND = F("Inter-Bold.otf", 30)
F_NUM = F("InterDisplay-Bold.otf", 64)

X0, XMAX = 90, 930          # keep clear of TikTok's right-side buttons
MAXW = XMAX - X0

def tokens(text):
    """split into (word, accent, newline_before) honoring *accent* and \n"""
    out, acc = [], False
    for li, line in enumerate(text.split("\n")):
        for wi, w in enumerate(line.split(" ")):
            if not w: continue
            a_start = w.startswith("*")
            if a_start: acc = True; w = w[1:]
            a_end = "*" in w
            w = w.replace("*", "")
            out.append((w, acc, li > 0 and wi == 0))
            if a_end: acc = False
    return out

def layout(text, font, maxw, lh):
    toks = tokens(text)
    sp = font.getlength(" ")
    lines, cur, cw = [], [], 0
    for w, a, nl in toks:
        ww = font.getlength(w)
        if cur and (nl or cw + sp + ww > maxw):
            lines.append(cur); cur, cw = [], 0
        cur.append((w, a, ww)); cw += (sp if len(cur) > 1 else 0) + ww
    if cur: lines.append(cur)
    return lines, sp

def text_layer(text, font, color, lh, maxw=MAXW, acc=ACC, align="left"):
    lines, sp = layout(text, font, maxw, lh)
    asc, desc = font.getmetrics()
    h = lh * (len(lines) - 1) + asc + desc + 10
    im = Image.new("RGBA", (maxw, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, ln in enumerate(lines):
        lw = sum(x[2] for x in ln) + sp * (len(ln) - 1)
        x = (maxw - lw) / 2 if align == "center" else 0
        for w, a, ww in ln:
            d.text((x, i * lh), w, font=font, fill=acc if a else color)
            x += ww + sp
    return im

def brand_layer(idx, n):
    im = Image.new("RGBA", (W, 280), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([X0, 212, X0 + 14, 226], fill=ACC)
    d.text((X0 + 30, 202), BRAND, font=F_BRAND, fill=FG)
    s = f"{idx}/{n}"
    d.text((XMAX - F_BRAND.getlength(s), 202), s, font=F_BRAND, fill=MUTED)
    return im

def bg_image():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    # subtle accent glow top-right
    for r in range(600, 0, -12):
        t = 1 - r / 600
        c = tuple(int(BG[k] + (ACC[k] - BG[k]) * 0.07 * t) for k in range(3))
        d.ellipse([W - 150 - r, 200 - r, W - 150 + r, 200 + r], fill=c)
    return im

BG_IM = bg_image()

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3

# ---- scene builders: return list of (layer, x, y, delay) and optional animator ----
def build_scene(sc):
    L = []  # (img, x, y, delay)
    anim = None
    y = 380
    t = sc["type"]
    if t == "hook":
        tl = text_layer(sc["title"], F_HOOK, FG, 122)
        y = 560
        L.append((tl, X0, y, 0.0)); y += tl.height + 50
        bar = Image.new("RGBA", (120, 10), ACC + (255,))
        L.append((bar, X0, y, 0.25)); y += 50
        L.append((text_layer(sc["body"], F_BODY, MUTED, 66), X0, y, 0.35))
    elif t == "text":
        L.append((text_layer(sc["kicker"], F_KICK, ACC, 44), X0, y, 0.0)); y += 80
        tl = text_layer(sc["title"], F_TITLE, FG, 96)
        L.append((tl, X0, y, 0.12)); y += tl.height + 50
        L.append((text_layer(sc["body"], F_BODY, (210, 214, 222), 72), X0, y, 0.3))
    elif t in ("bars", "curve"):
        L.append((text_layer(sc["kicker"], F_KICK, ACC, 44), X0, y, 0.0)); y += 80
        tl = text_layer(sc["title"], F_TITLE, FG, 96)
        L.append((tl, X0, y, 0.12)); y += tl.height + 60
        chart_y = y
        chart_h = 620
        note = text_layer(sc["note"], F_SMALL, MUTED, 46)
        L.append((note, X0, chart_y + chart_h + 50, 0.9))
        anim = ("bars" if t == "bars" else "curve", sc, chart_y, chart_h)
    elif t == "list":
        # sc["items"] = [["Ejercicio", "3x6-10", "CAL"|"GYM"], ...]
        L.append((text_layer(sc["kicker"], F_KICK, ACC, 44), X0, y, 0.0)); y += 80
        tl = text_layer(sc["title"], F_TITLE, FG, 96)
        L.append((tl, X0, y, 0.12)); y += tl.height + 40
        for i, (name, dose, tag) in enumerate(sc["items"]):
            row = Image.new("RGBA", (MAXW, 104), (0, 0, 0, 0)); d = ImageDraw.Draw(row)
            d.rounded_rectangle([0, 0, MAXW, 92], radius=18, fill=(28, 31, 38, 255))
            tc = ACC if tag == "CAL" else (120, 200, 255)
            tw = F_SMALL.getlength(tag) + 28
            d.rounded_rectangle([20, 26, 20 + tw, 66], radius=10, outline=tc, width=3)
            d.text((34, 28), tag, font=F_SMALL, fill=tc)
            d.text((44 + tw, 20), name, font=F_BODY, fill=FG)
            d.text((MAXW - 24 - F_BODY.getlength(dose), 20), dose, font=F_BODY, fill=ACC)
            L.append((row, X0, y, 0.2 + 0.1 * i)); y += 108
        if sc.get("note"):
            L.append((text_layer(sc["note"], F_SMALL, MUTED, 46), X0, y + 20, 0.3 + 0.1 * len(sc["items"])))
    elif t == "cite":
        L.append((text_layer("REFERENCIAS", F_KICK, ACC, 44), X0, y, 0.0)); y += 90
        for i, r in enumerate(sc["refs"]):
            rl = text_layer(r, F_REF, (210, 214, 222), 48)
            L.append((rl, X0, y, 0.1 + 0.12 * i)); y += rl.height + 40
        L.append((text_layer("Revisa siempre la fuente original. Contenido educativo, no sustituye asesoría profesional.", F_SMALL, MUTED, 44), X0, y + 20, 0.5))
    elif t == "cta":
        y = 640
        tl = text_layer(sc["title"], F_HOOK, FG, 122)
        L.append((tl, X0, y, 0.0)); y += tl.height + 60
        L.append((text_layer(sc["body"], F_BODY, MUTED, 66), X0, y, 0.3))
    return L, anim

def draw_bars(d, sc, top, h, p):
    bars = sc["bars"]; dec = sc.get("dec", 1); unit = sc.get("unit", "")
    mx = max(b[1] for b in bars) * 1.15
    n = len(bars)
    slot = h / n
    bh = min(110, slot - 120)
    for i, (lab, val, sub) in enumerate(bars):
        yy = top + i * slot
        d.text((X0, yy), lab, font=F_BODY, fill=FG)
        d.text((XMAX - F_SMALL.getlength(sub), yy + 14), sub, font=F_SMALL, fill=MUTED)
        by = yy + 78
        d.rounded_rectangle([X0, by, XMAX, by + bh], radius=14, fill=GRID)
        g = ease((p - 0.25 - 0.15 * i) / 0.9)
        wv = (XMAX - X0) * (val / mx) * g
        if wv > 28:
            d.rounded_rectangle([X0, by, X0 + wv, by + bh], radius=14, fill=ACC if i == 0 else (120, 200, 255) if n == 2 else ACC)
        if g > 0.05:
            s = ("+" if unit else "") + f"{val * g:.{dec}f}{unit}"
            tw = F_NUM.getlength(s)
            tx = X0 + wv - tw - 24 if wv > tw + 60 else X0 + wv + 20
            col = BG if wv > tw + 60 else FG
            d.text((tx, by + (bh - 64) / 2 - 6), s, font=F_NUM, fill=col)

def draw_curve(d, sc, top, h, p):
    x0, x1 = X0 + 60, XMAX - 10
    y0, y1 = top + h - 70, top + 10
    d.line([x0, y1, x0, y0, x1, y0], fill=(90, 96, 108), width=4)
    d.text((x0, y0 + 18), sc["xlabel"], font=F_SMALL, fill=MUTED)
    lab = Image.new("RGBA", (500, 50), (0, 0, 0, 0))
    ImageDraw.Draw(lab).text((0, 0), sc["ylabel"], font=F_SMALL, fill=MUTED)
    g = ease((p - 0.2) / 1.2)
    N = 120
    def pts(fn):
        out = []
        for k in range(int(N * g) + 1):
            u = k / N
            out.append((x0 + u * (x1 - x0), y0 - fn(u) * (y0 - y1) * 0.9))
        return out
    shp = sc["shape"]
    if shp == "log":
        P = pts(lambda u: math.log1p(9 * u) / math.log(10))
        if len(P) > 1: d.line(P, fill=ACC, width=10, joint="curve")
    elif shp == "plateau":
        bp = 0.55
        P = pts(lambda u: (u / bp) if u < bp else 1.0)
        if len(P) > 1: d.line(P, fill=ACC, width=10, joint="curve")
        bx = x0 + bp * (x1 - x0)
        if g > bp:
            for yy in range(int(y1), int(y0), 26):
                d.line([bx, yy, bx, yy + 12], fill=FG, width=3)
            d.text((bx + 20, y1 + 110), "1.62 g/kg", font=F_NUM, fill=FG)
    elif shp == "dual":
        P = pts(lambda u: 0.35 + 0.6 * u)
        Q = pts(lambda u: 0.35 + 0.05 * u)
        if len(Q) > 1: d.line(Q, fill=(150, 158, 172), width=10)
        if len(P) > 1: d.line(P, fill=ACC, width=10)
    return lab, (X0 - 10, int((y0 + y1) / 2 - F_SMALL.getlength(sc["ylabel"]) / 2) - 250)

def alpha_mul(img, f):
    if f >= 1: return img
    a = img.getchannel("A").point(lambda v: int(v * f))
    out = img.copy(); out.putalpha(a); return out

def frame(L, anim, t, brand):
    im = BG_IM.copy()
    im.paste(brand, (0, 0), brand)
    for img, x, y, dl in L:
        e = ease((t - dl) / 0.5)
        if e <= 0: continue
        lay = alpha_mul(img, e)
        im.paste(lay, (x, int(y + (1 - e) * 40)), lay)
    if anim:
        d = ImageDraw.Draw(im)
        kind, sc, top, h = anim
        if kind == "bars": draw_bars(d, sc, top, h, t)
        else:
            lab, pos = draw_curve(d, sc, top, h, t)
            r = lab.rotate(90, expand=True)
            im.paste(r, (pos[0], pos[1]), r)
    return im

def duration(sc):
    words = len(re.sub(r"[*\n]", " ", " ".join(str(v) for k, v in sc.items() if k in ("title", "body", "note", "kicker"))).split())
    if sc["type"] == "cite": words = 18 * len(sc["refs"]) // 2 + 8
    if sc["type"] in ("bars", "curve"): words += 10
    if sc["type"] == "list": words += 4 * len(sc["items"])
    return round(max(4.5, 2.2 + words / 3.4), 2)

def render_video(v, outdir, only_preview=False):
    scenes = v["scenes"]
    durs = [duration(s) for s in scenes]
    total = sum(durs)
    if total < 66:  # Creator Rewards needs > 1 min
        k = 66 / total; durs = [round(d * k, 2) for d in durs]
    n = len(scenes)
    parts = []
    for i, (sc, du) in enumerate(zip(scenes, durs)):
        L, anim = build_scene(sc)
        brand = brand_layer(i + 1, n)
        if only_preview:
            frame(L, anim, 3.0, brand).save(f"{outdir}/{v['slug']}_s{i+1}.jpg", quality=90)
            continue
        part = f"{outdir}/{v['slug']}_p{i:02d}.mp4"; tmp = part + ".tmp.mp4"
        nf = int(round(du * FPS)); anim_frames = int(2.2 * FPS)
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp]
        pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        last = None
        for f in range(nf):
            tt = f / FPS
            if f < anim_frames:
                im = frame(L, anim, tt, brand)
                # fade out last 0.25s handled below
                last = im.tobytes()
            if f >= nf - 6:
                im2 = Image.blend(Image.frombytes("RGB", (W, H), last), BG_IM, (f - (nf - 6)) / 6 * 0.85)
                pr.stdin.write(im2.tobytes())
            else:
                pr.stdin.write(last)
        pr.stdin.close(); rc = pr.wait()
        if rc != 0: raise SystemExit("ffmpeg failed")
        os.replace(tmp, part); parts.append(part)
    if only_preview: return
    lst = f"{outdir}/{v['slug']}_list.txt"
    with open(lst, "w") as fh:
        for p in parts: fh.write(f"file '{os.path.abspath(p)}'\n")
    silent = f"{outdir}/{v['slug']}_silent.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent], check=True)
    total = sum(durs)
    final = f"{outdir}/{v['slug']}.mp4"; tmp = final + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-stream_loop", "-1", "-i", BEAT,
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-af", f"afade=t=out:st={total-1.5:.2f}:d=1.5", "-t", f"{total:.2f}", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, final)
    for p in parts: os.remove(p)
    os.remove(silent); os.remove(lst)
    print(v["slug"], f"{total:.1f}s")

if __name__ == "__main__":
    out = sys.argv[2]; mode = sys.argv[3] if len(sys.argv) > 3 else "full"
    sel = sys.argv[4:] or [v["slug"] for v in VIDEOS]
    os.makedirs(out, exist_ok=True)
    for v in VIDEOS:
        if v["slug"] in sel or any(v["slug"].startswith(x) for x in sel):
            render_video(v, out, only_preview=(mode == "preview"))
