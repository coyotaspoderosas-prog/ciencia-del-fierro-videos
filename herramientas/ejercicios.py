"""Animaciones de muestra de ejercicios: figura en vista lateral (mirando a la derecha).

Coordenadas del modelo: x a la derecha, y hacia arriba, suelo en y=0, caja de 700x700.
Cada ejercicio tiene keyframes (poses) y accesorios. Las rodillas y codos se resuelven
con cinemática inversa de 2 segmentos.
"""
import math
from PIL import ImageDraw

UA, FA, TH, SH = 100, 95, 125, 120   # brazo, antebrazo, muslo, pierna
HEAD_R = 30

FG = (244, 245, 247)
FAR = (120, 126, 138)
ACC = (200, 255, 61)
EQ = (150, 158, 172)
EQ_D = (70, 76, 88)


def ik(a, c, l1, l2, s):
    dx, dy = c[0] - a[0], c[1] - a[1]
    d = math.hypot(dx, dy) or 1e-6
    d2 = min(max(d, abs(l1 - l2) + 1), l1 + l2 - 0.5)
    ux, uy = dx / d, dy / d
    aa = (l1 * l1 - l2 * l2 + d2 * d2) / (2 * d2)
    h = math.sqrt(max(l1 * l1 - aa * aa, 0))
    px, py = a[0] + aa * ux, a[1] + aa * uy
    return (px + s * h * -uy, py + s * h * ux)


def lerp(p, q, u):
    if isinstance(p, (int, float)):
        return p + (q - p) * u
    return (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u)


def blend(a, b, u):
    out = {}
    for k in a:
        out[k] = lerp(a[k], b[k], u) if (k in b and isinstance(a[k], tuple)) else a[k]
    return out


def full_pose(p):
    p = dict(p)
    p.setdefault("hand2", p["hand"]); p.setdefault("ank2", p["ank"])
    p.setdefault("kb", 1); p.setdefault("kb2", p["kb"]); p.setdefault("eb", -1); p.setdefault("eb2", p["eb"])
    p["knee"] = p.get("knee") or ik(p["hip"], p["ank"], TH, SH, p["kb"])
    p["knee2"] = p.get("knee2") or ik(p["hip"], p["ank2"], TH, SH, p["kb2"])
    p["elb"] = p.get("elb") or ik(p["sh"], p["hand"], UA, FA, p["eb"])
    p["elb2"] = p.get("elb2") or ik(p["sh"], p["hand2"], UA, FA, p["eb2"])
    tdx, tdy = p["sh"][0] - p["hip"][0], p["sh"][1] - p["hip"][1]
    tl = math.hypot(tdx, tdy) or 1
    p["head"] = (p["sh"][0] + tdx / tl * 50, p["sh"][1] + tdy / tl * 50)
    to = p.get("toe_off", (32, -8))
    p.setdefault("toe", (p["ank"][0] + to[0], p["ank"][1] + to[1]))
    p.setdefault("toe2", (p["ank2"][0] + to[0], p["ank2"][1] + to[1]))
    return p


# ---------------------------------------------------------------- catálogo
def P(**kw):
    return kw

STAND = dict(ank=(300, 12), hip=(300, 252), sh=(302, 402))

EX = {}

EX["sentadilla"] = dict(name="Sentadilla", props=["floor", "barbell_back"], frames=[
    P(ank=(300, 12), hip=(296, 250), sh=(300, 400), hand=(285, 395), eb=1, elb=(250, 360)),
    P(ank=(300, 12), hip=(215, 125), sh=(285, 262), hand=(270, 258), eb=1, elb=(232, 222))])

EX["sentadilla_goblet"] = dict(name="Sentadilla goblet", props=["floor", "db_chest"], frames=[
    P(ank=(300, 12), hip=(296, 250), sh=(300, 400), hand=(340, 330), eb=1),
    P(ank=(300, 12), hip=(215, 120), sh=(270, 260), hand=(320, 210), eb=1)])

EX["bulgara"] = dict(name="Sentadilla búlgara", props=["floor", "bench_back"], frames=[
    P(ank=(380, 12), ank2=(140, 112), toe2=(110, 120), kb2=1, hip=(280, 230), sh=(290, 380), hand=(290, 195)),
    P(ank=(380, 12), ank2=(140, 112), toe2=(110, 120), kb2=1, hip=(268, 130), sh=(300, 275), hand=(300, 90))])

