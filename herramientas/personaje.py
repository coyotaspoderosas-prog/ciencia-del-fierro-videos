"""Personaje de Ciencia del Fierro en estilo de ilustración vectorial semirrealista.

Se arma como un "rig" de piezas pre-dibujadas (sprites) que se animan componiéndolas:
cabeza base, ojos (abiertos/cerrados), cejas, bocas (cerrada, 3 aperturas para hablar, sorpresa),
cuerpo por pose y antebrazo con mano para el saludo.
Coordenadas de diseño (escala 1): origen = centro superior de la cabeza; x a la derecha, y hacia abajo.
"""
import math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

from ilustra import Lienzo, catmull

FD = "/usr/share/fonts/opentype/inter/"

SKIN = (212, 158, 120)
SKIN_HI = (240, 198, 162)
SKIN_SH = (172, 114, 84)
SKIN_DEEP = (126, 76, 56)
LINE = (72, 40, 28)
LIP = (164, 106, 88)
LIP_LO = (186, 124, 102)
HAIR_D = (28, 19, 15)
HAIR_M = (56, 37, 27)
HAIR_H = (118, 84, 60)
EYE_W = (246, 242, 236)
IRIS = (112, 72, 42)
IRIS_D = (58, 34, 20)
STUBBLE = (88, 66, 60)
RIM = (200, 255, 61)
SHIRT = (52, 57, 70)
SHIRT_D = (34, 37, 46)
SHIRT_HI = (82, 89, 106)
ACC = (200, 255, 61)
DARK = (13, 15, 18)

SS = 3                      # supermuestreo de las piezas
HEAD_BOX = (460, 500, 230, 70)   # w, h, ox, oy del lienzo de la cabeza


def mirror(pts):
    return [(-x, y) for (x, y) in pts]


FACE = [(0, 34), (62, 44), (102, 78), (118, 128), (121, 180), (117, 222), (111, 250), (104, 274), (92, 300),
        (72, 326), (48, 346), (22, 355), (0, 357), (-22, 355), (-48, 346), (-72, 326), (-92, 300), (-104, 274),
        (-111, 250), (-117, 222), (-121, 180), (-118, 128), (-102, 78), (-62, 44)]
EAR_L = [(-114, 166), (-132, 154), (-149, 164), (-152, 196), (-144, 228), (-128, 248), (-110, 240)]


def _head_canvas():
    w, h, ox, oy = HEAD_BOX
    return Lienzo(w, h, ox, oy, SS)


