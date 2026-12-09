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
    # piel del rostro y orejas con la misma luz por normales que el cuerpo (cara.py)
    from cara import face_skin
    w, h, ox, oy = HEAD_BOX
    L.img.alpha_composite(face_skin(w, h, ox, oy, SS, FACE, EAR_L))
    # fosas nasales y pliegues finos
    for sgn in (-1, 1):
        L.ellipse((sgn * 10, 276), 5.5, 3.0, (92, 50, 40), alpha=220, blur=0.6)
        L.stroke([(sgn * 19, 263), (sgn * 23, 271), (sgn * 16, 278)], (120, 70, 54), 1.6, alpha=120)
        L.stroke([(sgn * 27, 280), (sgn * 35, 295), (sgn * 39, 306)], (150, 96, 72), 2.0, alpha=60, blur=1)
    # cabello: copete con volumen hacia arriba y a la derecha, mechones, laterales degradados
    HAIR = [(-124, 160), (-131, 118), (-127, 76), (-113, 44), (-88, 18), (-52, 0), (-16, -16), (18, -38), (52, -46),
            (86, -36), (112, -12), (130, 24), (138, 70), (135, 118), (127, 158), (119, 150), (116, 118), (108, 92),
            (84, 74), (48, 66), (10, 70), (-28, 76), (-66, 86), (-96, 104), (-115, 132)]
    hm = L.mask(HAIR)
    from cara import lit_shape, HAIR_STOPS
    L.img.alpha_composite(lit_shape(w, h, ox, oy, SS, HAIR, HAIR_STOPS, 46, bumps=(
        ((20, 6), -28, 110, 38, 14), ((-40, 40), -20, 80, 30, 8), ((70, 30), -10, 60, 26, 6)), spec=0.22, power=26))
    locks = [
        ([(-96, 64), (-58, 26), (-8, -6), (44, -32), (92, -30), (64, -16), (14, 10), (-40, 44)], HAIR_M, 255),
        ([(-70, 82), (-26, 50), (26, 18), (84, 0), (124, 22), (88, 26), (34, 42), (-20, 70)], HAIR_M, 210),
        ([(-30, 30), (10, -14), (56, -42), (100, -26), (60, -22), (16, 4)], (74, 50, 36), 230),
    ]
    for pts, col, a in locks:
        L.fill(pts, col, alpha=a // 3, clip=hm, blur=2)
    for pts, w, a in (([(-86, 56), (-40, 20), (16, -12), (72, -32), (104, -22)], 6.5, 230),
                      ([(-58, 74), (-12, 44), (44, 18), (100, 8), (126, 26)], 5, 210),
                      ([(-24, 32), (20, -6), (62, -36), (96, -34)], 4, 240),
                      ([(-104, 92), (-74, 66), (-36, 54)], 3.5, 170),
                      ([(30, 50), (80, 36), (124, 52)], 3, 150),
                      ([(-6, 58), (40, 34), (88, 22)], 2.5, 160)):
        L.stroke(pts, HAIR_H, w, alpha=int(a * 0.6), clip=hm, taper=True)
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
            L.ellipse((sgn * 55, 206), 30, 12, (186, 128, 96), alpha=255, blur=0.6)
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
        L.fill(up, LIP, n=6, alpha=200)
        lo = [(-31, 301), (-15, 310), (0, 313), (15, 310), (31, 301), (15, 304), (0, 305), (-15, 304)]
        L.fill(lo, LIP_LO, n=6, alpha=170)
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
# El cuerpo es una sola pieza modelada con campos de distancia y luz por normales (cuerpo.py).
from cuerpo import ARM_POSES, W as _BW, H as _BH, OX as _BOX, OY as _BOY, SC as _BSC, render_body

BODY_BOX = (_BW, _BH, _BOX, _BOY)     # ancho y alto en píxeles; origen en unidades de diseño
BS = _BSC                             # píxeles por unidad de diseño del sprite del cuerpo
FEET_Y = 2922                         # suela de los tenis (unidades de diseño)


@lru_cache(maxsize=32)
def body(pose="hips", wave_off=0.0):
    return render_body(pose, wave_off)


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


@lru_cache(maxsize=8)
def _floor_shadow(k):
    w, h = int(760 * k), int(90 * k)
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).ellipse([w * 0.08, h * 0.2, w * 0.92, h * 0.8], fill=150)
    return m.filter(ImageFilter.GaussianBlur(14 * k))


def paste_host(im, t, origin, k=0.8, pose="hips", expr="smile", talk_until=0.0, level=None):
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
    bx = int(origin[0] - ox * k); by = int(origin[1] - oy * k)      # los pies quedan fijos en el piso
    fy = origin[1] + FEET_Y * k
    if fy < im.height + 40:                                          # sombra de contacto bajo los tenis
        shd = _floor_shadow(k)
        im.paste((0, 0, 0), (int(origin[0] - shd.width / 2), int(fy - shd.height / 2)), shd)
    if im.mode == "RGBA":
        im.alpha_composite(b, (bx, by)) if bx >= 0 and by >= 0 else im.paste(b, (bx, by), b)
    else:
        im.paste(b, (bx, by), b)
    blink = (t % 3.3) < 0.13
    eye = "closed" if blink else ("wink" if expr == "wink" else "open")
    if level is not None:                       # boca sincronizada con la voz
        mk = "smile" if level < 0.12 else ("o1" if level < 0.4 else ("o2" if level < 0.72 else "o3"))
    elif t < talk_until:
        lvl = abs(math.sin(t * 11.0) * math.sin(t * 4.3 + 0.7))
        mk = "o1" if lvl < 0.33 else ("o2" if lvl < 0.66 else "o3")
    else:
        mk = "wow" if expr == "wow" else "smile"
    lift = 9 if expr == "wow" else 0
    hd = _scale(head(eye, mk, lift), k / SS, ("head", eye, mk, lift))
    tilt = 1.4 * math.sin(t * 1.3)
    hd = hd.rotate(tilt, resample=Image.BICUBIC, center=(HEAD_BOX[2] * k, 330 * k + HEAD_BOX[3] * k))
    hw, hh, hox, hoy = HEAD_BOX
    hx = int(origin[0] - hox * k); hy = int(origin[1] - hoy * k + 2 * breath * k)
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