EX["pistol"] = dict(name="Pistol squat", props=["floor"], frames=[
    P(ank=(300, 12), ank2=(420, 150), toe2=(445, 165), kb2=1, hip=(298, 250), sh=(300, 400), hand=(420, 330), eb=1),
    P(ank=(300, 12), ank2=(500, 90), toe2=(525, 105), kb2=1, hip=(225, 95), sh=(300, 225), hand=(460, 220), eb=1)])

EX["pmr"] = dict(name="Peso muerto rumano", props=["floor", "barbell_hands"], frames=[
    P(ank=(300, 12), hip=(298, 250), sh=(304, 400), hand=(310, 212)),
    P(ank=(300, 12), hip=(225, 232), sh=(366, 284), hand=(370, 96))])

EX["peso_muerto"] = dict(name="Peso muerto", props=["floor", "barbell_hands"], frames=[
    P(ank=(300, 12), hip=(298, 250), sh=(304, 400), hand=(310, 212)),
    P(ank=(300, 12), hip=(205, 165), sh=(345, 230), hand=(345, 48))])

EX["hip_thrust"] = dict(name="Hip thrust", props=["floor", "bench_thrust", "barbell_hip"], frames=[
    P(sh=(170, 128), hip=(272, 40), ank=(430, 12), kb=1, hand=(272, 70), eb=1),
    P(sh=(170, 128), hip=(300, 140), ank=(430, 12), kb=1, hand=(300, 168), eb=1)])

EX["puente"] = dict(name="Puente de glúteo", props=["floor"], frames=[
    P(sh=(130, 30), hip=(262, 26), ank=(410, 12), kb=1, hand=(240, 14), eb=1),
    P(sh=(130, 30), hip=(285, 125), ank=(410, 12), kb=1, hand=(240, 14), eb=1)])

EX["nordico"] = dict(name="Curl nórdico", props=["floor", "anchor"], frames=[
    P(knee=(300, 18), knee2=(300, 18), ank=(180, 18), hip=(302, 143), sh=(305, 293), hand=(345, 250), eb=1, toe_off=(-28, -6)),
    P(knee=(300, 18), knee2=(300, 18), ank=(180, 18), hip=(406, 82), sh=(530, 160), hand=(575, 110), eb=1, toe_off=(-28, -6))])

EX["curl_femoral"] = dict(name="Curl femoral", props=["bench_low"], frames=[
    P(hip=(300, 130), sh=(450, 136), knee=(180, 126), knee2=(180, 126), ank=(62, 124), toe_off=(-10, -28), hand=(560, 125), eb=1),
    P(hip=(300, 130), sh=(450, 136), knee=(180, 126), knee2=(180, 126), ank=(190, 245), toe_off=(28, 10), hand=(560, 125), eb=1)])

EX["ext_cuadriceps"] = dict(name="Extensión de cuádriceps", props=["seat"], frames=[
    P(hip=(250, 160), sh=(232, 310), knee=(374, 160), knee2=(374, 160), ank=(380, 40), hand=(270, 150), eb=1),
    P(hip=(250, 160), sh=(232, 310), knee=(374, 160), knee2=(374, 160), ank=(494, 178), toe_off=(10, 30), hand=(270, 150), eb=1)])

EX["prensa"] = dict(name="Prensa de piernas", props=["press_seat", "press_plate"], frames=[
    P(hip=(200, 120), sh=(80, 228), ank=(298, 205), kb=-1, hand=(215, 140), eb=-1, toe_off=(20, 25)),
    P(hip=(200, 120), sh=(80, 228), ank=(390, 268), kb=-1, hand=(215, 140), eb=-1, toe_off=(20, 25))])

EX["pantorrilla"] = dict(name="Elevación de pantorrilla", props=["step"], frames=[
    P(ank=(300, 52), toe=(332, 46), toe2=(332, 46), hip=(298, 292), sh=(300, 442), hand=(300, 255)),
    P(ank=(296, 92), toe=(332, 50), toe2=(332, 50), hip=(296, 332), sh=(298, 482), hand=(298, 295))])