@lru_cache(maxsize=4)
def head_base():
    L = _head_canvas()
    face = L.mask(FACE)
    # orejas
    for sgn in (-1, 1):
        ear = EAR_L if sgn < 0 else mirror(EAR_L)
        em = L.mask(ear)
        L.fill(ear, SKIN)
        L.fill([(sgn * x, y) for x, y in [(118, 176), (136, 170), (142, 196), (134, 224), (120, 230)]], SKIN_SH, alpha=170, clip=em, blur=2)
        L.stroke([(sgn * x, y) for x, y in [(126, 178), (138, 186), (138, 208), (130, 226)]], SKIN_DEEP, 2.4, alpha=200)
        L.outline_of(em, LINE, 2.6)
    # rostro: base y degradado de luz (arriba más claro)
    L.fill(FACE, SKIN)
    L.gradient(face, SKIN_HI, SKIN_SH, 40, 360, alpha=110)
    # planos de sombra (luz desde arriba a la izquierda): lado derecho, borde izquierdo, base de la mandíbula
    L.fill([(96, 112), (118, 150), (120, 196), (114, 240), (100, 280), (78, 316), (44, 348), (56, 322), (84, 282),
            (98, 238), (104, 196), (102, 148)], SKIN_SH, alpha=170, clip=face, blur=4.5)
    L.fill([(-100, 108), (-120, 170), (-116, 240), (-104, 286), (-110, 246), (-112, 180)], SKIN_SH, alpha=90, clip=face, blur=3)
    L.fill([(-96, 300), (-66, 334), (-38, 352), (0, 358), (38, 352), (66, 334), (96, 300), (66, 326), (38, 344),
            (0, 350), (-38, 344), (-66, 326)], SKIN_SH, alpha=70, clip=face, blur=2)
    # hundimiento bajo el pómulo, junto al borde
    for sgn, a in ((-1, 70), (1, 130)):
        L.fill([(sgn * x, y) for x, y in [(120, 212), (104, 226), (92, 246), (100, 250), (118, 236)]], SKIN_SH, alpha=a, clip=face, blur=3)
        L.ellipse((sgn * 80, 224), 26, 10, SKIN_HI, alpha=70 if sgn < 0 else 35, clip=face, blur=6)
    # cuencas de los ojos y sienes
    for sgn in (-1, 1):
        L.ellipse((sgn * 56, 203), 38, 18, SKIN_SH, alpha=70, clip=face, blur=6)
        L.ellipse((sgn * 108, 150), 14, 30, SKIN_SH, alpha=70, clip=face, blur=6)
    # frente y entrecejo con luz suave
    L.ellipse((-16, 100), 70, 26, SKIN_HI, alpha=75, clip=face, blur=14)
    # nariz: puente largo, sombra lateral, punta pequeña
    L.fill([(5, 192), (13, 232), (22, 260), (12, 266), (5, 238)], SKIN_SH, alpha=175, clip=face, blur=1.8)
    L.stroke([(-3, 194), (-3, 228), (-2, 252)], SKIN_HI, 4.5, alpha=150)
    L.ellipse((0, 262), 15, 11, SKIN, alpha=255)
    L.ellipse((5, 265), 11, 8, SKIN_SH, alpha=110, blur=2)
    L.ellipse((-4, 258), 6, 4, SKIN_HI, alpha=200, blur=1)
    for sgn in (-1, 1):
        L.stroke([(sgn * 18, 262), (sgn * 22, 270), (sgn * 15, 277)], LINE, 1.8, alpha=150)
        L.ellipse((sgn * 10, 276), 5.5, 3.2, SKIN_DEEP, alpha=230)
        L.stroke([(sgn * 26, 278), (sgn * 35, 294), (sgn * 40, 306)], SKIN_SH, 2.0, alpha=70)    # surcos nasogenianos
    L.ellipse((0, 285), 22, 5, SKIN_SH, alpha=120, clip=face, blur=3)
    for sgn in (-1, 1):
        L.stroke([(sgn * 5, 284), (sgn * 6, 292)], SKIN_SH, 1.6, alpha=110)
    # barba incipiente: mandíbula, mentón y bigote muy tenues
    stub = L.mask([(-112, 244), (-100, 284), (-66, 334), (0, 358), (66, 334), (100, 284), (112, 244), (92, 262), (58, 300),
                   (34, 320), (0, 326), (-34, 320), (-58, 300), (-92, 262)], blur=4)
    lay = L.new(); lay.paste(STUBBLE + (78,), (0, 0, lay.width, lay.height))
    lay.putalpha(ImageChops.multiply(ImageChops.multiply(lay.getchannel("A"), stub), face))
    L.img.alpha_composite(lay)

    # mentón: luz y hoyuelo
    L.ellipse((0, 334), 24, 9, SKIN_HI, alpha=80, clip=face, blur=4)
    L.stroke([(0, 332), (1, 344)], SKIN_SH, 2.2, alpha=130)
    L.ellipse((0, 318), 22, 5, SKIN_SH, alpha=110, clip=face, blur=3)
    # luz de borde lima (marca) en el contorno derecho
    rim = L.new(); L_img = L.img; L.img = rim
    L.stroke([(119, 150), (121, 200), (116, 250), (104, 292), (84, 316)], RIM, 5, alpha=110)
    L.img = L_img
    rim = rim.filter(ImageFilter.GaussianBlur(1.5 * SS)); rim.putalpha(ImageChops.multiply(rim.getchannel("A"), face))
    L.img.alpha_composite(rim)
    L.outline_of(face, LINE, 2.8)
    # cabello: copete con volumen hacia arriba y a la derecha, mechones, laterales degradados
    HAIR = [(-124, 160), (-131, 118), (-127, 76), (-113, 44), (-88, 18), (-52, 0), (-16, -16), (18, -38), (52, -46),
            (86, -36), (112, -12), (130, 24), (138, 70), (135, 118), (127, 158), (119, 150), (116, 118), (108, 92),
            (84, 74), (48, 66), (10, 70), (-28, 76), (-66, 86), (-96, 104), (-115, 132)]
    hm = L.mask(HAIR)
    L.fill(HAIR, HAIR_D)
    locks = [
        ([(-96, 64), (-58, 26), (-8, -6), (44, -32), (92, -30), (64, -16), (14, 10), (-40, 44)], HAIR_M, 255),
        ([(-70, 82), (-26, 50), (26, 18), (84, 0), (124, 22), (88, 26), (34, 42), (-20, 70)], HAIR_M, 210),
        ([(-30, 30), (10, -14), (56, -42), (100, -26), (60, -22), (16, 4)], (74, 50, 36), 230),
    ]
    for pts, col, a in locks:
        L.fill(pts, col, alpha=a, clip=hm, blur=0.8)
    for pts, w, a in (([(-86, 56), (-40, 20), (16, -12), (72, -32), (104, -22)], 6.5, 230),
                      ([(-58, 74), (-12, 44), (44, 18), (100, 8), (126, 26)], 5, 210),
                      ([(-24, 32), (20, -6), (62, -36), (96, -34)], 4, 240),
                      ([(-104, 92), (-74, 66), (-36, 54)], 3.5, 170),
                      ([(30, 50), (80, 36), (124, 52)], 3, 150),
                      ([(-6, 58), (40, 34), (88, 22)], 2.5, 160)):
        L.stroke(pts, HAIR_H, w, alpha=a, clip=hm, taper=True)
    # laterales cortos (fade): el cuero cabelludo se transparenta hacia las orejas
    for sgn in (-1, 1):
        fade = [(sgn * x, y) for x, y in [(136, 96), (134, 160), (116, 160), (112, 110)]]
        L.fill(fade, SKIN_SH, alpha=150, clip=hm, blur=6)
        L.fill([(sgn * x, y) for x, y in [(125, 140), (121, 186), (113, 188), (114, 142)]], HAIR_M, alpha=190, blur=1)
    L.stroke([(-115, 132), (-96, 104), (-66, 86), (-28, 76), (10, 70), (48, 66), (84, 74), (108, 92), (116, 118)],
             HAIR_D, 4, alpha=110, clip=face)
    L.outline_of(hm, (16, 10, 8), 2.4)
    return L.img


