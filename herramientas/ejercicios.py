"""Animaciones de muestra de ejercicios: figura en vista lateral.

Modelo anatómico (2D, plano sagital):
- El tronco gira alrededor de la cadera con longitud fija (ángulo `t`, grados; 90 = vertical hacia arriba).
- Brazos y piernas: o bien un extremo anclado (mano `hand` / tobillo `ank`) resuelto con cinemática
  inversa, o bien ángulos (`sa` brazo, `ea` flexión de codo; `la` muslo, `ka` flexión de rodilla).
- Restricción anatómica: el codo solo se flexiona en un sentido y la rodilla en el contrario
  (según `facing`: +1 si la figura, de pie, mira a la derecha; -1 si es su espejo). Nunca hay
  hiperextensión ni segmentos que cambien de largo. `check_anatomy()` lo verifica.
Coordenadas del modelo: x derecha, y arriba, suelo en y=0, caja ~700x700.
"""
import math
from PIL import ImageDraw

UA, FA, TH, SH, TR, FOOT = 100, 95, 125, 120, 150, 34
HEAD_R = 30

FG = (244, 245, 247)
FAR = (120, 126, 138)
EQ = (150, 158, 172)
EQ_D = (70, 76, 88)


def dirv(a):
    r = math.radians(a)
    return (math.cos(r), math.sin(r))


def add(p, v, k=1.0):
    return (p[0] + v[0] * k, p[1] + v[1] * k)


def cross(u, v):
    return u[0] * v[1] - u[1] * v[0]


def ang(u):
    return math.degrees(math.atan2(u[1], u[0]))


def ik(a, c, l1, l2, want):
    """Articulación media del segmento a->c. want=+1: flexión antihoraria; -1: horaria.
    Devuelve (articulación, extremo); si el extremo no se alcanza, el miembro queda recto hacia él."""
    dx, dy = c[0] - a[0], c[1] - a[1]
    d = math.hypot(dx, dy) or 1e-6
    ux, uy = dx / d, dy / d
    if d >= l1 + l2:
        return (a[0] + ux * l1, a[1] + uy * l1), (a[0] + ux * (l1 + l2), a[1] + uy * (l1 + l2))
    d2 = max(d, abs(l1 - l2) + 1)
    aa = (l1 * l1 - l2 * l2 + d2 * d2) / (2 * d2)
    h = math.sqrt(max(l1 * l1 - aa * aa, 0))
    px, py = a[0] + aa * ux, a[1] + aa * uy
    best = None
    for s in (1, -1):
        j = (px + s * h * -uy, py + s * h * ux)
        cr = cross((j[0] - a[0], j[1] - a[1]), (c[0] - j[0], c[1] - j[1]))
        if best is None or cr * want > best[0]:
            best = (cr * want, j)
    j = best[1]
    # extremo recalculado para conservar el largo exacto del segundo segmento
    vx, vy = c[0] - j[0], c[1] - j[1]
    vl = math.hypot(vx, vy) or 1
    return j, (j[0] + vx / vl * l2, j[1] + vy / vl * l2)


def lerp_angle(a, b, u):
    d = (b - a + 180) % 360 - 180
    return a + d * u


ANGLES = ("t", "sa", "sa2", "la", "la2", "ta")


def blend(a, b, u):
    out = {}
    for k, v in a.items():
        if k not in b:
            out[k] = v
        elif isinstance(v, tuple):
            out[k] = (v[0] + (b[k][0] - v[0]) * u, v[1] + (b[k][1] - v[1]) * u)
        elif k in ANGLES:
            out[k] = lerp_angle(v, b[k], u)
        elif isinstance(v, (int, float)):
            out[k] = v + (b[k] - v) * u
        else:
            out[k] = v
    return out