EX["lagartija"] = dict(name="Lagartija", props=["floor"], frames=[
    P(ank=(90, 20), hip=(308, 131), sh=(442, 199), hand=(442, 10), toe_off=(-6, -12), eb=-1),
    P(ank=(90, 20), hip=(333, 54), sh=(482, 75), hand=(442, 10), toe_off=(-6, -12), eb=-1)])

EX["lagartija_deficit"] = dict(name="Lagartija en déficit", props=["floor", "blocks"], frames=[
    P(ank=(90, 20), hip=(308, 150), sh=(442, 225), hand=(442, 50), toe_off=(-6, -12), eb=-1),
    P(ank=(90, 20), hip=(333, 64), sh=(482, 82), hand=(442, 50), toe_off=(-6, -12), eb=-1)])

EX["press_banca"] = dict(name="Press de banca", props=["floor", "bench_flat", "barbell_hands"], frames=[
    P(hip=(250, 140), sh=(400, 146), ank=(150, 12), kb=-1, hand=(402, 332), eb=1),
    P(hip=(250, 140), sh=(400, 146), ank=(150, 12), kb=-1, hand=(410, 182), eb=1)])

EX["press_militar"] = dict(name="Press militar", props=["floor", "barbell_hands"], frames=[
    P(ank=(300, 12), hip=(298, 252), sh=(300, 402), hand=(338, 408), eb=1),
    P(ank=(300, 12), hip=(298, 252), sh=(300, 402), hand=(306, 592), eb=1)])

EX["fondos"] = dict(name="Fondos", props=["pbars"], frames=[
    P(hand=(300, 300), sh=(298, 488), hip=(282, 340), ank=(236, 140), kb=-1),
    P(hand=(300, 300), sh=(320, 392), hip=(285, 245), ank=(225, 50), kb=-1)])

EX["dominada"] = dict(name="Dominada", props=["bar_high"], frames=[
    P(hand=(300, 600), sh=(300, 412), hip=(298, 262), ank=(290, 22), eb=1),
    P(hand=(300, 600), sh=(318, 522), hip=(300, 375), ank=(270, 140), eb=1)])

EX["remo_invertido"] = dict(name="Remo invertido", props=["floor", "bar_low"], frames=[
    P(ank=(40, 15), hip=(283, 43), sh=(432, 62), hand=(432, 245), toe_off=(-4, 30), eb=-1),
    P(ank=(40, 15), hip=(262, 122), sh=(400, 190), hand=(432, 245), toe_off=(-4, 30), eb=-1)])

EX["remo_barra"] = dict(name="Remo con barra", props=["floor", "barbell_hands"], frames=[
    P(ank=(300, 12), hip=(240, 205), sh=(370, 280), hand=(372, 92)),
    P(ank=(300, 12), hip=(240, 205), sh=(370, 280), hand=(320, 200), eb=-1)])

EX["jalon"] = dict(name="Jalón al pecho", props=["seat_high", "cable_bar"], frames=[
    P(hip=(300, 160), sh=(296, 310), ank=(420, 15), knee=(410, 160), knee2=(410, 160), hand=(310, 500), eb=1),
    P(hip=(300, 160), sh=(290, 308), ank=(420, 15), knee=(410, 160), knee2=(410, 160), hand=(330, 330), eb=-1)])

EX["curl"] = dict(name="Curl de bíceps", props=["floor", "db_hands"], frames=[
    P(ank=(300, 12), hip=(298, 252), sh=(300, 402), elb=(300, 304), elb2=(300, 304), hand=(302, 210)),
    P(ank=(300, 12), hip=(298, 252), sh=(300, 402), elb=(300, 304), elb2=(300, 304), hand=(358, 380))])

EX["ext_triceps"] = dict(name="Extensión de tríceps", props=["floor", "db_hands"], frames=[
    P(ank=(300, 12), hip=(298, 252), sh=(300, 402), elb=(304, 502), elb2=(304, 502), hand=(308, 596)),
    P(ank=(300, 12), hip=(298, 252), sh=(300, 402), elb=(304, 502), elb2=(304, 502), hand=(232, 440))])