@lru_cache(maxsize=8)
def eyes(state="open"):
    """state: open | closed | wink (ojo derecho de la pantalla cerrado)."""
    L = _head_canvas()
    for sgn in (-1, 1):
        closed = state == "closed" or (state == "wink" and sgn > 0)
        if closed:
            L.ellipse((sgn * 55, 206), 30, 12, SKIN, alpha=255)
            L.stroke([(sgn * 28, 206), (sgn * 54, 213), (sgn * 82, 205)], LINE, 4.2, taper=False)
            L.stroke([(sgn * 34, 196), (sgn * 58, 192), (sgn * 80, 198)], SKIN_SH, 2, alpha=170)
            continue
        alm = [(sgn * 25, 208), (sgn * 38, 197), (sgn * 57, 193), (sgn * 75, 198), (sgn * 85, 206),
               (sgn * 71, 214), (sgn * 52, 217), (sgn * 36, 214)]
        m = L.mask(alm, n=8)
        L.fill(alm, EYE_W, n=8)
        L.ellipse((sgn * 54, 206), 12.5, 12.5, IRIS, clip=m)
        L.ellipse((sgn * 54, 201), 12, 7, IRIS_D, alpha=200, clip=m, blur=1)
        L.ellipse((sgn * 54, 206), 5.6, 5.6, (18, 11, 8), clip=m)
        L.ellipse((sgn * 54 + 4, 201), 2.8, 2.8, (255, 255, 255), clip=m)
        L.fill([(sgn * 25, 208), (sgn * 38, 196), (sgn * 57, 192), (sgn * 75, 197), (sgn * 86, 206), (sgn * 70, 202), (sgn * 50, 200), (sgn * 34, 204)],
               SKIN_SH, alpha=90, clip=m, blur=1.5)        # sombra del párpado sobre el ojo
        L.stroke([(sgn * 26, 208), (sgn * 38, 196), (sgn * 57, 192), (sgn * 76, 197), (sgn * 85, 205)], LINE, 4.2, taper=True)
        L.stroke([(sgn * 40, 190), (sgn * 58, 186), (sgn * 76, 191)], SKIN_SH, 2.0, alpha=150)  # pliegue
        L.stroke([(sgn * 42, 216), (sgn * 56, 219), (sgn * 70, 215)], SKIN_SH, 1.6, alpha=140)  # párpado inferior
    return L.img


@lru_cache(maxsize=4)
def brows(lift=0):
    L = _head_canvas()
    for sgn in (-1, 1):
        dy = -lift
        b = [(sgn * 20, 184 + dy), (sgn * 38, 172 + dy), (sgn * 64, 166 + dy), (sgn * 94, 172 + dy), (sgn * 98, 179 + dy),
             (sgn * 66, 178 + dy), (sgn * 40, 186 + dy), (sgn * 24, 192 + dy)]
        L.fill(b, HAIR_D, n=8)
        bm = L.mask(b, n=8)
        for k in range(6):
            x0 = 26 + k * 12
            L.stroke([(sgn * x0, 186 + dy - k * 0.8), (sgn * (x0 + 10), 178 + dy - k * 0.6)], HAIR_M, 1.6, alpha=160, clip=bm)
    return L.img


@lru_cache(maxsize=8)
def mouth(kind="smile"):
    """kind: smile | o1 | o2 | o3 (hablar) | wow."""
    L = _head_canvas()
    up = [(-37, 297), (-17, 289), (-6, 291), (0, 289), (6, 291), (17, 289), (37, 297), (17, 299), (0, 300), (-17, 299)]
    if kind == "smile":
        L.fill(up, LIP, n=6)
        lo = [(-31, 301), (-15, 310), (0, 313), (15, 310), (31, 301), (15, 304), (0, 305), (-15, 304)]
        L.fill(lo, LIP_LO, n=6)
        L.ellipse((-2, 307), 10, 3, SKIN_HI, alpha=140, blur=1)
        L.stroke([(-36, 295), (-20, 300), (0, 301), (20, 300), (36, 295)], LINE, 2.6, alpha=230)
        return L.img
    o = {"o1": 0.35, "o2": 0.65, "o3": 1.0, "wow": 1.15}[kind]
    hgt = 24 * o
    if kind == "wow":
        inner = [(-18, 300), (0, 294), (18, 300), (20, 312), (0, 300 + hgt + 8), (-20, 312)]
    else:
        inner = [(-34, 298), (-14, 294), (0, 295), (14, 294), (34, 298), (18, 300 + hgt * 0.8), (0, 300 + hgt), (-18, 300 + hgt * 0.8)]
    im = L.mask(inner, n=6)
    L.fill(inner, (76, 22, 26), n=6)
    L.fill([(-36, 294), (36, 294), (36, 302), (-36, 302)], (246, 244, 236), smooth=False, clip=im)    # dientes
    if o > 0.6:
        L.ellipse((0, 300 + hgt), 18, 7, (168, 70, 74), clip=im)                                      # lengua
    L.fill(up if kind != "wow" else [(-22, 299), (0, 290), (22, 299), (0, 296)], LIP, n=6)
    ly = 300 + hgt
    lo = [(-28, ly - 2), (-14, ly + 7), (0, ly + 10), (14, ly + 7), (28, ly - 2), (0, ly + 2)] if kind != "wow" else \
         [(-20, ly + 2), (0, ly + 12), (20, ly + 2), (0, ly + 6)]
    L.fill(lo, LIP_LO, n=6)
    L.outline_of(im, LINE, 2.2)
    return L.img