def solve(p, facing):
    """Convierte una pose (parámetros) en puntos de articulaciones."""
    q = {}
    if "kfix" in p:                       # rodillas apoyadas (p. ej. nórdico)
        hip = add(p["kfix"], dirv(p["ta"]), TH)
    else:
        hip = p["hip"]
    q["hip"] = hip
    sh = add(hip, dirv(p["t"]), TR)
    q["sh"] = sh
    q["head"] = add(sh, dirv(p["t"] + p.get("hd", 0)), 50)
    # brazos (codo: flexión antihoraria si facing=+1)
    for sfx in ("", "2"):
        hk = "hand" + sfx if ("hand" + sfx) in p else ("hand" if "hand" in p and "sa2" not in p else None)
        if hk:
            e, h = ik(sh, p[hk], UA, FA, +facing)
        else:
            sa = p.get("sa" + sfx, p.get("sa", -90)); ea = p.get("ea" + sfx, p.get("ea", 0))
            e = add(sh, dirv(sa), UA); h = add(e, dirv(sa + ea * facing), FA)
        q["elb" + sfx], q["hand" + sfx] = e, h
    # piernas (rodilla: flexión horaria si facing=+1)
    for sfx in ("", "2"):
        if "kfix" in p:
            kn = p["kfix"]
            target = p.get("ank" + sfx, p["ank"])
            v = (target[0] - kn[0], target[1] - kn[1]); vl = math.hypot(*v) or 1
            an = (kn[0] + v[0] / vl * SH, kn[1] + v[1] / vl * SH)
        else:
            ak = "ank" + sfx if ("ank" + sfx) in p else ("ank" if "ank" in p and "la2" not in p else None)
            if ak:
                kn, an = ik(hip, p[ak], TH, SH, -facing)
            else:
                la = p.get("la" + sfx, p.get("la", -90)); ka = p.get("ka" + sfx, p.get("ka", 0))
                kn = add(hip, dirv(la), TH); an = add(kn, dirv(la - ka * facing), SH)
        q["knee" + sfx], q["ank" + sfx] = kn, an
        tk = "toe" + sfx
        if tk in p:
            q[tk] = p[tk]
        else:
            shin = ang((an[0] - kn[0], an[1] - kn[1]))
            fa = p.get("fa" + sfx, p.get("fa", 90))
            q[tk] = add(an, dirv(shin + fa * facing), FOOT)
    return q


def P(**kw):
    return kw


# ---------------------------------------------------------------- catálogo
EX = {}

EX["sentadilla"] = dict(name="Sentadilla", props=["floor", "barbell_hands"], frames=[
    P(hip=(298, 250), t=88, ank=(300, 12), sa=-62, ea=150),
    P(hip=(215, 125), t=62, ank=(300, 12), sa=-86, ea=150)])

EX["sentadilla_goblet"] = dict(name="Sentadilla goblet", props=["floor", "db_hands"], frames=[
    P(hip=(298, 250), t=88, ank=(300, 12), sa=-72, ea=145),
    P(hip=(215, 122), t=66, ank=(300, 12), sa=-96, ea=148)])

EX["bulgara"] = dict(name="Sentadilla búlgara", props=["floor", "bench_back", "db_hands"], frames=[
    P(hip=(282, 232), t=86, ank=(390, 12), ank2=(140, 112), toe2=(106, 112), sa=-92, ea=8),
    P(hip=(268, 128), t=80, ank=(390, 12), ank2=(140, 112), toe2=(106, 112), sa=-95, ea=8)])

EX["pistol"] = dict(name="Pistol squat", props=["floor"], frames=[
    P(hip=(298, 250), t=88, ank=(300, 12), la2=-35, ka2=0, sa=-10, ea=0),
    P(hip=(222, 95), t=58, ank=(300, 12), la2=-4, ka2=0, sa=-8, ea=0)])

EX["pmr"] = dict(name="Peso muerto rumano", props=["floor", "barbell_hands"], frames=[
    P(hip=(298, 250), t=88, ank=(300, 12), sa=-90, ea=0),
    P(hip=(222, 230), t=20, ank=(300, 12), sa=-90, ea=0)])

EX["peso_muerto"] = dict(name="Peso muerto", props=["floor", "barbell_hands"], frames=[
    P(hip=(298, 250), t=88, ank=(300, 12), sa=-90, ea=0),
    P(hip=(205, 162), t=28, ank=(300, 12), sa=-90, ea=0)])

EX["hip_thrust"] = dict(name="Hip thrust", props=["floor", "bench_thrust", "barbell_hip"], frames=[
    P(hip=(272, 40), t=139, ank=(430, 12), hand=(272, 72)),
    P(hip=(300, 140), t=185, ank=(430, 12), hand=(300, 172))])