EX["plancha"] = dict(name="Plancha", props=["floor"], frames=[
    P(ank=(70, 20), hip=(300, 92), sh=(440, 112), elb=(440, 14), elb2=(440, 14), hand=(530, 14), toe_off=(-6, -12)),
    P(ank=(70, 20), hip=(300, 98), sh=(440, 114), elb=(440, 14), elb2=(440, 14), hand=(530, 14), toe_off=(-6, -12))])

EX["hspu"] = dict(name="Flexión en pino", props=["floor", "wall"], frames=[
    P(hand=(330, 10), sh=(318, 200), hip=(300, 350), ank=(296, 592), toe_off=(14, 22), eb=1),
    P(hand=(330, 10), sh=(305, 112), hip=(300, 262), ank=(296, 505), toe_off=(14, 22), eb=1)])

EX["muscle_up"] = dict(name="Muscle-up", props=["bar_mid"], frames=[
    P(hand=(300, 470), sh=(300, 282), hip=(300, 132), ank=(296, -105), eb=1),
    P(hand=(300, 470), sh=(320, 430), hip=(268, 290), ank=(250, 52), eb=1),
    P(hand=(300, 470), sh=(338, 520), hip=(285, 380), ank=(255, 145), eb=-1),
    P(hand=(300, 470), sh=(302, 660), hip=(292, 510), ank=(282, 270), eb=-1)])

EX["front_lever"] = dict(name="Front lever", props=["bar_high"], frames=[
    P(hand=(300, 600), sh=(260, 420), hip=(400, 420), ank=(370, 360), kb=-1, eb=1),
    P(hand=(300, 600), sh=(255, 418), hip=(405, 420), ank=(645, 424), eb=1)])

EX["elev_laterales"] = dict(name="Elevaciones laterales", front=True, frames=[
    dict(arm=-80), dict(arm=0)])


# ---------------------------------------------------------------- dibujo
class _ND:
    """ImageDraw que normaliza cajas (el eje y del modelo está invertido)."""
    def __init__(self, d): self.d = d
    @staticmethod
    def _n(b):
        (ax, ay), (bx, by) = b
        return [min(ax, bx), min(ay, by), max(ax, bx), max(ay, by)]
    def rectangle(self, b, **k): self.d.rectangle(self._n(b), **k)
    def rounded_rectangle(self, b, **k): self.d.rounded_rectangle(self._n(b), **k)
    def ellipse(self, b, **k):
        if len(b) == 2 and isinstance(b[0], tuple): b = self._n(b)
        self.d.ellipse(b, **k)
    def __getattr__(self, n): return getattr(self.d, n)


def _bar(d, T, x0, y, x1, w=10, col=EQ):
    d.line([T((x0, y)), T((x1, y))], fill=col, width=w)


