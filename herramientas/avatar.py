"""Avatar musculoso de Ciencia del Fierro (vista lateral y frontal).

Usa los puntos articulares que calcula ejercicios.solve() (anatomía ya validada) y los "viste":
segmentos con volumen muscular, camiseta sin mangas con el logo Fe, shorts, tenis y cabello.
Los músculos trabajados se pintan en verde lima con una intensidad que sigue la contracción.
"""
import math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

FD = "/usr/share/fonts/opentype/inter/"

SKIN = (206, 150, 112)
SKIN_FAR = (146, 102, 76)
SKIN_LINE = (96, 62, 44)
SHIRT = (58, 63, 76)
SHIRT_LINE = (26, 28, 34)
SHORTS = (24, 26, 31)
SHORTS_FAR = (16, 17, 21)
SHOE = (236, 238, 242)
SHOE_FAR = (150, 154, 162)
SOLE = (200, 255, 61)
HAIR = (34, 26, 22)
ACC = (200, 255, 61)
DARK = (13, 15, 18)

HL_LO, HL_HI = (120, 170, 30), (214, 255, 84)
HLF_LO, HLF_HI = (84, 118, 22), (150, 196, 48)

# nombres en español para la etiqueta "TRABAJA:"
MUSCLE_NAMES = {
    "quads": "cuádriceps", "glutes": "glúteos", "hams": "isquios", "calves": "pantorrillas",
    "chest": "pecho", "back": "espalda", "biceps": "bíceps", "triceps": "tríceps",
    "delts": "hombros", "abs": "abdomen",
}


def _mix(a, b, u):
    return tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3))


def _bump(t, c, w):
    if abs(t - c) >= w:
        return 0.0
    return math.cos(math.pi / 2 * (t - c) / w) ** 2


def _lerp(a, b, t):
    return a + (b - a) * t


def _pw(points, t):
    """Interpolación lineal por tramos [(t, valor), ...]."""
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t <= t1:
            return _lerp(v0, v1, (t - t0) / (t1 - t0) if t1 > t0 else 0)
    return points[-1][1]


# perfiles: (anterior, posterior) medio-ancho en unidades del modelo, t de la articulación proximal a la distal
PROFILES = {
    "ua": lambda t: (_lerp(21, 12, t) + 10 * _bump(t, 0.45, 0.38), _lerp(22, 13, t) + 11 * _bump(t, 0.33, 0.36)),
    "fa": lambda t: (_lerp(15, 9, t) + 3 * _bump(t, 0.22, 0.3), _lerp(16, 9, t) + 6 * _bump(t, 0.22, 0.32)),
    "th": lambda t: (_lerp(30, 16, t) + 10 * _bump(t, 0.45, 0.42), _lerp(31, 16, t) + 7 * _bump(t, 0.35, 0.38)),
    "sh": lambda t: (_lerp(14, 9, t), _lerp(15, 9, t) + 14 * _bump(t, 0.28, 0.27)),
}
TORSO_ANT = [(0, 27), (0.35, 25), (0.58, 33), (0.78, 45), (0.93, 34), (1.0, 24)]
TORSO_POST = [(0, 33), (0.3, 27), (0.55, 34), (0.8, 44), (0.95, 34), (1.0, 26)]


def _rot(v, deg):
    r = math.radians(deg)
    return (v[0] * math.cos(r) - v[1] * math.sin(r), v[0] * math.sin(r) + v[1] * math.cos(r))


def _unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l = math.hypot(dx, dy) or 1
    return (dx / l, dy / l), l