EX["puente"] = dict(name="Puente de glúteo", props=["floor"], frames=[
    P(hip=(262, 26), t=178, ank=(410, 12), sa=-3, ea=0),
    P(hip=(270, 110), t=212, ank=(410, 12), sa=-3, ea=0)])

EX["nordico"] = dict(name="Curl nórdico", props=["floor", "anchor"], frames=[
    P(kfix=(300, 18), ta=90, t=90, ank=(180, 18), toe=(170, 46), sa=-60, ea=120),
    P(kfix=(300, 18), ta=32, t=32, ank=(180, 18), toe=(170, 46), sa=-118, ea=120)])

EX["curl_femoral"] = dict(name="Curl femoral", props=["bench_low"], frames=[
    P(hip=(300, 130), t=2, la=180, ka=4, hand=(515, 100)),
    P(hip=(300, 130), t=2, la=180, ka=112, hand=(515, 100))])

EX["ext_cuadriceps"] = dict(name="Extensión de cuádriceps", props=["seat"], frames=[
    P(hip=(250, 160), t=95, la=0, ka=95, sa=-80, ea=25),
    P(hip=(250, 160), t=95, la=0, ka=5, sa=-80, ea=25)])

EX["prensa"] = dict(name="Prensa de piernas", props=["press_seat", "press_plate"], frames=[
    P(hip=(200, 120), t=138, ank=(300, 205), hand=(222, 140), fa=80),
    P(hip=(200, 120), t=138, ank=(385, 268), hand=(222, 140), fa=80)])

EX["pantorrilla"] = dict(name="Elevación de pantorrilla", props=["step"], frames=[
    P(hip=(300, 279), t=90, ank=(300, 34), toe=(332, 46), sa=-92, ea=5),
    P(hip=(306, 313), t=90, ank=(306, 68), toe=(332, 46), sa=-92, ea=5)])

EX["lagartija"] = dict(name="Lagartija", props=["floor"], frames=[
    P(hip=(308, 145), t=27, ank=(90, 34), hand=(442, 15), fa=60),
    P(hip=(333, 64), t=7, ank=(90, 34), hand=(442, 15), fa=60)])

EX["lagartija_deficit"] = dict(name="Lagartija en déficit", props=["floor", "blocks"], frames=[
    P(hip=(302, 156), t=30, ank=(90, 34), hand=(432, 50), fa=60),
    P(hip=(334, 51), t=4, ank=(90, 34), hand=(432, 50), fa=60)])

EX["press_banca"] = dict(name="Press de banca", facing=-1, props=["floor", "bench_flat", "barbell_hands"], frames=[
    P(hip=(250, 140), t=2, ank=(150, 12), hand=(402, 335)),
    P(hip=(250, 140), t=2, ank=(150, 12), hand=(385, 152))])

EX["press_militar"] = dict(name="Press militar", props=["floor", "barbell_hands"], frames=[
    P(hip=(298, 252), t=90, ank=(300, 12), hand=(332, 412)),
    P(hip=(298, 252), t=90, ank=(300, 12), hand=(306, 594))])

EX["fondos"] = dict(name="Fondos", props=["pbars"], frames=[
    P(hip=(285, 340), t=86, hand=(300, 300), la=-100, ka=80),
    P(hip=(275, 245), t=75, hand=(300, 300), la=-110, ka=80)])

EX["dominada"] = dict(name="Dominada", props=["bar_high"], frames=[
    P(hip=(298, 262), t=90, hand=(300, 600), la=-90, ka=10),
    P(hip=(300, 380), t=95, hand=(300, 600), la=-80, ka=40)])

EX["remo_invertido"] = dict(name="Remo invertido", facing=-1, props=["floor", "bar_low"], frames=[
    P(hip=(339, 36), t=5, ank=(95, 15), hand=(440, 245)),
    P(hip=(307, 137), t=30, ank=(95, 15), hand=(440, 245))])

EX["remo_barra"] = dict(name="Remo con barra", props=["floor", "barbell_hands"], frames=[
    P(hip=(240, 205), t=30, ank=(300, 12), hand=(370, 92)),
    P(hip=(240, 205), t=30, ank=(300, 12), hand=(335, 200))])

EX["jalon"] = dict(name="Jalón al pecho", props=["seat_high", "cable_bar"], frames=[
    P(hip=(300, 160), t=92, la=0, ka=90, hand=(310, 505)),
    P(hip=(300, 160), t=102, la=0, ka=90, hand=(318, 338))])