def draw_props(d, T, s, ex, p, layer):
    props = ex.get("props", [])
    if layer == "back":
        if "floor" in props or "step" in props:
            d.line([T((-40, 0)), T((740, 0))], fill=EQ_D, width=max(2, int(4 * s)))
        if "step" in props:
            d.rectangle([T((240, 44)), T((360, 0))], fill=EQ_D)
        if "bench_back" in props:
            d.rectangle([T((60, 104)), T((175, 84))], fill=EQ_D); d.line([T((110, 84)), T((110, 0))], fill=EQ_D, width=int(10 * s))
        if "bench_thrust" in props:
            d.rectangle([T((70, 118)), T((190, 0))], fill=EQ_D)
        if "bench_flat" in props:
            d.rectangle([T((150, 120)), T((470, 100))], fill=EQ_D); d.line([T((200, 100)), T((200, 0))], fill=EQ_D, width=int(10 * s)); d.line([T((420, 100)), T((420, 0))], fill=EQ_D, width=int(10 * s))
        if "bench_low" in props:
            d.rectangle([T((170, 112)), T((520, 92))], fill=EQ_D); d.line([T((230, 92)), T((230, 0))], fill=EQ_D, width=int(10 * s)); d.line([T((470, 92)), T((470, 0))], fill=EQ_D, width=int(10 * s))
        if "seat" in props:
            d.rectangle([T((180, 148)), T((380, 128))], fill=EQ_D); d.rectangle([T((180, 148)), T((200, 330))], fill=EQ_D); d.line([T((280, 128)), T((280, 0))], fill=EQ_D, width=int(12 * s))
        if "seat_high" in props:
            d.rectangle([T((230, 148)), T((380, 128))], fill=EQ_D); d.line([T((300, 128)), T((300, 0))], fill=EQ_D, width=int(12 * s))
            d.line([T((400, 160)), T((440, 160))], fill=EQ_D, width=int(16 * s))
            d.line([T((310, 690)), T((310, 560))], fill=EQ_D, width=int(4 * s))
        if "press_seat" in props:
            d.polygon([T((60, 240)), T((210, 100)), T((235, 125)), T((85, 265))], fill=EQ_D)
        if "pbars" in props:
            for dx in (0, 14):
                d.line([T((180 + dx, 300)), T((430 + dx, 300))], fill=EQ, width=int(12 * s))
            d.line([T((200, 300)), T((200, 0))], fill=EQ_D, width=int(10 * s)); d.line([T((410, 300)), T((410, 0))], fill=EQ_D, width=int(10 * s))
        if "bar_high" in props:
            _bar(d, T, 160, 600, 440, int(12 * s)); d.line([T((170, 600)), T((170, -150))], fill=EQ_D, width=int(10 * s)); d.line([T((430, 600)), T((430, -150))], fill=EQ_D, width=int(10 * s))
        if "bar_mid" in props:
            _bar(d, T, 160, 470, 440, int(12 * s)); d.line([T((170, 470)), T((170, -150))], fill=EQ_D, width=int(10 * s)); d.line([T((430, 470)), T((430, -150))], fill=EQ_D, width=int(10 * s))
        if "bar_low" in props:
            _bar(d, T, 330, 245, 560, int(12 * s)); d.line([T((540, 245)), T((540, 0))], fill=EQ_D, width=int(10 * s))
        if "wall" in props:
            d.line([T((250, 0)), T((250, 690))], fill=EQ_D, width=int(14 * s))
        if "blocks" in props:
            d.rectangle([T((420, 48)), T((470, 0))], fill=EQ_D)
        if "anchor" in props:
            d.rectangle([T((150, 40)), T((200, 0))], fill=EQ_D)
    else:
        h = p["hand"]
        if "barbell_hands" in props:
            d.ellipse([T((h[0] - 48, h[1] + 48)), T((h[0] + 48, h[1] - 48))], outline=EQ, width=int(10 * s))
            d.ellipse([T((h[0] - 10, h[1] + 10)), T((h[0] + 10, h[1] - 10))], fill=EQ)
        if "barbell_back" in props:
            c = (p["sh"][0] - 8, p["sh"][1] + 8)
            d.ellipse([T((c[0] - 48, c[1] + 48)), T((c[0] + 48, c[1] - 48))], outline=EQ, width=int(10 * s))
        if "barbell_hip" in props:
            c = (p["hip"][0], p["hip"][1] + 34)
            d.ellipse([T((c[0] - 46, c[1] + 46)), T((c[0] + 46, c[1] - 46))], outline=EQ, width=int(10 * s))
        if "db_hands" in props or "db_chest" in props:
            d.line([T((h[0] - 26, h[1])), T((h[0] + 26, h[1]))], fill=EQ, width=int(12 * s))
            for dx in (-26, 26):
                d.rounded_rectangle([T((h[0] + dx - 9, h[1] + 22)), T((h[0] + dx + 9, h[1] - 22))], radius=int(4 * s), fill=EQ)
        if "press_plate" in props:
            a = p["toe"]
            d.line([T((a[0] - 55, a[1] + 70)), T((a[0] + 55, a[1] - 70))], fill=EQ, width=int(14 * s))
        if "cable_bar" in props:
            d.line([T((h[0] - 60, h[1] + 10)), T((h[0] + 60, h[1] + 10))], fill=EQ, width=int(10 * s))
            d.line([T((310, 690)), T((h[0], h[1] + 10))], fill=EQ_D, width=int(3 * s))