def head(eye_state="open", mouth_kind="smile", brow_lift=0):
    img = head_base().copy()
    img.alpha_composite(eyes(eye_state))
    img.alpha_composite(brows(brow_lift))
    img.alpha_composite(mouth(mouth_kind))
    return img



# ====================================================================== cuerpo
UA, FA = 280, 250
SHX, SHY = 268, 552          # articulación de los hombros
BODY_BOX = (1400, 1920, 700, 290)   # w, h, ox, oy (diseño: x ±700, y -290..1630)
BS = 2                       # supermuestreo del cuerpo
LIGHT = (-0.6, -0.8)         # dirección hacia la luz (arriba a la izquierda)

ARM_POSES = {
    # (ángulo brazo, ángulo antebrazo, mano); grados en pantalla (y hacia abajo); "L" = izquierda de la pantalla
    "hips":    {"L": (122, 40, "fist"), "R": (58, 140, "fist")},
    "present": {"L": (116, -122, "open"), "R": (58, 140, "fist")},
    "wave":    {"L": (-140, -95, "open"), "R": (58, 140, "fist")},
    "flex":    {"L": (198, -76, "fist"), "R": (-18, -104, "fist")},
    "thumbs":  {"L": (122, 40, "fist"), "R": (45, -80, "thumb")},
}


def _dir(a):
    r = math.radians(a)
    return (math.cos(r), math.sin(r))


def _add(p, v, k=1.0):
    return (p[0] + v[0] * k, p[1] + v[1] * k)


def _xf(origin, ang, pts, sgn=1):
    """Puntos locales (x a lo largo de ang, y perpendicular) a coordenadas de diseño."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return [(origin[0] + x * ca - y * sgn * sa, origin[1] + x * sa + y * sgn * ca) for (x, y) in pts]


def _seg(p0, p1, prof):
    """Contorno de un segmento. prof = [(t, ancho lado +n, ancho lado -n)]."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    Ln = math.hypot(dx, dy) or 1
    nx, ny = -dy / Ln, dx / Ln
    a = [(p0[0] + dx * t + nx * wa, p0[1] + dy * t + ny * wa) for t, wa, wb in prof]
    b = [(p0[0] + dx * t - nx * wb, p0[1] + dy * t - ny * wb) for t, wa, wb in prof]
    return a + b[::-1], (nx, ny)