EX["curl"] = dict(name="Curl de bíceps", props=["floor", "db_hands"], frames=[
    P(hip=(298, 252), t=90, ank=(300, 12), sa=-90, ea=5),
    P(hip=(298, 252), t=90, ank=(300, 12), sa=-88, ea=140)])

EX["ext_triceps"] = dict(name="Extensión de tríceps", props=["floor", "db_hands"], frames=[
    P(hip=(298, 252), t=90, ank=(300, 12), sa=92, ea=0),
    P(hip=(298, 252), t=90, ank=(300, 12), sa=95, ea=148)])

EX["plancha"] = dict(name="Plancha", props=["floor"], frames=[
    P(hip=(300, 96), t=8, ank=(70, 30), sa=-90, ea=90, fa=60),
    P(hip=(300, 101), t=7, ank=(70, 30), sa=-90, ea=90, fa=60)])

EX["hspu"] = dict(name="Flexión en pino", facing=-1, props=["floor", "wall"], frames=[
    P(hip=(300, 355), t=-92, hand=(330, 10), la=88, ka=0, fa=60),
    P(hip=(300, 265), t=-92, hand=(330, 10), la=88, ka=0, fa=60)])

EX["muscle_up"] = dict(name="Muscle-up", props=["bar_mid"], frames=[
    P(hip=(300, 65), t=90, hand=(300, 400), la=-90, ka=5),
    P(hip=(285, 230), t=80, hand=(300, 400), la=-80, ka=25),
    P(hip=(290, 310), t=70, hand=(300, 400), la=-95, ka=20),
    P(hip=(295, 445), t=88, hand=(300, 400), la=-95, ka=10)])

EX["front_lever"] = dict(name="Front lever", props=["bar_high"], frames=[
    P(hip=(395, 405), t=178, hand=(300, 600), la=135, ka=130, fa=90),
    P(hip=(395, 405), t=178, hand=(300, 600), la=0, ka=0, fa=90)])

# ---- lote 3: movilidad, estiramiento y agilidad (label: texto de la etiqueta; "ESTIRA" / "MOVILIZA")
EX["balanceo_pierna"] = dict(name="Balanceo de pierna", label="MOVILIZA", props=["floor"], frames=[
    P(hip=(298, 257), t=90, ank2=(300, 12), la=-122, ka=12, sa=-72, ea=70),
    P(hip=(298, 257), t=86, ank2=(300, 12), la=-28, ka=8, sa=-72, ea=70)])

EX["balanceo_brazos"] = dict(name="Balanceo de brazos", label="MOVILIZA", props=["floor"], frames=[
    P(hip=(298, 250), t=90, ank=(300, 12), sa=-112, ea=8),
    P(hip=(298, 250), t=90, ank=(300, 12), sa=-10, ea=8),
    P(hip=(298, 250), t=92, ank=(300, 12), sa=96, ea=8)])

EX["estocada_flexor"] = dict(name="Estocada baja (flexor de cadera)", label="ESTIRA", props=["floor"], frames=[
    P(hip=(262, 140), t=90, ank=(400, 12), ank2=(118, 20), toe2=(86, 14), sa=-82, ea=25),
    P(hip=(298, 120), t=97, ank=(400, 12), ank2=(118, 20), toe2=(86, 14), sa=94, ea=6)])

EX["sentadilla_profunda"] = dict(name="Sentadilla profunda sostenida", label="ESTIRA", props=["floor"], frames=[
    P(hip=(236, 80), t=62, ank=(300, 12), hand=(352, 150), fa=116),
    P(hip=(226, 70), t=76, ank=(300, 12), hand=(340, 168), fa=114)])

EX["pike_pie"] = dict(name="Flexión de tronco (pike) de pie", label="ESTIRA", props=["floor"], frames=[
    P(hip=(298, 250), t=88, ank=(300, 12), hand=(312, 214)),
    P(hip=(250, 238), t=-38, ank=(300, 12), hand=(346, 48))])

EX["colgado"] = dict(name="Colgado de la barra", label="ESTIRA", props=["bar_high"], frames=[
    P(hip=(298, 248), t=90, hand=(300, 600), la=-90, ka=6),
    P(hip=(298, 254), t=91, hand=(300, 600), la=-88, ka=12)])