def draw_front(d, T, s, ex, u):
    a = -80 + 80 * u   # grados del brazo respecto a horizontal
    cx = 350
    d.line([T((-40, 0)), T((740, 0))], fill=EQ_D, width=max(2, int(4 * s)))
    w = int(24 * s)
    hip, sh = (cx, 250), (cx, 400)
    for side in (-1, 1):
        d.line([T((cx + side * 30, 250)), T((cx + side * 45, 130)), T((cx + side * 50, 12))], fill=FG, width=w, joint="curve")
    d.line([T(hip), T(sh)], fill=FG, width=int(34 * s))
    d.line([T((cx - 60, 400)), T((cx + 60, 400))], fill=FG, width=w)
    for side in (-1, 1):
        r = math.radians(a)
        hx, hy = cx + side * 60 + side * 190 * math.cos(r), 400 + 190 * math.sin(r)
        d.line([T((cx + side * 60, 400)), T((hx, hy))], fill=FG, width=w)
        d.rounded_rectangle([T((hx - 22, hy + 12)), T((hx + 22, hy - 12))], radius=int(4 * s), fill=EQ)
    d.ellipse([T((cx - HEAD_R, 455 + HEAD_R)), T((cx + HEAD_R, 455 - HEAD_R))], fill=FG)


def pose_at(ex, t, period=1.7):
    fr = ex["frames"]
    if len(fr) == 2:
        u = (1 - math.cos(2 * math.pi * (t / period))) / 2
        return full_pose(blend(fr[0], fr[1], u)), u
    n = len(fr)
    seg = (t / period * (n - 1)) % (2 * (n - 1))
    if seg > n - 1:
        seg = 2 * (n - 1) - seg
    i = min(int(seg), n - 2); f = seg - i
    f = f * f * (3 - 2 * f)
    return full_pose(blend(fr[i], fr[i + 1], f)), seg / (n - 1)


def draw_exercise(im, key, t, box, weighted=False):
    """Dibuja el ejercicio `key` en el instante t dentro de box=(x0, y0, x1, y1) de pantalla."""
    ex = EX[key]
    x0, y0, x1, y1 = box
    s = min((x1 - x0) / 700, (y1 - y0) / 700)
    ox = x0 + ((x1 - x0) - 700 * s) / 2
    oy = y1 - 40 * s
    T = lambda q: (ox + q[0] * s, oy - q[1] * s)
    d = _ND(ImageDraw.Draw(im))
    if ex.get("front"):
        u = (1 - math.cos(2 * math.pi * (t / 1.7))) / 2
        draw_front(d, T, s, ex, u); return
    p, _ = pose_at(ex, t)
    w = int(24 * s); wt = int(34 * s)
    draw_props(d, T, s, ex, p, "back")
    # extremidades lejanas
    d.line([T(p["hip"]), T(p["knee2"]), T(p["ank2"]), T(p["toe2"])], fill=FAR, width=w, joint="curve")
    d.line([T(p["sh"]), T(p["elb2"]), T(p["hand2"])], fill=FAR, width=w, joint="curve")
    # tronco y cabeza
    d.line([T(p["hip"]), T(p["sh"])], fill=FG, width=wt)
    hx, hy = p["head"]
    d.ellipse([T((hx - HEAD_R, hy + HEAD_R)), T((hx + HEAD_R, hy - HEAD_R))], fill=FG)
    # extremidades cercanas
    d.line([T(p["hip"]), T(p["knee"]), T(p["ank"]), T(p["toe"])], fill=FG, width=w, joint="curve")
    d.line([T(p["sh"]), T(p["elb"]), T(p["hand"])], fill=FG, width=w, joint="curve")
    for j in ("hip", "knee", "sh", "elb"):
        q = T(p[j]); r = w * 0.55
        d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=FG)
    draw_props(d, T, s, ex, p, "front")
    if weighted:
        hp = p["hip"]; c = (hp[0] - 10, hp[1] - 95)
        d.line([T((hp[0], hp[1])), T((c[0], c[1] + 40))], fill=EQ, width=max(2, int(4 * s)))
        d.ellipse([T((c[0] - 40, c[1] + 40)), T((c[0] + 40, c[1] - 40))], outline=EQ, width=int(12 * s))
