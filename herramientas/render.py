import os, sys, math, subprocess, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import importlib.util
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ejercicios import draw_exercise, EX as EJERCICIOS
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
F_GIANT = F("InterDisplay-Black.otf", 300) if os.path.exists(FD+"InterDisplay-Black.otf") else F("InterDisplay-Bold.otf", 300)
F_STAT = F("InterDisplay-Black.otf", 230) if os.path.exists(FD+"InterDisplay-Black.otf") else F("InterDisplay-Bold.otf", 230)
F_CARD = F("InterDisplay-Bold.otf", 64)
F_TIP = F("Inter-Medium.otf", 40)
F_SUB = F("Inter-ExtraBold.otf", 70)
VOZ_T0 = 0.35                 # la voz empieza tras la entrada del narrador
HOST_K, HOST_TOP = 0.5, 410  # escala y altura de la cabeza del narrador
SUB_Y, SUB_W, SUB_LH = 1370, 800, 86
F_CD = F("InterDisplay-Black.otf", 150) if os.path.exists(FD+"InterDisplay-Black.otf") else F("InterDisplay-Bold.otf", 150)
RED = (255, 84, 84)
BLUE = (120, 200, 255)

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

def kicker_pill(text):
    tw = F_KICK.getlength(text)
    im = Image.new("RGBA", (int(tw) + 56, 62), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, 61], radius=31, fill=(20, 23, 29, 235), outline=ACC + (255,), width=3)
    d.text((28, 11), text, font=F_KICK, fill=ACC)
    return im


def host_text(sc):
    if sc.get("say"):
        return sc["say"]
    t = (sc.get("title") or "").strip()
    if t and t[-1] not in ".!?…:":
        t += "."
    return (t + " " + (sc.get("body") or "")).strip()


_SUBS = {}


def sub_image(words, hi):
    """Subtítulo estilo TikTok: blanco con borde negro; la palabra que se está diciendo va en lima."""
    key = (words, hi)
    if key in _SUBS:
        return _SUBS[key]
    sp = F_SUB.getlength(" ")
    lines, cur = [], []
    for i, w in enumerate(words):
        test = " ".join(words[j] for j in cur + [i])
        if cur and F_SUB.getlength(test) > SUB_W:
            lines.append(cur); cur = [i]
        else:
            cur.append(i)
    lines.append(cur)
    h = SUB_LH * len(lines) + 40
    im = Image.new("RGBA", (W, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for li, ln in enumerate(lines):
        ws = [F_SUB.getlength(words[j]) for j in ln]
        x = (W - sum(ws) - sp * (len(ln) - 1)) / 2
        for j, ww in zip(ln, ws):
            d.text((x, 14 + li * SUB_LH), words[j], font=F_SUB, fill=ACC if j == hi else (255, 255, 255),
                   stroke_width=9, stroke_fill=(8, 8, 10))
            x += ww + sp
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(10)).point(lambda v: v * 0.6))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.alpha_composite(sh, (0, 6)); out.alpha_composite(im)
    if len(_SUBS) > 400:
        _SUBS.clear()
    _SUBS[key] = out
    return out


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

def pill_layer(text, color):
    w = int(F_KICK.getlength(text) + 56)
    im = Image.new("RGBA", (w, 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, 69], radius=35, fill=color)
    d.text((w / 2, 35), text, font=F_KICK, fill=BG, anchor="mm")
    return im