EX["rodillas_altas"] = dict(name="Rodillas altas", props=["floor"], frames=[
    P(hip=(298, 257), t=88, la=2, ka=98, la2=-90, ka2=4, sa=-128, ea=70, sa2=-40, ea2=80, fa=80, fa2=90),
    P(hip=(298, 257), t=88, la=-90, ka=4, la2=2, ka2=98, sa=-40, ea=80, sa2=-128, ea2=70, fa=90, fa2=80)])

EX["sentadilla_salto"] = dict(name="Sentadilla con salto", props=["floor"], frames=[
    P(hip=(222, 135), t=58, ank=(300, 12), sa=-110, ea=10, fa=111),
    P(hip=(298, 250), t=88, ank=(300, 12), sa=50, ea=10, fa=90),
    P(hip=(300, 330), t=90, ank=(302, 88), sa=84, ea=8, fa=40)])

EX["pogo"] = dict(name="Saltos de tobillo (pogo)", props=["floor"], frames=[
    P(hip=(300, 257), t=90, ank=(300, 12), toe=(334, 12), sa=-80, ea=35),
    P(hip=(300, 300), t=90, ank=(300, 58), toe=(322, 32), sa=-76, ea=35)])

EX["zancada_salto"] = dict(name="Zancada con salto", props=["floor"], frames=[
    P(hip=(268, 142), t=88, ank=(392, 12), ank2=(132, 26), fa=90, fa2=18, sa=-130, ea=60, sa2=-40, ea2=70),
    P(hip=(272, 255), t=89, ank=(330, 62), ank2=(222, 62), fa=100, fa2=100, sa=-85, ea=65, sa2=-85, ea2=65),
    P(hip=(268, 142), t=88, ank=(132, 26), ank2=(392, 12), fa=18, fa2=90, sa=-40, ea=70, sa2=-130, ea2=60)])

EX["elev_laterales"] = dict(name="Elevaciones laterales", front=True, frames=[{}, {}])

MUSCLES = {
    "sentadilla": ("quads", "glutes"), "sentadilla_goblet": ("quads", "glutes"), "bulgara": ("quads", "glutes"),
    "pistol": ("quads", "glutes"), "pmr": ("hams", "glutes"), "peso_muerto": ("hams", "glutes", "back"),
    "hip_thrust": ("glutes", "hams"), "puente": ("glutes", "hams"), "nordico": ("hams",),
    "curl_femoral": ("hams",), "ext_cuadriceps": ("quads",), "prensa": ("quads", "glutes"),
    "pantorrilla": ("calves",), "lagartija": ("chest", "triceps", "delts"),
    "lagartija_deficit": ("chest", "triceps", "delts"), "press_banca": ("chest", "triceps", "delts"),
    "press_militar": ("delts", "triceps"), "fondos": ("chest", "triceps"), "dominada": ("back", "biceps"),
    "remo_invertido": ("back", "biceps"), "remo_barra": ("back", "biceps"), "jalon": ("back", "biceps"),
    "curl": ("biceps",), "ext_triceps": ("triceps",), "plancha": ("abs",), "hspu": ("delts", "triceps"),
    "muscle_up": ("back", "chest", "triceps"), "front_lever": ("back", "abs"), "elev_laterales": ("delts",),
    "balanceo_pierna": ("hams", "glutes"), "balanceo_brazos": ("delts", "chest"), "estocada_flexor": ("quads",),
    "sentadilla_profunda": ("glutes", "calves"), "pike_pie": ("hams", "calves"), "colgado": ("back",),
    "rodillas_altas": ("quads", "calves"), "sentadilla_salto": ("quads", "glutes", "calves"),
    "pogo": ("calves",), "zancada_salto": ("quads", "glutes"),
}
for _k, _m in MUSCLES.items():
    EX[_k]["muscles"] = _m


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


def _bar(d, T, x0, y, x1, w):
    d.line([T((x0, y)), T((x1, y))], fill=EQ, width=w)


def _post(d, T, s, x, y0, y1):
    d.line([T((x, y0)), T((x, y1))], fill=EQ_D, width=int(10 * s))