def _side_line(p0, p1, prof, side, f, t0=0.0, t1=1.0):
    """Línea paralela al eje a una fracción f del ancho, en el lado +1 (+n) o -1 (-n)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    Ln = math.hypot(dx, dy) or 1
    nx, ny = -dy / Ln, dx / Ln
    out = []
    for t, wa, wb in prof:
        if t0 <= t <= t1:
            w = (wa if side > 0 else wb) * f * side
            out.append((p0[0] + dx * t + nx * w, p0[1] + dy * t + ny * w))
    return out


def _shade_limb(L, p0, p1, prof, clip, rim_ok=True):
    pts, (nx, ny) = _seg(p0, p1, prof)
    dark = -1 if (nx * LIGHT[0] + ny * LIGHT[1]) > 0 else 1        # lado en sombra
    inner = _side_line(p0, p1, prof, dark, 0.25)
    outer = _side_line(p0, p1, prof, dark, 1.25)
    L.fill(inner + outer[::-1], SKIN_SH, alpha=200, clip=clip, blur=5)
    edge_in = _side_line(p0, p1, prof, dark, 0.75)
    L.fill(edge_in + outer[::-1], SKIN_DEEP, alpha=60, clip=clip, blur=4)
    L.stroke(_side_line(p0, p1, prof, -dark, 0.5, 0.1, 0.9), SKIN_HI, 18, alpha=80, clip=clip, taper=True, blur=6)
    if rim_ok and dark * nx > 0.25:
        L.stroke(_side_line(p0, p1, prof, dark, 0.93, 0.1, 0.95), RIM, 4.5, alpha=95, clip=clip, taper=True, blur=1)


def _hand(L, wrist, ang, kind, sgn):
    """Mano detallada. sgn=-1 para la mano izquierda de la pantalla."""
    if kind == "thumb":                       # 👍 puño de lado, dedos enrollados y pulgar grueso hacia arriba
        c = _add(wrist, _dir(ang), 50)
        X = lambda pts: [(c[0] + sgn * x, c[1] + y) for x, y in pts]       # x<0: hacia el cuerpo
        back = X([(-50, -46), (30, -50), (52, -30), (56, 20), (46, 62), (-40, 66), (-54, 20)])
        L.fill(back, SKIN, outline=LINE, width=2.6)
        bm = L.mask(back)
        L.fill(X([(-54, 10), (56, 10), (56, 70), (-54, 70)]), SKIN_SH, alpha=120, clip=bm, blur=5)
        for k in range(4):                    # cuatro dedos enrollados, con la punta asomando hacia fuera
            y0 = -40 + k * 26
            roll = X([(-46, y0), (40, y0 - 1), (60, y0 + 4), (66, y0 + 13), (60, y0 + 22), (40, y0 + 26), (-46, y0 + 26)])
            L.fill(roll, SKIN, outline=LINE, width=2.2)
            rm = L.mask(roll)
            L.fill(X([(-46, y0 + 15), (66, y0 + 15), (66, y0 + 28), (-46, y0 + 28)]), SKIN_SH, alpha=110, clip=rm, blur=2.5)
            L.ellipse(X([(48, y0 + 9)])[0], 9, 5, SKIN_HI, alpha=110, clip=rm, blur=2)
        th = X([(-50, -28), (-54, -76), (-48, -116), (-32, -134), (-12, -128), (-4, -96), (-6, -52), (-14, -34)])
        L.fill(th, SKIN, outline=LINE, width=2.8)
        tm = L.mask(th)
        L.fill(X([(-14, -130), (-2, -96), (-6, -40), (-20, -40), (-18, -96)]), SKIN_SH, alpha=150, clip=tm, blur=3)
        L.fill(X([(-40, -112), (-30, -126), (-16, -122), (-14, -104), (-30, -100)]), (236, 204, 186), outline=SKIN_DEEP, width=1.4)
        L.stroke(X([(-48, -60), (-30, -56), (-12, -60)]), SKIN_DEEP, 2.2, alpha=170)
        return
    if kind == "fist":
        loc = [(-6, -44), (50, -50), (90, -42), (104, -2), (92, 40), (50, 48), (-6, 42)]
        P = _xf(wrist, ang, loc, sgn)
        L.fill(P, SKIN, outline=LINE, width=2.6)
        m = L.mask(P)
        L.fill(_xf(wrist, ang, [(6, 8), (100, 4), (100, 48), (6, 48)], sgn), SKIN_SH, alpha=150, clip=m, blur=5)
        L.ellipse(_xf(wrist, ang, [(46, -22)], sgn)[0], 26, 14, SKIN_HI, alpha=90, clip=m, blur=5)
        for y in (-28, -8, 12, 32):
            L.stroke(_xf(wrist, ang, [(78, y), (98, y + 2)], sgn), SKIN_DEEP, 2.2, alpha=170)
        L.fill(_xf(wrist, ang, [(18, -46), (62, -58), (82, -46), (70, -30), (28, -30)], sgn), SKIN, outline=LINE, width=2.4)
        return
    # mano abierta: palma al frente, cuatro dedos y pulgar
    for off, ln, spread in ((-33, 62, -9), (-11, 76, -3), (11, 72, 3), (32, 58, 9)):
        base = _xf(wrist, ang, [(86, off)], sgn)[0]
        a = ang + spread * sgn
        tip = _add(base, _dir(a), ln)
        L.stroke([base, tip], LINE, 27)
        L.stroke([base, tip], SKIN, 21.5)
        mid = _add(base, _dir(a), ln * 0.55)
        L.stroke([_add(mid, _dir(a + 90), 6), _add(mid, _dir(a + 90), -6)], SKIN_SH, 1.8, alpha=150)
    tb = _xf(wrist, ang, [(28, -44)], sgn)[0]
    ta = ang - 58 * sgn
    L.stroke([tb, _add(tb, _dir(ta), 58)], LINE, 31)
    L.stroke([tb, _add(tb, _dir(ta), 58)], SKIN, 25.5)
    palm = _xf(wrist, ang, [(-6, -42), (60, -48), (94, -38), (98, 0), (94, 40), (60, 46), (-6, 40)], sgn)
    L.fill(palm, SKIN, outline=LINE, width=2.6)
    pm = L.mask(palm)
    L.fill(_xf(wrist, ang, [(10, 10), (96, 6), (96, 46), (10, 46)], sgn), SKIN_SH, alpha=110, clip=pm, blur=5)
    L.stroke(_xf(wrist, ang, [(36, -24), (58, -2), (64, 24)], sgn), SKIN_SH, 2.4, alpha=160)


UA_PROF = [(0, 0, 0), (0.2, 0, 0), (0.45, 0, 0), (0.7, 0, 0), (0.88, 0, 0), (1, 0, 0)]
BIC = [64, 70, 80, 66, 50, 46]          # lado del bíceps (cóncavo)
TRI = [72, 82, 76, 62, 52, 48]          # lado del tríceps
FA_T = [0, 0.18, 0.42, 0.72, 1]
FLX = [46, 56, 50, 40, 32]
EXT = [52, 63, 54, 41, 33]


def _arm(L, side, pose, wave_off=0.0):
    a1, a2, hand = ARM_POSES[pose][side]
    if pose == "wave" and side == "L":
        a2 += wave_off
    sgn = -1 if side == "L" else 1
    u1, u2 = _dir(a1), _dir(a2)
    sh = (sgn * SHX, SHY)
    el = _add(sh, u1, UA)
    wr = _add(el, u2, FA)
    bend = 1 if (u1[0] * u2[1] - u1[1] * u2[0]) > 0 else -1          # lado hacia el que flexiona el codo
    bic = [b * (1.16 if pose == "flex" and 0.3 < t < 0.8 else 1.0) for (t, _, _), b in zip(UA_PROF, BIC)]
    ua = [(t, b, c) if bend > 0 else (t, c, b) for (t, _, _), b, c in zip(UA_PROF, bic, TRI)]
    fa = [(t, f, e) if bend > 0 else (t, e, f) for t, f, e in zip(FA_T, FLX, EXT)]
    ua_pts, _ = _seg(sh, el, ua)
    fa_pts, _ = _seg(el, wr, fa)
    # deltoides: casquete orientado con el brazo, un poco hacia fuera
    out = (sgn * 1.0, -0.25)
    dc = _add(_add(sh, u1, 30), out, 10)
    ang = math.degrees(math.atan2(u1[1], u1[0]))
    delt = _xf(dc, ang, [(-72, 0), (-60, 50), (-18, 80), (40, 74), (94, 36), (114, 0), (94, -36), (40, -74), (-18, -80), (-60, -50)])
    m_ua, m_fa, m_d = L.mask(ua_pts), L.mask(fa_pts), L.mask(delt)
    m_el = L.mask(_xf(el, ang, [(-30, 50), (30, 48), (40, 0), (30, -50), (-30, -52), (-40, 0)]))
    upper = ImageChops.lighter(m_ua, m_el)
    arm = ImageChops.lighter(ImageChops.lighter(upper, m_fa), m_d)
    lay = L.new(); lay.paste(SKIN + (255,), (0, 0, lay.width, lay.height), arm)
    L.img.alpha_composite(lay)
    # oclusión: el deltoides va delante del brazo; el antebrazo detrás (o delante en el 👍)
    fa_front = False
    vis_ua = ImageChops.subtract(upper, m_d)
    if fa_front:
        vis_fa = ImageChops.subtract(m_fa, m_d)
        vis_ua = ImageChops.subtract(vis_ua, m_fa)
    else:
        vis_fa = ImageChops.subtract(m_fa, ImageChops.lighter(upper, m_d))
    _shade_limb(L, el, wr, fa, vis_fa)
    _shade_limb(L, sh, el, ua, vis_ua)
    # bíceps: brillo en el vientre del músculo y pliegue del codo
    bel = _side_line(sh, el, ua, bend, 0.4, 0.3, 0.75)
    if len(bel) > 1:
        L.stroke(bel, SKIN_HI, 24, alpha=70, clip=vis_ua, taper=True, blur=8)
    # antebrazo: línea del braquiorradial
    br = _side_line(el, wr, fa, -bend, 0.5, 0.08, 0.6)
    if len(br) > 1:
        L.stroke(br, SKIN_SH, 4, alpha=100, clip=vis_fa, taper=True, blur=2)
    # deltoides: casquete con luz arriba y sombra abajo
    L.fill(_xf(dc, ang, [(10, -84), (74, -62), (116, 0), (84, 54), (30, 36), (40, -36)]) if sgn > 0 else
           _xf(dc, ang, [(10, 84), (74, 62), (116, 0), (84, -54), (30, -36), (40, 36)]), SKIN_SH,
           alpha=170 if sgn > 0 else 110, clip=m_d, blur=8)
    L.ellipse(_add(dc, u1, -14), 40, 26, SKIN_HI, alpha=85, clip=m_d, blur=10)
    # líneas internas: deltoides sobre el brazo, brazo/antebrazo en el codo
    L.edge_over(m_d, ImageChops.lighter(vis_ua, vis_fa), SKIN_DEEP, 3.4, alpha=190, blur=0.8)
    if fa_front:
        L.edge_over(m_fa, vis_ua, LINE, 2.6, alpha=220)
    else:
        L.edge_over(upper, vis_fa, LINE, 2.6, alpha=220)
    L.outline_of(arm, LINE, 3)
    _hand(L, wr, a2, hand, sgn)


@lru_cache(maxsize=32)
def body(pose="hips", wave_off=0.0):
    w, h, ox, oy = BODY_BOX
    L = Lienzo(w, h, ox, oy, BS)
    # piel del torso (hombros, costados) y trapecios
    torso = [(-300, 470), (300, 470), (330, 560), (316, 630), (286, 700), (262, 770), (250, 900), (-250, 900),
             (-262, 770), (-286, 700), (-316, 630), (-330, 560)]
    traps = [(-84, 322), (84, 322), (168, 414), (268, 456), (322, 498), (330, 560), (-330, 560), (-322, 498),
             (-268, 456), (-168, 414)]
    skin = ImageChops.lighter(L.mask(torso), L.mask(traps))
    lay = L.new(); lay.paste(SKIN + (255,), (0, 0, lay.width, lay.height), skin)
    L.img.alpha_composite(lay)
    L.fill([(70, 330), (168, 414), (268, 456), (330, 520), (300, 760), (200, 760), (240, 560), (150, 470), (60, 400)],
           SKIN_SH, alpha=170, clip=skin, blur=10)
    L.fill([(-180, 416), (-90, 372), (-60, 396), (-170, 446)], SKIN_HI, alpha=100, clip=skin, blur=8)
    L.stroke([(318, 520), (310, 600), (290, 680)], RIM, 4.5, alpha=90, clip=skin, taper=True, blur=1)
    L.outline_of(skin, LINE, 3)
    # cuello con sombra bajo la mandíbula y esternocleidomastoideos
    neck = [(-78, 262), (78, 262), (90, 340), (104, 430), (120, 470), (-120, 470), (-104, 430), (-90, 340)]
    nm = L.mask(neck)
    L.fill(neck, SKIN)
    L.ellipse((0, 356), 110, 42, SKIN_SH, alpha=235, clip=nm, blur=9)
    L.fill([(38, 262), (90, 340), (110, 470), (62, 470), (52, 360)], SKIN_SH, alpha=150, clip=nm, blur=7)
    for sgn in (-1, 1):
        L.stroke([(sgn * 80, 330), (sgn * 54, 392), (sgn * 22, 456)], SKIN_SH, 7, alpha=120, clip=nm, blur=2)
    L.ellipse((0, 410), 14, 18, SKIN_HI, alpha=90, clip=nm, blur=4)
    L.ellipse((0, 462), 22, 10, SKIN_SH, alpha=140, blur=3)                # escotadura del esternón
    L.outline_of(nm, LINE, 2.6)
    # clavículas y parte alta del pecho
    for sgn in (-1, 1):
        L.stroke([(sgn * 28, 462), (sgn * 110, 452), (sgn * 214, 468)], SKIN_SH, 6, alpha=150, blur=2)
        L.stroke([(sgn * 30, 452), (sgn * 110, 442), (sgn * 204, 456)], SKIN_HI, 4, alpha=110, blur=1)
    L.stroke([(0, 476), (0, 560)], SKIN_SH, 6, alpha=110, blur=3)
    # camiseta sin mangas (tank top)
    shirt = [(0, 564), (58, 540), (94, 494), (110, 440), (184, 448), (196, 520), (214, 600), (238, 660), (258, 704),
             (268, 790), (260, 900), (242, 1040), (228, 1200), (222, 1640), (-222, 1640), (-228, 1200), (-242, 1040),
             (-260, 900), (-268, 790), (-258, 704), (-238, 660), (-214, 600), (-196, 520), (-184, 448), (-110, 440),
             (-94, 494), (-58, 540)]
    sm = L.mask(shirt)
    L.fill(shirt, SHIRT)
    L.gradient(sm, SHIRT_HI, SHIRT_D, 440, 1400, alpha=140)
    L.fill([(110, 520), (200, 520), (268, 790), (242, 1040), (228, 1640), (130, 1640), (150, 1000), (170, 760)],
           SHIRT_D, alpha=170, clip=sm, blur=22)
    for sgn in (-1, 1):                                                   # pectorales bajo la tela
        L.ellipse((sgn * 118, 630), 104, 56, SHIRT_HI, alpha=95 if sgn < 0 else 40, clip=sm, blur=22)
        L.stroke([(sgn * 18, 694), (sgn * 120, 724), (sgn * 230, 684)], SHIRT_D, 12, alpha=190, clip=sm, taper=True, blur=4)
        L.stroke([(sgn * 30, 736), (sgn * 120, 750), (sgn * 210, 730)], SHIRT_HI, 6, alpha=60, clip=sm, taper=True, blur=4)
    L.stroke([(0, 574), (0, 700)], SHIRT_D, 6, alpha=110, clip=sm, blur=3)
    for pts, a in (([(-196, 1060), (-150, 1130), (-170, 1220)], 140), ([(178, 1080), (140, 1160)], 120),
                   ([(-90, 1240), (-40, 1300), (10, 1290)], 100), ([(60, 1320), (120, 1360)], 90)):
        L.stroke(pts, SHIRT_D, 9, alpha=a, clip=sm, taper=True, blur=2)            # pliegues
        L.stroke([(x - 6, y - 6) for x, y in pts], SHIRT_HI, 4, alpha=a // 2, clip=sm, taper=True, blur=2)
    # logo Fe en el pecho, integrado con la sombra de la tela
    from avatar import _logo
    lg = _logo(int(196 * BS))
    cx, cy = L.T((0, 836))
    L.img.alpha_composite(lg, (int(cx - lg.width / 2), int(cy - lg.height / 2)))
    L.fill([(30, 700), (140, 700), (140, 980), (30, 980)], SHIRT_D, alpha=70, clip=sm, blur=26)
    # ribetes lima
    L.stroke([(-110, 442), (-94, 494), (-58, 540), (0, 564), (58, 540), (94, 494), (110, 442)], ACC, 9)
    for sgn in (-1, 1):
        L.stroke([(sgn * 184, 450), (sgn * 196, 520), (sgn * 214, 600), (sgn * 238, 660), (sgn * 258, 704)], ACC, 8)
    L.outline_of(sm, LINE, 3)
    # brazos (encima del torso)
    for side in ("L", "R"):
        _arm(L, side, pose, wave_off)
    return L.img


@lru_cache(maxsize=1)
def backdrop(w=1080, h=1920):
    """Fondo de estudio-gimnasio desenfocado en colores de marca; arriba queda oscuro para el texto."""
    bg = Image.new("RGB", (w, h), (13, 15, 18))
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x0, x1 in ((40, 230), (850, 1040)):                                 # ventanales al fondo
        d.rounded_rectangle([x0, 820, x1, 1560], radius=24, fill=(64, 82, 92, 95))
    for (x, y, r, c) in ((150, 1300, 46, (200, 255, 61, 40)), (930, 1180, 34, (200, 255, 61, 34)),
                         (90, 1010, 26, (140, 190, 200, 40)), (1000, 1420, 52, (140, 190, 200, 34)),
                         (240, 1640, 40, (200, 255, 61, 28)), (880, 1700, 30, (140, 190, 200, 30))):
        d.ellipse([x - r, y - r, x + r, y + r], fill=c)                    # bokeh
    d.rectangle([0, 1600, w, h], fill=(24, 27, 33, 255))                    # piso
    lay = lay.filter(ImageFilter.GaussianBlur(18))
    bg.paste(lay, (0, 0), lay)
    glow = Image.new("L", (w, h), 0); ImageDraw.Draw(glow).ellipse([90, 760, 990, 1900], fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(170))
    bg = Image.composite(Image.new("RGB", (w, h), (46, 62, 26)), bg, glow.point(lambda v: int(v * 0.5)))
    top = Image.new("L", (w, h), 0); ImageDraw.Draw(top).rectangle([0, 0, w, 720], fill=255)
    top = top.filter(ImageFilter.GaussianBlur(140))
    return Image.composite(Image.new("RGB", (w, h), (13, 15, 18)), bg, top)


@lru_cache(maxsize=1)
def backdrop_layer(w=1080, h=1920, y0=560, y1=900):
    """El fondo como capa RGBA: transparente arriba (deja ver la marca y el globo) y opaco desde y1."""
    bg = backdrop(w, h).convert("RGBA")
    a = Image.new("L", (1, h))
    for yy in range(h):
        a.putpixel((0, yy), int(255 * min(max((yy - y0) / (y1 - y0), 0), 1)))
    bg.putalpha(a.resize((w, h)))
    return bg


# ====================================================================== composición animada
WAVE_STEPS = 6


_CACHE = {}


def _scale(img, k, key):
    ck = (key, k)
    if ck not in _CACHE:
        _CACHE[ck] = img.resize((max(1, int(img.width * k)), max(1, int(img.height * k))), Image.LANCZOS)
    return _CACHE[ck]


def paste_host(im, t, origin, k=0.8, pose="hips", expr="smile", talk_until=0.0):
    """Pega el personaje en `im` (RGB o RGBA) con el centro superior de la cabeza en `origin` (píxeles)."""
    if pose == "point":
        pose = "present"
    breath = math.sin(2 * math.pi * t / 3.2)
    wave_off = 0.0
    if pose == "wave":
        ph = (math.sin(t * 9) + 1) / 2
        wave_off = round(ph * (WAVE_STEPS - 1)) / (WAVE_STEPS - 1) * 36 - 18
    b = _scale(body(pose, wave_off), k / BS, ("body", pose, wave_off))
    w, h, ox, oy = BODY_BOX
    bx = int(origin[0] - ox * k); by = int(origin[1] - oy * k + 4 * breath * k)
    if im.mode == "RGBA":
        im.alpha_composite(b, (bx, by)) if bx >= 0 and by >= 0 else im.paste(b, (bx, by), b)
    else:
        im.paste(b, (bx, by), b)
    blink = (t % 3.3) < 0.13
    eye = "closed" if blink else ("wink" if expr == "wink" else "open")
    if t < talk_until:
        lvl = abs(math.sin(t * 11.0) * math.sin(t * 4.3 + 0.7))
        mk = "o1" if lvl < 0.33 else ("o2" if lvl < 0.66 else "o3")
    else:
        mk = "wow" if expr == "wow" else "smile"
    lift = 9 if expr == "wow" else 0
    hd = _scale(head(eye, mk, lift), k / SS, ("head", eye, mk, lift))
    tilt = 1.4 * math.sin(t * 1.3)
    hd = hd.rotate(tilt, resample=Image.BICUBIC, center=(HEAD_BOX[2] * k, 330 * k + HEAD_BOX[3] * k))
    hw, hh, hox, hoy = HEAD_BOX
    hx = int(origin[0] - hox * k); hy = int(origin[1] - hoy * k + 3 * breath * k)
    im.paste(hd, (hx, hy), hd)


if __name__ == "__main__":
    import sys
    out = Image.new("RGB", (1080 * 5, 1920), (13, 15, 18))
    for i, (pose, expr, t, tk) in enumerate([("hips", "smile", 0.5, 0), ("present", "smile", 0.5, 9), ("wave", "smile", 0.4, 9),
                                             ("thumbs", "wink", 0.5, 0), ("flex", "wow", 0.5, 0)]):
        fr = backdrop().copy()
        paste_host(fr, t, (540, 820), 0.8, pose, expr, tk)
        out.paste(fr, (i * 1080, 0))
    out.resize((out.width // 4, out.height // 4), Image.LANCZOS).save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/bodies.png")