def _limb_shape(a, b, prof, n_ant, t0=0.0, t1=1.0, part="all", inset=0.0, N=14):
    """Polígono del segmento a->b (o de una franja muscular)."""
    v, L = _unit(a, b)
    left, right = [], []
    for i in range(N + 1):
        t = t0 + (t1 - t0) * i / N
        ant, post = prof(t)
        px, py = a[0] + v[0] * L * t, a[1] + v[1] * L * t
        if part == "all":
            left.append((px + n_ant[0] * ant, py + n_ant[1] * ant))
            right.append((px - n_ant[0] * post, py - n_ant[1] * post))
        elif part == "ant":
            left.append((px + n_ant[0] * (ant - inset), py + n_ant[1] * (ant - inset)))
            right.append((px + n_ant[0] * ant * 0.08, py + n_ant[1] * ant * 0.08))
        else:  # post
            left.append((px - n_ant[0] * (post - inset), py - n_ant[1] * (post - inset)))
            right.append((px - n_ant[0] * post * 0.08, py - n_ant[1] * post * 0.08))
    return left + right[::-1]


@lru_cache(maxsize=64)
def _logo(px):
    """Logo Fe (kettlebell con recuadro de la tabla periódica) de px x px, en RGBA."""
    S = px * 4
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    tile = (int(S * 0.08), int(S * 0.34), int(S * 0.92), int(S * 0.98))
    hw = int(S * 0.13)
    d.rounded_rectangle([int(S * 0.12), int(S * 0.04), int(S * 0.88), int(S * 0.52)], radius=int(S * 0.2), fill=ACC)
    d.rounded_rectangle([int(S * 0.12) + hw, int(S * 0.04) + hw, int(S * 0.88) - hw, int(S * 0.52) - int(S * 0.04)],
                        radius=int(S * 0.12), fill=(0, 0, 0, 0))
    d.rounded_rectangle(tile, radius=int(S * 0.12), fill=ACC)
    f = ImageFont.truetype(FD + "InterDisplay-Black.otf", int(S * 0.42))
    d.text(((tile[0] + tile[2]) / 2, (tile[1] + tile[3]) / 2 + S * 0.01), "Fe", font=f, fill=DARK, anchor="mm")
    return im.resize((px, px), Image.LANCZOS)


class Painter:
    def __init__(self, canvas, T, s):
        self.c = canvas
        self.d = ImageDraw.Draw(canvas)
        self.T = T
        self.s = s

    def poly(self, pts, fill, outline=None, w=0):
        P = [self.T(p) for p in pts]
        if outline and w:
            self.d.polygon(P, fill=fill, outline=outline, width=max(1, int(w * self.s)))
        else:
            self.d.polygon(P, fill=fill)

    def circle(self, c, r, fill, outline=None, w=0):
        x, y = self.T(c); R = r * self.s
        if outline and w:
            self.d.ellipse([x - R, y - R, x + R, y + R], fill=fill, outline=outline, width=max(1, int(w * self.s)))
        else:
            self.d.ellipse([x - R, y - R, x + R, y + R], fill=fill)

    def line(self, pts, fill, w):
        self.d.line([self.T(p) for p in pts], fill=fill, width=max(1, int(w * self.s)), joint="curve")


def _limb(pt, a, b, kind, n_ant, color, line_col, hl=None):
    prof = PROFILES[kind]
    pt.poly(_limb_shape(a, b, prof, n_ant), color, line_col, 2.2)
    if hl:
        side, col = hl
        pt.poly(_limb_shape(a, b, prof, n_ant, 0.12, 0.88, side, inset=2.5), col)


def _hl_col(muscles, name, pulse, far=False):
    if name not in muscles:
        return None
    lo, hi = (HLF_LO, HLF_HI) if far else (HL_LO, HL_HI)
    return _mix(lo, hi, pulse)