def draw_props(d, T, s, ex, p, layer):
    props = ex.get("props", [])
    if layer == "back":
        if "floor" in props or "step" in props:
            d.line([T((-40, 0)), T((740, 0))], fill=EQ_D, width=max(2, int(4 * s)))
        if "step" in props:
            d.rectangle([T((240, 44)), T((360, 0))], fill=EQ_D)
        if "bench_back" in props:
            d.rectangle([T((60, 104)), T((175, 84))], fill=EQ_D); _post(d, T, s, 110, 84, 0)
        if "bench_thrust" in props:
            d.rectangle([T((70, 118)), T((190, 0))], fill=EQ_D)
        if "bench_flat" in props:
            d.rectangle([T((150, 118)), T((470, 98))], fill=EQ_D); _post(d, T, s, 200, 98, 0); _post(d, T, s, 420, 98, 0)
        if "bench_low" in props:
            d.rectangle([T((200, 112)), T((520, 92))], fill=EQ_D); _post(d, T, s, 250, 92, 0); _post(d, T, s, 470, 92, 0)
        if "seat" in props:
            d.rectangle([T((180, 148)), T((380, 128))], fill=EQ_D); d.rectangle([T((180, 148)), T((200, 330))], fill=EQ_D); _post(d, T, s, 280, 128, 0)
        if "seat_high" in props:
            d.rectangle([T((230, 148)), T((380, 128))], fill=EQ_D); _post(d, T, s, 300, 128, 0)
            d.line([T((410, 175)), T((450, 175))], fill=EQ_D, width=int(16 * s))
            d.line([T((310, 700)), T((310, 560))], fill=EQ_D, width=int(4 * s))
        if "press_seat" in props:
            d.polygon([T((60, 240)), T((210, 100)), T((235, 125)), T((85, 265))], fill=EQ_D)
        if "pbars" in props:
            d.line([T((180, 300)), T((440, 300))], fill=EQ, width=int(12 * s))
            _post(d, T, s, 200, 300, -150); _post(d, T, s, 420, 300, -150)
        if "bar_high" in props:
            _bar(d, T, 160, 600, 440, int(12 * s)); _post(d, T, s, 170, 600, -150); _post(d, T, s, 430, 600, -150)
        if "bar_mid" in props:
            _bar(d, T, 160, 400, 440, int(12 * s)); _post(d, T, s, 170, 400, -150); _post(d, T, s, 430, 400, -150)
        if "bar_low" in props:
            _bar(d, T, 330, 245, 560, int(12 * s)); _post(d, T, s, 540, 245, 0)
        if "wall" in props:
            d.line([T((250, 0)), T((250, 700))], fill=EQ_D, width=int(14 * s))
        if "blocks" in props:
            d.rectangle([T((410, 48)), T((460, 0))], fill=EQ_D)
        if "anchor" in props:
            d.rectangle([T((150, 40)), T((200, 0))], fill=EQ_D)
    else:
        h = p["hand"]
        if "barbell_hands" in props:
            d.ellipse([T((h[0] - 48, h[1] + 48)), T((h[0] + 48, h[1] - 48))], outline=EQ, width=int(10 * s))
            d.ellipse([T((h[0] - 10, h[1] + 10)), T((h[0] + 10, h[1] - 10))], fill=EQ)
        if "barbell_hip" in props:
            c = (p["hip"][0], p["hip"][1] + 34)
            d.ellipse([T((c[0] - 46, c[1] + 46)), T((c[0] + 46, c[1] - 46))], outline=EQ, width=int(10 * s))
        if "db_hands" in props:
            d.line([T((h[0] - 26, h[1])), T((h[0] + 26, h[1]))], fill=EQ, width=int(12 * s))
            for dx in (-26, 26):
                d.rounded_rectangle([T((h[0] + dx - 9, h[1] + 22)), T((h[0] + dx + 9, h[1] - 22))], radius=int(4 * s), fill=EQ)
        if "press_plate" in props:
            a = p["toe"]
            d.line([T((a[0] - 50, a[1] + 64)), T((a[0] + 50, a[1] - 64))], fill=EQ, width=int(14 * s))
        if "cable_bar" in props:
            d.line([T((h[0] - 60, h[1])), T((h[0] + 60, h[1]))], fill=EQ, width=int(10 * s))
            d.line([T((310, 700)), T((h[0], h[1]))], fill=EQ_D, width=int(3 * s))


