"""Avatar musculoso de Ciencia del Fierro (vista lateral y frontal).

Usa los puntos articulares que calcula ejercicios.solve() (anatomía ya validada) y los "viste":
segmentos con volumen muscular, camiseta sin mangas con el logo Fe, shorts, tenis y cabello.
Los músculos trabajados se pintan en verde lima con una intensidad que sigue la contracción.
"""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

FD = "/usr/share/fonts/opentype/inter/"

SKIN = (212, 158, 120)          # mismo tono que el narrador (personaje.py)
SKIN_FAR = (152, 106, 80)
SKIN_LINE = (72, 40, 28)
NECK = (186, 132, 100)
HAIR_H = (118, 84, 60)
STUBBLE = (88, 66, 60, 38)
EYE_W = (246, 242, 236)
IRIS = (70, 44, 26)
LIP = (164, 106, 88)
SHIRT = (58, 63, 76)
SHIRT_LINE = (26, 28, 34)
SHORTS = (24, 26, 31)
SHORTS_FAR = (16, 17, 21)
SHOE = (236, 238, 242)
SHOE_FAR = (150, 154, 162)
SOLE = (200, 255, 61)
HAIR = (28, 19, 15)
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
    """Dibuja sobre el lienzo. Entre begin() y end() las piezas de un miembro van a una capa propia sin
    contornos internos; end() les da volumen y UN solo contorno exterior (que se desvanece en la unión con
    el cuerpo), para que cada miembro se vea de una sola pieza."""

    def __init__(self, canvas, T, s):
        self.c = canvas
        self.d = ImageDraw.Draw(canvas)
        self.T = T
        self.s = s
        self.layer = None

    def _target(self):
        return self.layer if self.layer is not None else self.c

    def poly(self, pts, fill, outline=None, w=0):
        P = [self.T(p) for p in pts]
        tgt = self._target()
        if len(fill) == 4:                              # translúcido: se mezcla sobre lo ya dibujado
            xs = [q[0] for q in P]; ys = [q[1] for q in P]
            x0, y0 = max(0, int(min(xs)) - 2), max(0, int(min(ys)) - 2)
            x1, y1 = min(tgt.width, int(max(xs)) + 3), min(tgt.height, int(max(ys)) + 3)
            if x1 - x0 < 1 or y1 - y0 < 1:
                return
            lay = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
            ImageDraw.Draw(lay).polygon([(x - x0, y - y0) for x, y in P], fill=fill)
            tgt.alpha_composite(lay, (x0, y0))
        elif outline and w and self.layer is None:
            self.d.polygon(P, fill=fill, outline=outline, width=max(1, int(w * self.s)))
        else:
            self.d.polygon(P, fill=fill)

    def outline(self, pts, color, w):
        P = [self.T(p) for p in pts]
        self.d.line(P + [P[0]], fill=color, width=max(1, int(w * self.s)), joint="curve")

    def circle(self, c, r, fill, outline=None, w=0):
        x, y = self.T(c); R = r * self.s
        if outline and w and self.layer is None:
            self.d.ellipse([x - R, y - R, x + R, y + R], fill=fill, outline=outline, width=max(1, int(w * self.s)))
        else:
            self.d.ellipse([x - R, y - R, x + R, y + R], fill=fill)

    def line(self, pts, fill, w):
        self.d.line([self.T(p) for p in pts], fill=fill, width=max(1, int(w * self.s)), joint="curve")

    def begin(self):
        self.layer = Image.new("RGBA", self.c.size, (0, 0, 0, 0))
        self._d0 = self.d
        self.d = ImageDraw.Draw(self.layer)

    def end(self, attach=None, r0=18.0, r1=24.0, depth=7.0, dark=0.42, light=0.2, line=None, w=2.2):
        lay, self.layer, self.d = self.layer, None, self._d0
        bb = lay.getchannel("A").getbbox()
        if not bb:
            return
        dpx = max(2, int(depth * self.s))
        wpx = max(1, int(w * self.s))
        pad = 2 * dpx + wpx + 6
        box = (max(0, bb[0] - pad), max(0, bb[1] - pad), min(lay.width, bb[2] + pad), min(lay.height, bb[3] + pad))
        crop = lay.crop(box)
        m = crop.getchannel("A")
        bl = ImageFilter.GaussianBlur(dpx * 0.6)
        shd = ImageChops.multiply(ImageChops.subtract(m, ImageChops.offset(m, -dpx, -dpx)).filter(bl), m)
        hil = ImageChops.multiply(ImageChops.subtract(m, ImageChops.offset(m, dpx, dpx)).filter(bl), m)
        for col, msk, k in (((58, 28, 16), shd, dark), ((255, 236, 214), hil, light)):
            sl = Image.new("RGBA", m.size, col + (0,))
            sl.putalpha(msk.point(lambda v, k=k: int(v * k)))
            crop.alpha_composite(sl)
        crop.putalpha(m)
        ring = ImageChops.subtract(m.filter(ImageFilter.MaxFilter(2 * (wpx // 2) + 1)), m)
        if attach is not None:
            ax, ay = self.T(attach)
            yy, xx = np.mgrid[box[1]:box[3], box[0]:box[2]]
            dist = np.hypot(xx - ax, yy - ay) / self.s
            fade = np.clip((dist - r0) / max(1.0, r1 - r0), 0, 1)
            ring = Image.fromarray((np.asarray(ring, np.float32) * fade).astype(np.uint8), "L")
        ol = Image.new("RGBA", m.size, (line or SKIN_LINE) + (0,))
        ol.putalpha(ring)
        self.c.alpha_composite(crop, box[:2])
        self.c.alpha_composite(ol, box[:2])

    def shade(self, shapes, depth=7.0, dark=0.42, light=0.2):
        """Volumen de ilustración: sombra suave en los bordes de abajo-derecha y luz en los de arriba-izquierda
        de la unión de las formas [("poly", pts) | ("circle", c, r)]."""
        polys, circs = [], []
        for sh in shapes:
            if sh[0] == "poly":
                polys.append([self.T(p) for p in sh[1]])
            else:
                x, y = self.T(sh[1]); circs.append((x, y, sh[2] * self.s))
        xs = [q[0] for P in polys for q in P] + [x - R for x, y, R in circs] + [x + R for x, y, R in circs]
        ys = [q[1] for P in polys for q in P] + [y - R for x, y, R in circs] + [y + R for x, y, R in circs]
        if not xs:
            return
        d = max(2, int(depth * self.s))
        pad = 2 * d + 4
        x0, y0 = max(0, int(min(xs)) - pad), max(0, int(min(ys)) - pad)
        x1, y1 = min(self.c.width, int(max(xs)) + pad + 1), min(self.c.height, int(max(ys)) + pad + 1)
        if x1 - x0 < 2 or y1 - y0 < 2:
            return
        m = Image.new("L", (x1 - x0, y1 - y0), 0); dm = ImageDraw.Draw(m)
        for P in polys:
            dm.polygon([(x - x0, y - y0) for x, y in P], fill=255)
        for x, y, R in circs:
            dm.ellipse([x - R - x0, y - R - y0, x + R - x0, y + R - y0], fill=255)
        bl = ImageFilter.GaussianBlur(d * 0.6)
        shd = ImageChops.multiply(ImageChops.subtract(m, ImageChops.offset(m, -d, -d)).filter(bl), m)
        hil = ImageChops.multiply(ImageChops.subtract(m, ImageChops.offset(m, d, d)).filter(bl), m)
        for col, msk, k in (((58, 28, 16), shd, dark), ((255, 236, 214), hil, light)):
            lay = Image.new("RGBA", m.size, col + (0,))
            lay.putalpha(msk.point(lambda v, k=k: int(v * k)))
            self.c.alpha_composite(lay, (x0, y0))


def _limb(pt, a, b, kind, n_ant, color, line_col, hl=None):
    prof = PROFILES[kind]
    shape = _limb_shape(a, b, prof, n_ant)
    pt.poly(shape, color, line_col, 2.2)
    if hl:
        side, col = hl
        pt.poly(_limb_shape(a, b, prof, n_ant, 0.12, 0.88, side, inset=2.5), col)
    return shape


def _hl_col(muscles, name, pulse, far=False):
    if name not in muscles:
        return None
    lo, hi = (HLF_LO, HLF_HI) if far else (HL_LO, HL_HI)
    return _mix(lo, hi, pulse)


HEAD_PTS = [(-12, -22), (-26, -10), (-31, 4), (-29, 18), (-22, 29), (-10, 35), (4, 36), (16, 31), (24, 22),
            (27, 12), (25.5, 7), (30, 1), (37, -6), (32, -9.5), (29, -11), (31, -15), (29, -18), (31, -21),
            (30, -27), (25, -33), (12, -33), (0, -29)]
HAIR_PTS = [(-26, -6), (-18, 1), (-12, 11), (-2, 18), (10, 23), (20, 26), (24, 30), (28, 36), (25, 42), (14, 46),
            (0, 46), (-14, 42), (-25, 34), (-31, 20), (-32, 6)]
STUB_PTS = [(2, -27), (12, -20), (24, -16), (28, -19), (30, -26), (25, -32), (12, -32), (0, -28)]


def _head_side(pt, hc, f, u):
    P = lambda x, y: (hc[0] + f[0] * x + u[0] * y, hc[1] + f[1] * x + u[1] * y)
    head = [P(x, y) for x, y in HEAD_PTS]
    pt.poly(head, SKIN)
    pt.poly([P(x, y) for x, y in STUB_PTS], STUBBLE)
    pt.shade([("poly", head)], 8, 0.4, 0.2)
    pt.outline(head, SKIN_LINE, 2)
    ear = [P(-5 + 6 * math.cos(a), 1 + 9 * math.sin(a)) for a in [k * math.pi / 8 for k in range(16)]]
    pt.poly(ear, SKIN, SKIN_LINE, 1.6)
    pt.line([P(-7, 6), P(-3, 4), P(-4, -3)], (150, 96, 70), 1.4)
    # ojo, ceja, nariz, boca
    pt.poly([P(15, 6.2), P(19, 8.4), P(23.4, 6.8), P(19.5, 4.6)], EYE_W)
    pt.circle(P(20.6, 6.4), 2.1, IRIS)
    pt.line([P(14.6, 6.6), P(19, 8.8), P(23.8, 7.2)], SKIN_LINE, 1.5)
    pt.line([P(13, 12.4), P(19, 13.6), P(26, 12)], HAIR, 3.2)
    pt.line([P(30, -6.5), P(33, -8)], SKIN_LINE, 1.3)
    pt.line([P(27, -16.4), P(30.5, -16.8)], LIP, 1.6)
    # cabello con copete y brillos
    hair = [P(x, y) for x, y in HAIR_PTS]
    pt.poly(hair, HAIR)
    for pts_, w in (([(20, 38), (6, 42), (-10, 38), (-22, 28)], 2.2), ([(24, 31), (10, 35), (-6, 32)], 1.8),
                    ([(14, 28), (0, 28), (-14, 22)], 1.4)):
        pt.line([P(x, y) for x, y in pts_], HAIR_H, w)
    pt.shade([("poly", hair)], 5, 0.3, 0.12)
    pt.outline(hair, (16, 10, 8), 1.6)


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
        pt.begin()
        shin = _limb(pt, kn, an, "sh", ns, skin, SKIN_LINE,
                     ("post", _hl_col(muscles, "calves", pulse, far)) if "calves" in muscles else None)
        thigh = _limb(pt, hip, kn, "th", nt, skin, SKIN_LINE, th_hl)
        if "quads" in muscles and "hams" in muscles:
            pt.poly(_limb_shape(hip, kn, PROFILES["th"], nt, 0.12, 0.88, "post", 2.5), _hl_col(muscles, "hams", pulse, far))
        pt.circle(kn, 17, skin)
        # shorts: mitad superior del muslo
        shorts = _limb_shape(hip, kn, lambda t: tuple(x + 3 for x in PROFILES["th"](t)), nt, 0.0, 0.46)
        pt.poly(shorts, SHORTS_FAR if far else SHORTS, SHIRT_LINE, 2)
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
        pt.end(attach=hip, r0=24, r1=34, depth=8, dark=0.36 if far else 0.42)

    def arm(sfx, far):
        sh, el, ha = p["sh"], p["elb" + sfx], p["hand" + sfx]
        skin = SKIN_FAR if far else SKIN
        nu, nf = n_limb(sh, el), n_limb(el, ha)
        ua_hl = ("ant", _hl_col(muscles, "biceps", pulse, far)) if "biceps" in muscles else \
                (("post", _hl_col(muscles, "triceps", pulse, far)) if "triceps" in muscles else None)
        dcol = _hl_col(muscles, "delts", pulse, far)
        pt.begin()
        pt.circle(sh, 23, dcol or skin, SKIN_LINE, 2)
        fore = _limb(pt, el, ha, "fa", nf, skin, SKIN_LINE)
        upper = _limb(pt, sh, el, "ua", nu, skin, SKIN_LINE, ua_hl)
        if dcol:
            pt.poly(_limb_shape(sh, el, PROFILES["ua"], nu, 0.0, 0.26), dcol)
            pt.circle(sh, 21, dcol)
        pt.circle(el, 13, skin)
        pt.circle(ha, 12.5, skin, SKIN_LINE, 2)
        pt.end(attach=sh, r0=14, r1=24, depth=6.5, dark=0.36 if far else 0.42)

    # lado lejano
    leg("2", True)
    arm("2", True)
    # tronco
    hip, sh = p["hip"], p["sh"]
    prof_t = lambda t: (_pw(TORSO_ANT, t), _pw(TORSO_POST, t))
    # glúteos
    # cuello
    pt.begin()
    pt.line([sh, (sh[0] + tv[0] * 32, sh[1] + tv[1] * 32)], NECK, 26)
    # camiseta (tronco completo) y shorts (parte baja)
    torso = _limb_shape(hip, sh, prof_t, n_torso)
    pt.poly(torso, SHIRT, SHIRT_LINE, 2.5)
    shorts = _limb_shape(hip, sh, lambda t: (prof_t(t)[0] + 1.5, prof_t(t)[1] + 1.5), n_torso, 0.0, 0.2)
    pt.poly(shorts, SHORTS, SHIRT_LINE, 2)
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
    pt.end(depth=11, dark=0.45, light=0.16, line=SHIRT_LINE, w=2.4)
    # ribete lima del cuello de la camiseta
    pt.line([(sh[0] + n_torso[0] * 20 - tv[0] * 4, sh[1] + n_torso[1] * 20 - tv[1] * 4),
             (sh[0] + n_torso[0] * 4 + tv[0] * 6, sh[1] + n_torso[1] * 4 + tv[1] * 6)], ACC, 3)
    # logo Fe en la camiseta
    lp = (hip[0] + tv[0] * 150 * 0.66 + n_torso[0] * 8, hip[1] + tv[1] * 150 * 0.66 + n_torso[1] * 8)
    size = max(8, int(36 * s))
    lg = _logo(size).rotate(math.degrees(math.atan2(tv[1], tv[0])) - 90, resample=Image.BICUBIC, expand=True)
    x, y = T(lp)
    canvas.alpha_composite(lg, (int(x - lg.width / 2), int(y - lg.height / 2)))
    # cabeza de perfil (mismo personaje que el narrador)
    _head_side(pt, p["head"], n_torso, tv)
    # lado cercano
    leg("", False)
    arm("", False)


def draw_front(canvas, T, s, arm_deg, muscles=("delts",), pulse=0.5):
    """Vista frontal (elevaciones laterales). arm_deg: ángulo del brazo respecto a la horizontal."""
    pt = Painter(canvas, T, s)
    cx = 350
    up = (0, 1)
    # piernas (cada una de una sola pieza)
    for side in (-1, 1):
        hip = (cx + side * 30, 252); kn = (cx + side * 36, 132); an = (cx + side * 38, 18)
        n = (side, 0)
        pt.begin()
        pt.poly(_limb_shape(kn, an, lambda t: (_lerp(15, 9, t) + 6 * _bump(t, 0.28, 0.3), _lerp(15, 9, t) + 6 * _bump(t, 0.28, 0.3)), n), SKIN)
        pt.poly(_limb_shape(hip, kn, lambda t: (_lerp(31, 17, t) + 7 * _bump(t, 0.45, 0.4), _lerp(26, 16, t) + 5 * _bump(t, 0.4, 0.4)), n), SKIN)
        pt.circle(kn, 17, SKIN)
        pt.poly([(an[0] - 16, 30), (an[0] + 16, 30), (an[0] + 20, 2), (an[0] - 20, 2)], SHOE)
        pt.line([(an[0] - 19, 4), (an[0] + 19, 4)], SOLE, 4)
        pt.end(attach=hip, r0=30, r1=44, depth=7)
    # shorts y tronco en V (camiseta)
    pt.begin()
    pt.poly([(cx - 62, 275), (cx + 62, 275), (cx + 70, 190), (cx + 8, 190), (cx, 225), (cx - 8, 190), (cx - 70, 190)], SHORTS)
    torso = [(cx - 48, 262), (cx + 48, 262), (cx + 60, 330), (cx + 84, 392), (cx + 58, 420),
             (cx - 58, 420), (cx - 84, 392), (cx - 60, 330)]
    pt.poly(torso, SHIRT)
    pt.line([(cx - 50, 268), (cx + 50, 268)], ACC, 3)
    pt.end(depth=10, dark=0.45, light=0.16, line=SHIRT_LINE, w=2.4)
    # brazos con el deltoides integrado (se funden con el hombro, sin bolas sueltas)
    for side in (-1, 1):
        shp = (cx + side * 66, 398)
        r = math.radians(arm_deg)
        v = (side * math.cos(r), math.sin(r))
        el = (shp[0] + v[0] * 100, shp[1] + v[1] * 100)
        ha = (el[0] + v[0] * 95, el[1] + v[1] * 95)
        n = (-v[1] * side, v[0] * side)
        n = n if n[1] >= 0 else (-n[0], -n[1])
        pt.begin()
        pt.poly(_limb_shape(el, ha, PROFILES["fa"], n), SKIN)
        pt.poly(_limb_shape(shp, el, PROFILES["ua"], n), SKIN)
        pt.circle(el, 13, SKIN)
        pt.circle(ha, 12.5, SKIN)
        dcol = _hl_col(muscles, "delts", pulse) or SKIN
        dc = (cx + side * 68, 400)
        pt.circle(dc, 24, dcol)
        pt.end(attach=(cx + side * 52, 404), r0=16, r1=30, depth=6.5)
        d0 = (ha[0] - v[1] * 22, ha[1] + v[0] * 22); d1 = (ha[0] + v[1] * 22, ha[1] - v[0] * 22)
        pt.begin()
        pt.line([d0, d1], (150, 158, 172), 9)
        for dd in (d0, d1):
            pt.circle(dd, 11, (150, 158, 172))
        pt.end(depth=3, dark=0.35, light=0.25, line=SHIRT_LINE, w=1.8)
    # cuello y cabeza de frente
    pt.line([(cx, 415), (cx, 445)], NECK, 30)
    face = [(cx + x, 466 + y) for x, y in [(0, 30), (20, 27), (28, 16), (29, 0), (26, -14), (18, -26), (8, -32), (0, -33),
                                             (-8, -32), (-18, -26), (-26, -14), (-29, 0), (-28, 16), (-20, 27)]]
    for side in (-1, 1):
        ear = [(cx + side * (29 + 4 * math.cos(a)), 464 + 8 * math.sin(a)) for a in [k * math.pi / 8 for k in range(16)]]
        pt.poly(ear, SKIN, SKIN_LINE, 1.6)
    pt.poly(face, SKIN)
    pt.poly([(cx + x, 466 + y) for x, y in [(-24, -10), (-12, -18), (0, -20), (12, -18), (24, -10), (18, -26), (0, -33), (-18, -26)]], STUBBLE)
    pt.shade([("poly", face)], 7, 0.4, 0.2)
    pt.outline(face, SKIN_LINE, 2)
    for side in (-1, 1):
        pt.poly([(cx + side * 6, 469), (cx + side * 11, 471), (cx + side * 16, 469), (cx + side * 11, 467)], EYE_W)
        pt.circle((cx + side * 11, 469), 2.2, IRIS)
        pt.line([(cx + side * 5, 476), (cx + side * 11, 478), (cx + side * 18, 476)], HAIR, 3)
    pt.line([(cx - 2, 458), (cx + 2, 458)], SKIN_LINE, 1.3)
    pt.line([(cx - 6, 449), (cx + 6, 449)], LIP, 1.8)
    hair = [(cx + x, 466 + y) for x, y in [(-29, 6), (-30, 22), (-22, 34), (-6, 40), (12, 44), (26, 38), (31, 24),
                                             (29, 6), (24, 16), (12, 22), (-4, 22), (-20, 18)]]
    pt.poly(hair, HAIR)
    pt.line([(cx - 18, 30 + 466), (cx + 2, 38 + 466), (cx + 22, 34 + 466)], HAIR_H, 2)
    pt.shade([("poly", hair)], 5, 0.3, 0.12)
    pt.outline(hair, (16, 10, 8), 1.6)
    # logo
    size = max(8, int(42 * s))
    lg = _logo(size)
    x, y = T((cx, 362))
    canvas.alpha_composite(lg, (int(x - lg.width / 2), int(y - lg.height / 2)))