def draw_side(canvas, T, s, p, facing, muscles=(), pulse=0.5):
    pt = Painter(canvas, T, s)
    tv, _ = _unit(p["hip"], p["sh"])
    n_torso = _rot(tv, -90 * facing)          # anterior del tronco

    def n_limb(a, b):
        v, _ = _unit(a, b)
        return _rot(v, 90 * facing)            # anterior de un miembro (apunta lejos de la raíz)

    def leg(sfx, far):
        hip, kn, an, toe = p["hip"], p["knee" + sfx], p["ank" + sfx], p["toe" + sfx]
        skin = SKIN_FAR if far else SKIN
        nt, ns = n_limb(hip, kn), n_limb(kn, an)
        th_hl = ("ant", _hl_col(muscles, "quads", pulse, far)) if "quads" in muscles else \
                (("post", _hl_col(muscles, "hams", pulse, far)) if "hams" in muscles else None)
        _limb(pt, kn, an, "sh", ns, skin, SKIN_LINE,
              ("post", _hl_col(muscles, "calves", pulse, far)) if "calves" in muscles else None)
        _limb(pt, hip, kn, "th", nt, skin, SKIN_LINE, th_hl)
        if "quads" in muscles and "hams" in muscles:
            pt.poly(_limb_shape(hip, kn, PROFILES["th"], nt, 0.12, 0.88, "post", 2.5), _hl_col(muscles, "hams", pulse, far))
        pt.circle(kn, 17, skin)
        # shorts: mitad superior del muslo
        pt.poly(_limb_shape(hip, kn, lambda t: tuple(x + 3 for x in PROFILES["th"](t)), nt, 0.0, 0.46),
                SHORTS_FAR if far else SHORTS, SHIRT_LINE, 2)
        # tenis
        fv, _ = _unit(an, toe)
        up = _rot(fv, 90 * facing)
        heel = (an[0] - fv[0] * 12, an[1] - fv[1] * 12)
        tip = (toe[0] + fv[0] * 10, toe[1] + fv[1] * 10)
        shoe = [(heel[0] - up[0] * 9, heel[1] - up[1] * 9), (tip[0] - up[0] * 9, tip[1] - up[1] * 9),
                (tip[0] + up[0] * 6, tip[1] + up[1] * 6), (an[0] + up[0] * 15, an[1] + up[1] * 15),
                (heel[0] + up[0] * 12, heel[1] + up[1] * 12)]
        pt.poly(shoe, SHOE_FAR if far else SHOE, SHIRT_LINE, 2)
        pt.line([(heel[0] - up[0] * 8, heel[1] - up[1] * 8), (tip[0] - up[0] * 8, tip[1] - up[1] * 8)],
                SOLE if not far else HLF_LO, 4)

    def arm(sfx, far):
        sh, el, ha = p["sh"], p["elb" + sfx], p["hand" + sfx]
        skin = SKIN_FAR if far else SKIN
        nu, nf = n_limb(sh, el), n_limb(el, ha)
        ua_hl = ("ant", _hl_col(muscles, "biceps", pulse, far)) if "biceps" in muscles else \
                (("post", _hl_col(muscles, "triceps", pulse, far)) if "triceps" in muscles else None)
        dcol = _hl_col(muscles, "delts", pulse, far)
        pt.circle(sh, 23, dcol or skin, SKIN_LINE, 2)
        _limb(pt, el, ha, "fa", nf, skin, SKIN_LINE)
        _limb(pt, sh, el, "ua", nu, skin, SKIN_LINE, ua_hl)
        if dcol:
            pt.poly(_limb_shape(sh, el, PROFILES["ua"], nu, 0.0, 0.26), dcol)
            pt.circle(sh, 21, dcol)
        pt.circle(el, 13, skin)
        pt.circle(ha, 12.5, skin, SKIN_LINE, 2)

    # lado lejano
    leg("2", True)
    arm("2", True)
    # tronco
    hip, sh = p["hip"], p["sh"]
    prof_t = lambda t: (_pw(TORSO_ANT, t), _pw(TORSO_POST, t))
    # glúteos
    # cuello
    pt.line([sh, (sh[0] + tv[0] * 32, sh[1] + tv[1] * 32)], SKIN, 26)
    # camiseta (tronco completo) y shorts (parte baja)
    pt.poly(_limb_shape(hip, sh, prof_t, n_torso), SHIRT, SHIRT_LINE, 2.5)
    pt.poly(_limb_shape(hip, sh, lambda t: (prof_t(t)[0] + 1.5, prof_t(t)[1] + 1.5), n_torso, 0.0, 0.2), SHORTS, SHIRT_LINE, 2)
    pt.line([(hip[0] + tv[0] * 30 - n_torso[0] * 2, hip[1] + tv[1] * 30 - n_torso[1] * 2),
             (hip[0] + tv[0] * 30 + n_torso[0] * 20, hip[1] + tv[1] * 30 + n_torso[1] * 20)], ACC, 3)
    thv, _ = _unit(hip, p["knee"])
    gl = (hip[0] - n_torso[0] * 5 + thv[0] * 12, hip[1] - n_torso[1] * 5 + thv[1] * 12)
    pt.circle(gl, 26, SHORTS)
    if "glutes" in muscles:
        pt.circle(gl, 21, _hl_col(muscles, "glutes", pulse))
    for name, side, a0, a1 in (("chest", "ant", 0.6, 0.94), ("abs", "ant", 0.22, 0.6), ("back", "post", 0.45, 0.95)):
        col = _hl_col(muscles, name, pulse)
        if col:
            pt.poly(_limb_shape(hip, sh, prof_t, n_torso, a0, a1, side, inset=3), col)
    # logo Fe en la camiseta
    lp = (hip[0] + tv[0] * 150 * 0.66 + n_torso[0] * 8, hip[1] + tv[1] * 150 * 0.66 + n_torso[1] * 8)
    size = max(8, int(36 * s))
    lg = _logo(size).rotate(math.degrees(math.atan2(tv[1], tv[0])) - 90, resample=Image.BICUBIC, expand=True)
    x, y = T(lp)
    canvas.alpha_composite(lg, (int(x - lg.width / 2), int(y - lg.height / 2)))
    # cabeza
    hc = p["head"]
    pt.circle(hc, 31, SKIN, SKIN_LINE, 2)
    # cabello: media luna hacia arriba y atrás
    back = (-n_torso[0], -n_torso[1])
    hair_c = (hc[0] + tv[0] * 7 + back[0] * 6, hc[1] + tv[1] * 7 + back[1] * 6)
    hair = []
    for k in range(13):
        a = -100 + 200 * k / 12
        dvec = _rot(tv, a)
        hair.append((hair_c[0] + dvec[0] * 28, hair_c[1] + dvec[1] * 28))
    for k in range(13):
        a = 100 - 200 * k / 12
        dvec = _rot(tv, a)
        hair.append((hc[0] + dvec[0] * 22 + tv[0] * 4, hc[1] + dvec[1] * 22 + tv[1] * 4))
    pt.poly(hair, HAIR)
    eye = (hc[0] + tv[0] * 4 + n_torso[0] * 18, hc[1] + tv[1] * 4 + n_torso[1] * 18)
    pt.circle(eye, 3.6, (30, 24, 22))
    nose = [(hc[0] + n_torso[0] * 29 + tv[0] * 2, hc[1] + n_torso[1] * 29 + tv[1] * 2),
            (hc[0] + n_torso[0] * 37 - tv[0] * 4, hc[1] + n_torso[1] * 37 - tv[1] * 4),
            (hc[0] + n_torso[0] * 29 - tv[0] * 9, hc[1] + n_torso[1] * 29 - tv[1] * 9)]
    pt.poly(nose, SKIN)
    # lado cercano
    leg("", False)
    arm("", False)