def draw_front(d, T, s, u):
    a = -78 + 78 * u
    cx = 350
    d.line([T((-40, 0)), T((740, 0))], fill=EQ_D, width=max(2, int(4 * s)))
    w = int(24 * s)
    for side in (-1, 1):
        d.line([T((cx + side * 28, 250)), T((cx + side * 34, 130)), T((cx + side * 36, 12))], fill=FG, width=w, joint="curve")
    d.line([T((cx, 250)), T((cx, 400))], fill=FG, width=int(34 * s))
    d.line([T((cx - 58, 400)), T((cx + 58, 400))], fill=FG, width=w)
    for side in (-1, 1):
        r = math.radians(a)
        hx, hy = cx + side * 58 + side * 190 * math.cos(r), 400 + 190 * math.sin(r)
        d.line([T((cx + side * 58, 400)), T((hx, hy))], fill=FG, width=w)
        d.rounded_rectangle([T((hx - 22, hy + 12)), T((hx + 22, hy - 12))], radius=int(4 * s), fill=EQ)
    d.ellipse([T((cx - HEAD_R, 455 + HEAD_R)), T((cx + HEAD_R, 455 - HEAD_R))], fill=FG)


def pose_at(ex, t, period=1.8):
    fr = ex["frames"]; facing = ex.get("facing", 1)
    n = len(fr)
    ph = (t / period) % 1.0
    x = (1 - math.cos(2 * math.pi * ph)) / 2 * (n - 1)   # ida y vuelta suave por los keyframes
    i = min(int(x), n - 2); f = x - i
    if n > 2:
        f = f * f * (3 - 2 * f)
    return solve(blend(fr[i], fr[i + 1], f), facing), (x / (n - 1) if n > 1 else 0)


PROP_PTS = {
    "floor": [(None, 0)], "step": [(240, 0), (360, 44)], "bench_back": [(60, 0), (175, 104)],
    "bench_thrust": [(70, 0), (190, 118)], "bench_flat": [(150, 0), (470, 118)], "bench_low": [(200, 0), (520, 112)],
    "seat": [(180, 0), (380, 330)], "seat_high": [(230, 0), (450, 175)], "press_seat": [(60, 100), (235, 265)],
    "pbars": [(180, 300), (440, 300)], "bar_high": [(160, 600), (440, 600)], "bar_mid": [(160, 400), (440, 400)],
    "bar_low": [(330, 245), (560, 245), (540, 0)], "wall": [(250, 0)], "blocks": [(410, 0), (460, 48)],
    "anchor": [(150, 0), (200, 40)],
}


def fit_box(key):
    """Caja (x0, y0, x1, y1) del modelo que contiene todo el movimiento, para encuadrar el avatar."""
    ex = EX[key]
    if key in _FIT:
        return _FIT[key]
    if ex.get("front"):
        _FIT[key] = (40, -10, 660, 520); return _FIT[key]
    xs, ys = [], []
    for k in range(24):
        p, _ = pose_at(ex, k * 1.8 / 24)
        for j in ("hip", "sh", "head", "knee", "knee2", "ank", "ank2", "toe", "toe2", "elb", "elb2", "hand", "hand2"):
            xs.append(p[j][0]); ys.append(p[j][1])
    m = 48
    x0, x1, y0, y1 = min(xs) - m, max(xs) + m, min(ys) - m, max(ys) + m
    for pr in ex.get("props", []):
        for (x, y) in PROP_PTS.get(pr, []):
            if x is not None:
                x0, x1 = min(x0, x - 12), max(x1, x + 12)
            y0, y1 = min(y0, y - 12), max(y1, y + 12)
    _FIT[key] = (x0, y0, x1, y1)
    return _FIT[key]


_FIT = {}