def card_layer(label, sub):
    im = Image.new("RGBA", (MAXW, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, MAXW - 1, 199], radius=26, fill=(28, 31, 38, 255))
    d.text((40, 38), label, font=F_CARD, fill=FG)
    d.text((40, 125), sub, font=F_SMALL, fill=MUTED)
    return im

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
        chart_h = max(620, 200 * len(sc["bars"])) if t == "bars" else 620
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
            fn, avail = F_BODY, MAXW - 24 - F_BODY.getlength(dose) - (44 + tw) - 22
            while fn.getlength(name) > avail and fn.size > 30:      # nombre largo: se achica en vez de chocar con la dosis
                fn = ImageFont.truetype(fn.path, fn.size - 2)
            d.text((44 + tw, 20 + (F_BODY.size - fn.size) * 0.6), name, font=fn, fill=FG)
            d.text((MAXW - 24 - F_BODY.getlength(dose), 20), dose, font=F_BODY, fill=ACC)
            L.append((row, X0, y, 0.2 + 0.1 * i)); y += 108
        if sc.get("note"):
            L.append((text_layer(sc["note"], F_SMALL, MUTED, 46), X0, y + 20, 0.3 + 0.1 * len(sc["items"])))
    elif t == "hook2":
        # gancho cinético: palabras aparecen una por una
        lines, sp = layout(sc["title"], F_HOOK, MAXW, 122)
        y = 560; k = 0
        for li, ln in enumerate(lines):
            x = X0
            for w, a, ww in ln:
                wi = Image.new("RGBA", (int(ww) + 4, 140), (0, 0, 0, 0))
                ImageDraw.Draw(wi).text((0, 0), w, font=F_HOOK, fill=ACC if a else FG)
                L.append((wi, int(x), y + li * 122, 0.16 * k)); k += 1
                x += ww + sp
        y += len(lines) * 122 + 40
        bar = Image.new("RGBA", (120, 10), ACC + (255,))
        L.append((bar, X0, y, 0.16 * k)); y += 50
        L.append((text_layer(sc["body"], F_BODY, MUTED, 66), X0, y, 0.16 * k + 0.15))
    elif t == "myth":
        pill = pill_layer(sc.get("label", "MITO"), RED)
        L.append((pill, X0, y, 0.0)); y += 100
        lines, sp = layout(sc["myth"], F_TITLE, MAXW, 96)
        tl = text_layer(sc["myth"], F_TITLE, FG, 96)
        L.append((tl, X0, y, 0.1))
        widths = [sum(x[2] for x in ln) + sp * (len(ln) - 1) for ln in lines]
        myth_y = y; y += tl.height + 70
        L.append((pill_layer("REALIDAD", ACC), X0, y, 2.2)); y += 100
        L.append((text_layer(sc["reality"], F_BODY, (210, 214, 222), 72), X0, y, 2.4))
        def fx(im, t, widths=widths, myth_y=myth_y):
            d = ImageDraw.Draw(im)
            for i, wdt in enumerate(widths):
                g = ease((t - 1.3 - 0.15 * i) / 0.35)
                if g > 0:
                    yy = myth_y + i * 96 + 50
                    d.line([X0 - 6, yy, X0 - 6 + (wdt + 12) * g, yy], fill=RED, width=12)
        anim = ("fx", fx)
    elif t == "versus":
        L.append((text_layer(sc.get("kicker", "¿CUÁL GANA?"), F_KICK, ACC, 44), X0, y, 0.0)); y += 80
        tl = text_layer(sc["title"], F_TITLE, FG, 96)
        L.append((tl, X0, y, 0.12)); y += tl.height + 40
        ca = card_layer(*sc["a"]); cb = card_layer(*sc["b"])
        ya = y; yb = y + ca.height + 130
        L.append((ca, X0, ya, 0.3)); L.append((cb, X0, yb, 0.45))
        yexp = yb + cb.height + 50
        L.append((text_layer(sc["body"], F_BODY, (210, 214, 222), 72), X0, yexp, 4.4))
        cy = ya + ca.height + 65
        def fx(im, t, ya=ya, yb=yb, ca=ca, cb=cb, cy=cy, win=sc["winner"]):
            d = ImageDraw.Draw(im)
            cx = X0 + MAXW // 2
            if t < 1.0:
                if t > 0.4:
                    d.text((cx, cy), "VS", font=F_CARD, fill=MUTED, anchor="mm")
            elif t < 4.0:
                n = 3 - int(t - 1.0); ph = (t - 1.0) % 1.0
                sc_ = 1.0 + 0.6 * (1 - ease(ph / 0.25))
                d.ellipse([cx - 70 * sc_, cy - 70 * sc_, cx + 70 * sc_, cy + 70 * sc_], fill=ACC)
                fnt = ImageFont.truetype(F_CD.path, int(110 * sc_))
                d.text((cx, cy), str(n), font=fnt, fill=BG, anchor="mm")
            else:
                g = ease((t - 4.0) / 0.3)
                boxes = {"a": (ya, ca), "b": (yb, cb)}
                for key, (yy, c) in boxes.items():
                    x1, y1 = X0, yy
                    if win == "tie" or win == key:
                        d.rounded_rectangle([x1 - 6, y1 - 6, x1 + c.width + 6, y1 + c.height + 6], radius=30, outline=ACC, width=int(10 * g) or 1)
                    else:
                        ov = Image.new("RGBA", (c.width, c.height), BG + (int(170 * g),))
                        im.paste(ov, (x1, y1), ov)
                label = "EMPATE" if win == "tie" else "GANA " + ("A" if win == "a" else "B")
                tw = F_CARD.getlength(label) + 60
                d.rounded_rectangle([cx - tw / 2, cy - 50, cx + tw / 2, cy + 50], radius=50, fill=ACC)
                d.text((cx, cy), label, font=F_CARD, fill=BG, anchor="mm")
        anim = ("fx", fx)
    elif t == "rank":
        num = "#" + str(sc["n"])
        y = 380
        nl = Image.new("RGBA", (MAXW, 330), (0, 0, 0, 0))
        ImageDraw.Draw(nl).text((0, 0), num, font=F_GIANT, fill=ACC)
        tl = text_layer(sc["title"], F_TITLE, FG, 96)
        L.append((tl, X0, y + 360, 0.25))
        L.append((text_layer(sc["body"], F_BODY, (210, 214, 222), 72), X0, y + 380 + tl.height + 30, 0.45))
        def fx(im, t, nl=nl, y=y):
            g = ease(t / 0.35)
            if g <= 0: return
            z = 1.0 + 0.5 * (1 - g)
            r = nl.resize((int(nl.width * z), int(nl.height * z)))
            r = alpha_mul(r, g)
            im.paste(r, (X0, int(y - (z - 1) * 120)), r)
        anim = ("fx", fx)
    elif t == "stat":
        L.append((text_layer(sc["kicker"], F_KICK, ACC, 44), X0, y, 0.0)); y += 80
        tl = text_layer(sc["title"], F_TITLE, FG, 96)
        L.append((tl, X0, y, 0.12)); y += tl.height + 30
        sy = y
        L.append((text_layer(sc["body"], F_BODY, (210, 214, 222), 72), X0, sy + 300, 1.5))
        def fx(im, t, sy=sy, val=sc["value"], dec=sc.get("dec", 0), unit=sc.get("unit", ""), pre=sc.get("prefix", "")):
            g = ease((t - 0.2) / 1.3)
            if g <= 0: return
            d = ImageDraw.Draw(im)
            txt = f"{pre}{val * g:.{dec}f}"
            d.text((X0, sy), txt, font=F_STAT, fill=ACC)
            d.text((X0 + F_STAT.getlength(txt) + 20, sy + 150), unit, font=F_CARD, fill=FG)
        anim = ("fx", fx)
    elif t == "host":
        # el narrador del canal, de frente; su texto lo lee la voz y aparece como subtítulos
        from personaje import paste_host, backdrop_layer
        import voz
        nar = voz.narracion(host_text(sc))
        env = voz.envolvente(nar["audio"], FPS)
        pal = nar["palabras"]; blq = voz.bloques(pal, max_chars=20)
        L.append((backdrop_layer(), 0, 0, -1.0))           # set de gimnasio desenfocado detrás del narrador
        y = 250
        if sc.get("kicker"):
            kl = kicker_pill(sc["kicker"])
            L.append((kl, (W - kl.width) // 2, y, 0.05)); y += kl.height + 12
        if nar["citas"]:
            cl = text_layer("Fuente: " + "; ".join(nar["citas"]), F_REF, MUTED, 42, maxw=MAXW, align="center")
            L.append((cl, X0, y, 0.15))
        def fx(im, t, pose=sc.get("pose", "hips"), expr=sc.get("expr", "smile"), env=env, pal=pal, blq=blq, dur=nar["dur"]):
            oy = HOST_TOP + (1 - ease(t / 0.45)) * 320
            tv = t - VOZ_T0
            lvl = float(env[min(len(env) - 1, int(tv * FPS))]) if 0 <= tv < dur else None
            paste_host(im, t, (540, int(oy)), HOST_K, pose=pose, expr=expr, level=lvl)
            if tv < 0 or tv > dur + 0.5:
                return
            cur = 0
            for bi, b in enumerate(blq):
                if pal[b[0]]["t0"] <= tv:
                    cur = bi
            b = blq[cur]
            hi = next((k for k, j in enumerate(b) if pal[j]["t0"] <= tv < pal[j]["t1"]), -1)
            img = sub_image(tuple(pal[j]["w"] for j in b), hi)
            age = tv - pal[b[0]]["t0"]
            if age < 0.1:
                sc_ = 0.9 + 0.1 * ease(age / 0.1)
                img = img.resize((int(img.width * sc_), int(img.height * sc_)), Image.BILINEAR)
            im.paste(img, ((W - img.width) // 2, SUB_Y - img.height // 2), img)
        anim = ("fx", fx)
    elif t == "demo":
        # muestra animada de un ejercicio: kicker (día), nombre, dosis, músculos, avatar, tip
        y = 300
        L.append((text_layer(sc["kicker"], F_KICK, ACC, 44), X0, y, 0.0)); y += 66
        name = sc.get("title") or EJERCICIOS[sc["ex"]]["name"]
        tl = text_layer(name, F_TITLE, FG, 96)
        L.append((tl, X0, y, 0.08)); y += tl.height + 6
        tag = sc.get("tag", "GYM"); tc = ACC if tag == "CAL" else BLUE
        row = Image.new("RGBA", (MAXW, 70), (0, 0, 0, 0)); d = ImageDraw.Draw(row)
        tw = F_SMALL.getlength(tag) + 28
        d.rounded_rectangle([0, 10, tw, 56], radius=10, outline=tc, width=3)
        d.text((14, 14), tag, font=F_SMALL, fill=tc)
        d.text((tw + 24, 6), sc["dose"], font=F_BODY, fill=ACC)
        L.append((row, X0, y, 0.15)); y += 78
        from avatar import MUSCLE_NAMES
        mus = EJERCICIOS[sc["ex"]].get("muscles", ())
        if mus:
            txt = EJERCICIOS[sc["ex"]].get("label", "TRABAJA") + ": " + " · ".join(MUSCLE_NAMES[m].upper() for m in mus)
            pw = int(F_KICK.getlength(txt)) + 76
            pill = Image.new("RGBA", (pw, 60), (0, 0, 0, 0)); dp = ImageDraw.Draw(pill)
            dp.rounded_rectangle([0, 0, pw - 1, 59], radius=30, fill=(200, 255, 61, 40), outline=ACC + (255,), width=3)
            dp.ellipse([20, 22, 36, 38], fill=ACC)
            dp.text((50, 31), txt, font=F_KICK, fill=ACC, anchor="lm")
            L.append((pill, X0, y, 0.25)); y += 78
        box = (X0 - 10, y, XMAX + 10, y + max(600, 1390 - y))
        panel = Image.new("RGBA", (box[2] - box[0], box[3] - box[1]), (0, 0, 0, 0))
        ImageDraw.Draw(panel).rounded_rectangle([0, 0, panel.width - 1, panel.height - 1], radius=36, fill=(22, 25, 31, 255))
        L.append((panel, box[0], box[1], 0.0))
        if sc.get("tip"):
            L.append((text_layer(sc["tip"], F_TIP, (210, 214, 222), 54), X0, box[3] + 24, 0.3))
        wtd = "lastrad" in (sc.get("title") or "").lower()
        def fx(im, t, key=sc["ex"], box=box, wtd=wtd):
            if t >= 0.25:
                bw, bh = box[2] - box[0], box[3] - box[1]
                lay = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
                draw_exercise(lay, key, t - 0.25, (30, 30, bw - 30, bh - 20), weighted=wtd)
                m = Image.new("L", (bw, bh), 0)
                ImageDraw.Draw(m).rounded_rectangle([0, 0, bw - 1, bh - 1], radius=36, fill=255)
                a = lay.getchannel("A"); from PIL import ImageChops
                lay.putalpha(ImageChops.multiply(a, m))
                im.paste(lay, box[:2], lay)
        anim = ("fx", fx)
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
    mx = max(abs(b[1]) for b in bars) * 1.15      # valores negativos: la barra crece igual y el número lleva su signo
    plus = sc.get("plus", bool(unit))
    n = len(bars)
    slot = h / n
    bh = min(110, slot - 120)
    for i, (lab, val, sub, *col) in enumerate(bars):
        yy = top + i * slot
        d.text((X0, yy), lab, font=F_BODY, fill=FG)
        d.text((XMAX - F_SMALL.getlength(sub), yy + 14), sub, font=F_SMALL, fill=MUTED)
        by = yy + 78
        d.rounded_rectangle([X0, by, XMAX, by + bh], radius=14, fill=GRID)
        g = ease((p - 0.25 - 0.15 * i) / 0.9)
        wv = (XMAX - X0) * (abs(val) / mx) * g
        fill = {"red": RED, "blue": BLUE, "muted": MUTED}.get(col[0], ACC) if col else (ACC if i == 0 else (120, 200, 255) if n == 2 else ACC)
        if wv > 28:
            d.rounded_rectangle([X0, by, X0 + wv, by + bh], radius=14, fill=fill)
        if g > 0.05:
            s = ("+" if plus and val >= 0 else "") + f"{val * g:.{dec}f}{unit}".replace("-", "−")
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
    elif shp == "pausa":  # gris: entrenar sin parar; lima: pausa (zona sombreada) y recuperación rápida
        a0, a1 = 0.35, 0.6
        c = lambda u: 0.15 + 0.75 * math.log1p(5 * u) / math.log(6)
        low = c(a0) - 0.14
        def b(u):
            if u < a0: return c(u)
            if u < a1: return c(a0) + (low - c(a0)) * (u - a0) / (a1 - a0)
            return c(u) - (c(u) - low) * math.exp(-(u - a1) / 0.07)
        if g > a0:
            bx0, bx1 = x0 + a0 * (x1 - x0), x0 + min(g, a1) * (x1 - x0)
            d.rectangle([bx0, y1, bx1, y0 - 3], fill=(44, 48, 58))
            d.text((bx0 + 18, y1 + 10), "PAUSA", font=F_SMALL, fill=FG)
        Q = pts(c); P = pts(b)
        if len(Q) > 1: d.line(Q, fill=(150, 158, 172), width=10, joint="curve")
        if len(P) > 1: d.line(P, fill=ACC, width=10, joint="curve")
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
        if anim[0] == "fx":
            anim[1](im, t); return im
        kind, sc, top, h = anim
        if kind == "bars": draw_bars(d, sc, top, h, t)
        else:
            lab, pos = draw_curve(d, sc, top, h, t)
            r = lab.rotate(90, expand=True)
            im.paste(r, (pos[0], pos[1]), r)
    return im

ANIM_S = {"host": 99, "demo": 99, "myth": 3.0, "versus": 5.0, "stat": 2.0, "hook2": 3.0, "rank": 1.2}

def scene_events(sc):
    t = sc["type"]
    ev = [(0.0, "whoosh")]
    if t == "myth": ev += [(1.3, "buzz"), (2.2, "ding")]
    if t == "versus": ev += [(1.0, "tick"), (2.0, "tick"), (3.0, "tick"), (4.0, "ding")]
    if t == "rank": ev += [(0.05, "pop")]
    if t == "stat": ev += [(1.5, "ding")]
    return ev

def make_sfx(events, total, path):
    import numpy as np, wave
    sr = 44100; out = np.zeros(int(sr * (total + 1)))
    rng = np.random.default_rng(7)
    def add(t0, sig):
        i = int(t0 * sr); out[i:i + len(sig)] += sig[: len(out) - i]
    for t0, k in events:
        if k == "whoosh":
            n = int(0.4 * sr); x = rng.standard_normal(n)
            for _ in range(3): x = np.convolve(x, np.ones(6) / 6, "same")
            env = np.sin(np.linspace(0, np.pi, n)) ** 2
            add(max(0, t0 - 0.12), 0.35 * x * env)
        elif k == "tick":
            n = int(0.06 * sr); tt = np.arange(n) / sr
            add(t0, 0.35 * np.sin(2 * np.pi * 1500 * tt) * np.exp(-tt * 60))
        elif k == "ding":
            n = int(0.7 * sr); tt = np.arange(n) / sr
            add(t0, 0.25 * (np.sin(2 * np.pi * 880 * tt) + 0.6 * np.sin(2 * np.pi * 1320 * tt)) * np.exp(-tt * 6))
        elif k == "buzz":
            n = int(0.3 * sr); tt = np.arange(n) / sr
            add(t0, 0.18 * np.sign(np.sin(2 * np.pi * 110 * tt)) * np.exp(-tt * 8))
        elif k == "pop":
            n = int(0.09 * sr); tt = np.arange(n) / sr
            f = 700 - 4500 * tt
            add(t0, 0.4 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt * 35))
    out = np.clip(out, -0.95, 0.95); d16 = (out * 32767).astype(np.int16)
    w = wave.open(path, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(d16.tobytes()); w.close()

def make_voice(scenes, durs, total, path):
    """Pista con la voz del narrador en cada escena host."""
    import numpy as np, wave, voz
    out = np.zeros(int(voz.SR * (total + 1)), np.float32)
    acc = 0.0
    for sc, du in zip(scenes, durs):
        if sc["type"] == "host":
            a = voz.narracion(host_text(sc))["audio"]
            i0 = int((acc + VOZ_T0) * voz.SR)
            out[i0:i0 + len(a)] += a[: len(out) - i0]
        acc += du
    w = wave.open(path, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(voz.SR)
    w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()

def duration(sc):
    words = len(re.sub(r"[*\n]", " ", " ".join(str(v) for k, v in sc.items() if k in ("title", "body", "note", "kicker"))).split())
    if sc["type"] == "cite": words = 18 * len(sc["refs"]) // 2 + 8
    if sc["type"] in ("bars", "curve"): words += 10
    if sc["type"] == "list": words += 4 * len(sc["items"])
    if sc["type"] == "demo": return sc.get("dur", 4.0)
    if sc["type"] == "host":
        import voz
        return round(VOZ_T0 + voz.narracion(host_text(sc))["dur"] + 0.75, 2)
    if sc["type"] == "myth": return round(max(6.5, 3.0 + len((sc["myth"] + " " + sc["reality"]).split()) / 3.4), 2)
    if sc["type"] == "versus": return round(max(8.0, 5.0 + len(sc["body"].split()) / 3.4), 2)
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
            frame(L, anim, 1.7 if sc["type"] == "host" else max(3.0, ANIM_S.get(sc["type"], 0) + 0.6), brand).save(f"{outdir}/{v['slug']}_s{i+1}.jpg", quality=90)
            continue
        part = f"{outdir}/{v['slug']}_p{i:02d}.mp4"; tmp = part + ".tmp.mp4"
        only = os.environ.get("ONLY_TYPES")          # p. ej. ONLY_TYPES=host: reusa las demás escenas ya hechas
        if only and sc["type"] not in only.split(",") and os.path.exists(part):
            parts.append(part); continue
        nf = int(round(du * FPS)); anim_frames = int(ANIM_S.get(sc["type"], 2.2) * FPS) + 1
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
    events, acc_t = [], 0.0
    for sc, du in zip(scenes, durs):
        events += [(acc_t + o, k) for o, k in scene_events(sc)]; acc_t += du
    sfx = f"{outdir}/{v['slug']}_sfx.wav"; make_sfx(events, total, sfx)
    vox = f"{outdir}/{v['slug']}_voz.wav"; make_voice(scenes, durs, total, vox)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-stream_loop", "-1", "-i", BEAT, "-i", sfx, "-i", vox,
                    "-filter_complex",
                    "[1:a]volume=0.8[b];[3:a]aresample=44100,aformat=channel_layouts=stereo,volume=1.25,asplit=2[v1][v2];"
                    "[b][v1]sidechaincompress=threshold=0.02:ratio=4:attack=10:release=450[bd];"
                    "[2:a]aformat=channel_layouts=stereo[s];"
                    f"[bd][s][v2]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.95,afade=t=out:st={total-1.5:.2f}:d=1.5[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-t", f"{total:.2f}", "-movflags", "+faststart", tmp], check=True)
    os.remove(sfx); os.remove(vox)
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