def draw_front(canvas, T, s, arm_deg, muscles=("delts",), pulse=0.5):
    """Vista frontal (elevaciones laterales). arm_deg: ángulo del brazo respecto a la horizontal."""
    pt = Painter(canvas, T, s)
    cx = 350
    up = (0, 1)
    # piernas
    for side in (-1, 1):
        hip = (cx + side * 30, 252); kn = (cx + side * 36, 132); an = (cx + side * 38, 18)
        n = (side, 0)
        pt.poly(_limb_shape(kn, an, lambda t: (_lerp(15, 9, t) + 6 * _bump(t, 0.28, 0.3), _lerp(15, 9, t) + 6 * _bump(t, 0.28, 0.3)), n), SKIN, SKIN_LINE, 2.2)
        pt.poly(_limb_shape(hip, kn, lambda t: (_lerp(31, 17, t) + 7 * _bump(t, 0.45, 0.4), _lerp(26, 16, t) + 5 * _bump(t, 0.4, 0.4)), n), SKIN, SKIN_LINE, 2.2)
        pt.circle(kn, 17, SKIN)
        pt.poly([(an[0] - 16, 30), (an[0] + 16, 30), (an[0] + 20, 2), (an[0] - 20, 2)], SHOE, SHIRT_LINE, 2)
        pt.line([(an[0] - 19, 4), (an[0] + 19, 4)], SOLE, 4)
    # shorts
    pt.poly([(cx - 62, 275), (cx + 62, 275), (cx + 70, 190), (cx + 8, 190), (cx, 225), (cx - 8, 190), (cx - 70, 190)], SHORTS, SHIRT_LINE, 2)
    # brazos
    for side in (-1, 1):
        shp = (cx + side * 66, 398)
        r = math.radians(arm_deg)
        v = (side * math.cos(r), math.sin(r))
        el = (shp[0] + v[0] * 100, shp[1] + v[1] * 100)
        ha = (el[0] + v[0] * 95, el[1] + v[1] * 95)
        n = (-v[1] * side, v[0] * side)
        n = n if n[1] >= 0 else (-n[0], -n[1])
        pt.poly(_limb_shape(el, ha, PROFILES["fa"], n), SKIN, SKIN_LINE, 2.2)
        pt.poly(_limb_shape(shp, el, PROFILES["ua"], n), SKIN, SKIN_LINE, 2.2)
        pt.circle(el, 13, SKIN)
        pt.circle(ha, 12.5, SKIN, SKIN_LINE, 2)
        d0 = (ha[0] - v[1] * 22, ha[1] + v[0] * 22); d1 = (ha[0] + v[1] * 22, ha[1] - v[0] * 22)
        pt.line([d0, d1], (150, 158, 172), 9)
        for dd in (d0, d1):
            pt.circle(dd, 11, (150, 158, 172))
    # tronco en V (camiseta)
    torso = [(cx - 48, 262), (cx + 48, 262), (cx + 60, 330), (cx + 84, 392), (cx + 58, 420),
             (cx - 58, 420), (cx - 84, 392), (cx - 60, 330)]
    pt.poly(torso, SHIRT, SHIRT_LINE, 2.5)
    pt.line([(cx - 50, 268), (cx + 50, 268)], ACC, 3)
    # deltoides
    for side in (-1, 1):
        col = _hl_col(muscles, "delts", pulse) or SKIN
        pt.circle((cx + side * 70, 400), 27, col, SKIN_LINE, 2)
    # cuello y cabeza
    pt.line([(cx, 415), (cx, 445)], SKIN, 30)
    pt.circle((cx, 466), 31, SKIN, SKIN_LINE, 2)
    hair = [(cx - 31, 470), (cx - 28, 488), (cx - 14, 499), (cx + 14, 499), (cx + 28, 488), (cx + 31, 470), (cx + 20, 482), (cx - 20, 482)]
    pt.poly(hair, HAIR)
    for side in (-1, 1):
        pt.circle((cx + side * 11, 466), 3.4, (30, 24, 22))
    # logo
    size = max(8, int(42 * s))
    lg = _logo(size)
    x, y = T((cx, 362))
    canvas.alpha_composite(lg, (int(x - lg.width / 2), int(y - lg.height / 2)))