def draw_exercise(im, key, t, box, weighted=False, avatar=True):
    """Dibuja el ejercicio `key` en el instante t dentro de box=(x0, y0, x1, y1) de `im`.
    avatar=True: avatar musculoso con el músculo trabajado resaltado; False: figura de palitos."""
    from PIL import Image
    import avatar as AV
    ex = EX[key]
    x0, y0, x1, y1 = [int(v) for v in box]
    cw, ch = x1 - x0, y1 - y0
    SS = 2
    canvas = Image.new("RGBA", (cw * SS, ch * SS), (0, 0, 0, 0))
    fx0, fy0, fx1, fy1 = fit_box(key)
    s = SS * min(cw / (fx1 - fx0), ch / (fy1 - fy0), 1.6 * min(cw / 700, ch / 720))
    ox = (cw * SS - (fx1 - fx0) * s) / 2 - fx0 * s
    oy = (ch * SS + (fy1 - fy0) * s) / 2 + fy0 * s
    T = lambda q: (ox + q[0] * s, oy - q[1] * s)
    d = _ND(ImageDraw.Draw(canvas))
    muscles = ex.get("muscles", ())
    if ex.get("front"):
        u = (1 - math.cos(2 * math.pi * (t / 1.8))) / 2
        d.line([T((-40, 0)), T((740, 0))], fill=EQ_D, width=max(2, int(4 * s)))
        AV.draw_front(canvas, T, s, -78 + 78 * u, muscles, u)
    else:
        p, prog = pose_at(ex, t)
        draw_props(d, T, s, ex, p, "back")
        if avatar:
            AV.draw_side(canvas, T, s, p, ex.get("facing", 1), muscles, prog)
        else:
            w = int(24 * s); wt = int(34 * s)
            d.line([T(p["hip"]), T(p["knee2"]), T(p["ank2"]), T(p["toe2"])], fill=FAR, width=w, joint="curve")
            d.line([T(p["sh"]), T(p["elb2"]), T(p["hand2"])], fill=FAR, width=w, joint="curve")
            d.line([T(p["hip"]), T(p["sh"])], fill=FG, width=wt)
            hx, hy = p["head"]
            d.ellipse([T((hx - HEAD_R, hy + HEAD_R)), T((hx + HEAD_R, hy - HEAD_R))], fill=FG)
            d.line([T(p["hip"]), T(p["knee"]), T(p["ank"]), T(p["toe"])], fill=FG, width=w, joint="curve")
            d.line([T(p["sh"]), T(p["elb"]), T(p["hand"])], fill=FG, width=w, joint="curve")
        d = _ND(ImageDraw.Draw(canvas))
        draw_props(d, T, s, ex, p, "front")
        if weighted:
            hp = p["hip"]; c = (hp[0] - 10, hp[1] - 95)
            d.line([T(hp), T((c[0], c[1] + 40))], fill=EQ, width=max(2, int(4 * s)))
            d.ellipse([T((c[0] - 40, c[1] + 40)), T((c[0] + 40, c[1] - 40))], outline=EQ, width=int(12 * s))
    small = canvas.reduce(SS)
    if im.mode == "RGBA":
        im.alpha_composite(small, (x0, y0))
    else:
        im.paste(small, (x0, y0), small)


def check_anatomy():
    """Verifica en 48 instantes por ejercicio: largo de segmentos y sentido de flexión."""
    problems = []
    for key, ex in EX.items():
        if ex.get("front"):
            continue
        fc = ex.get("facing", 1)
        for k in range(48):
            p, _ = pose_at(ex, k * 1.8 / 48)
            if abs(math.hypot(p["sh"][0] - p["hip"][0], p["sh"][1] - p["hip"][1]) - TR) > 1:
                problems.append((key, k, "largo tronco"))
            for sfx in ("", "2"):
                ua = (p["elb" + sfx][0] - p["sh"][0], p["elb" + sfx][1] - p["sh"][1])
                fa = (p["hand" + sfx][0] - p["elb" + sfx][0], p["hand" + sfx][1] - p["elb" + sfx][1])
                th = (p["knee" + sfx][0] - p["hip"][0], p["knee" + sfx][1] - p["hip"][1])
                sh_ = (p["ank" + sfx][0] - p["knee" + sfx][0], p["ank" + sfx][1] - p["knee" + sfx][1])
                if abs(math.hypot(*ua) - UA) > 1 or abs(math.hypot(*fa) - FA) > 1:
                    problems.append((key, k, "largo brazo" + sfx))
                if abs(math.hypot(*th) - TH) > 1 or abs(math.hypot(*sh_) - SH) > 1:
                    problems.append((key, k, "largo pierna" + sfx))
                if cross(ua, fa) * fc < -0.02 * math.hypot(*ua) * math.hypot(*fa):
                    problems.append((key, k, "codo al revés" + sfx))
                if cross(th, sh_) * fc > 0.02 * math.hypot(*th) * math.hypot(*sh_):
                    problems.append((key, k, "rodilla al revés" + sfx))
    return problems
