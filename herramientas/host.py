"""Personaje narrador de Ciencia del Fierro: medio cuerpo, de frente.

Misma piel, cabello, camiseta (con el logo Fe grande) y tenis que el avatar lateral de las demostraciones.
draw_host(canvas, t, origin, k, pose, expr, talk_until) dibuja en una imagen RGBA.
  origin: (x, y) en píxeles del centro de la parte superior de la cabeza; k: escala (1 = cabeza de ~270 px).
  pose: "hips" (manos en la cintura), "present" (palma abierta hacia el texto), "wave" (saluda),
        "flex" (doble bíceps), "thumbs" (pulgar arriba).
  expr: "smile", "wow" (cejas arriba, boca abierta), "wink".
  talk_until: segundos durante los que mueve la boca como si hablara.
"""
import math
from PIL import Image, ImageDraw

from avatar import SKIN, SKIN_LINE, SHIRT, SHIRT_LINE, HAIR, ACC, _logo

SKIN_SH = (178, 124, 90)       # sombra de piel
MOUTH = (82, 26, 30)
TEETH = (245, 245, 240)
EYE_W = (250, 250, 248)
IRIS = (70, 46, 32)

UA_L, FA_L = 250, 225          # largo de brazo y antebrazo (escala 1)
SH_X, SH_Y = 262, 440          # articulación del hombro respecto al centro superior de la cabeza


def _d(a):
    r = math.radians(a)
    return (math.cos(r), math.sin(r))


def _limb(p0, p1, w0, w1, bulge=0.0, bpos=0.42, n=14):
    """Polígono de un segmento con ensanchamiento muscular simétrico (coordenadas de pantalla)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    a, b = [], []
    for i in range(n + 1):
        t = i / n
        w = w0 + (w1 - w0) * t
        if bulge:
            w += bulge * max(0.0, math.cos(math.pi / 2 * (t - bpos) / 0.45)) ** 2 if abs(t - bpos) < 0.45 else 0
        px, py = p0[0] + dx * t, p0[1] + dy * t
        a.append((px + nx * w / 2, py + ny * w / 2))
        b.append((px - nx * w / 2, py - ny * w / 2))
    return a + b[::-1]


ARM_POSES = {
    # (ángulo brazo, ángulo antebrazo) en grados, pantalla con y hacia abajo; lado "L" = izquierda de la pantalla
    # mano: "fist" (puño), "open" (palma abierta), "thumb" (pulgar arriba)
    "hips":    {"L": (125, 40, "fist"), "R": (55, 140, "fist")},
    "present": {"L": (-140, -72, "open"), "R": (55, 140, "fist")},
    "wave":    {"L": (-125, -80, "open"), "R": (55, 140, "fist")},
    "flex":    {"L": (192, -78, "fist"), "R": (-12, -102, "fist")},
    "thumbs":  {"L": (125, 40, "fist"), "R": (80, -130, "thumb")},
}
ARM_POSES["point"] = ARM_POSES["present"]   # compatibilidad: "point" = presentar con la palma abierta


def _rrect(c, w, h, ang, r, n=6):
    """Puntos de un rectángulo redondeado rotado (w a lo largo de ang)."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    pts = []
    for (cx, cy, a0) in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            pts.append((c[0] + x * ca - y * sa, c[1] + x * sa + y * ca))
    return pts


def draw_host(canvas, t, origin=(540, 830), k=1.0, pose="hips", expr="smile", talk_until=0.0, ss=1):
    k = k * ss
    ox, oy = origin[0] * ss, origin[1] * ss
    breath = math.sin(2 * math.pi * t / 3.2)
    by = 5 * breath                                   # el cuerpo respira
    P = lambda x, y, body=True: (ox + x * k, oy + (y + (by if body else by * 0.6)) * k)
    d = ImageDraw.Draw(canvas)
    lw = max(1, int(4 * k))

    def poly(pts, fill, outline=SKIN_LINE, w=None):
        d.polygon(pts, fill=fill, outline=outline, width=w or lw)

    def circ(c, r, fill, outline=SKIN_LINE, w=None):
        d.ellipse([c[0] - r * k, c[1] - r * k, c[0] + r * k, c[1] + r * k], fill=fill, outline=outline, width=w or lw)

    # ---- brazos (detrás del torso cuando bajan a la cintura)
    arms = ARM_POSES[pose]
    def arm_pts(side):
        a1, a2, hand = arms[side]
        if pose == "wave" and side == "L":
            a2 += 18 * math.sin(t * 9)
        if pose in ("present", "point") and side == "L":
            a1 += 3 * math.sin(t * 2.2)
        sx = -SH_X if side == "L" else SH_X
        sh = P(sx, SH_Y)
        el = (sh[0] + _d(a1)[0] * UA_L * k, sh[1] + _d(a1)[1] * UA_L * k)
        ha = (el[0] + _d(a2)[0] * FA_L * k, el[1] + _d(a2)[1] * FA_L * k)
        return sh, el, ha, a2, hand

    def capsule(p0, p1, w):
        d.line([p0, p1], fill=SKIN_LINE, width=int((w + 7) * k))
        for q in (p0, p1):
            circ(q, (w + 7) / 2, SKIN_LINE, outline=None)
        d.line([p0, p1], fill=SKIN, width=int(w * k))
        for q in (p0, p1):
            circ(q, w / 2, SKIN, outline=None)

    def draw_hand(ha, a2, hand, side):
        sgn = -1 if side == "L" else 1
        if hand == "fist":
            c = (ha[0] + _d(a2)[0] * 18 * k, ha[1] + _d(a2)[1] * 18 * k)
            poly(_rrect(c, 86 * k, 76 * k, a2, 26 * k), SKIN)
            for f in (-1, 0, 1):                     # nudillos
                q = (c[0] + _d(a2)[0] * 26 * k + _d(a2 + 90)[0] * f * 20 * k, c[1] + _d(a2)[1] * 26 * k + _d(a2 + 90)[1] * f * 20 * k)
                q2 = (q[0] - _d(a2)[0] * 20 * k, q[1] - _d(a2)[1] * 20 * k)
                d.line([q, q2], fill=SKIN_SH, width=int(4 * k))
        elif hand == "open":
            palm = (ha[0] + _d(a2)[0] * 26 * k, ha[1] + _d(a2)[1] * 26 * k)
            for f, off in enumerate((-27, -9, 9, 27)):
                base = (palm[0] + _d(a2)[0] * 30 * k + _d(a2 + 90)[0] * off * k, palm[1] + _d(a2)[1] * 30 * k + _d(a2 + 90)[1] * off * k)
                ln = (52, 62, 60, 48)[f]
                fan = a2 + off * 0.35
                capsule(base, (base[0] + _d(fan)[0] * ln * k, base[1] + _d(fan)[1] * ln * k), 18)
            th_a = a2 + 75 * (1 if side == "L" else -1)
            tb = (palm[0] + _d(a2 + 90 * (1 if side == "L" else -1))[0] * 30 * k, palm[1] + _d(a2 + 90 * (1 if side == "L" else -1))[1] * 30 * k)
            capsule(tb, (tb[0] + _d(th_a)[0] * 44 * k, tb[1] + _d(th_a)[1] * 44 * k), 22)
            poly(_rrect(palm, 80 * k, 84 * k, a2, 30 * k), SKIN)
        else:  # pulgar arriba (estilo 👍): puño vertical con dedos horizontales y pulgar ancho arriba
            c = (ha[0] - sgn * 6 * k, ha[1] - 6 * k)
            th0 = (c[0] - sgn * 14 * k, c[1] - 40 * k)
            capsule(th0, (th0[0] - sgn * 6 * k, th0[1] - 52 * k), 32)
            poly(_rrect(c, 84 * k, 100 * k, 0, 28 * k), SKIN)
            for f in (-1, 0, 1, 2):
                y = c[1] + (f * 20 - 4) * k
                d.line([(c[0] - 32 * k, y), (c[0] + 34 * k, y)], fill=SKIN_SH, width=int(4 * k))

    def draw_arm(side):
        sh, el, ha, a2, hand = arm_pts(side)
        poly(_limb(sh, el, 126 * k, 86 * k, 36 * k, 0.45), SKIN)
        circ(sh, 70, SKIN, outline=None)          # costura del hombro oculta por el deltoides
        poly(_limb(el, ha, 96 * k, 64 * k, 14 * k, 0.25), SKIN)
        circ(el, 42, SKIN, outline=None)
        draw_hand(ha, a2, hand, side)


    # ---- torso
    poly([P(-250, 372), P(250, 372), P(268, 1150), P(-268, 1150)], SKIN)                    # pecho/espalda
    poly([P(-78, 300), P(78, 300), P(258, 380), P(-258, 380)], SKIN)                        # trapecios
    shirt = [P(-150, 352), P(-96, 346), P(-70, 405), P(0, 440), P(70, 405), P(96, 346), P(150, 352),
             P(178, 430), P(208, 525), P(236, 575), P(252, 1150), P(-252, 1150), P(-236, 575), P(-208, 525),
             P(-178, 430)]
    poly(shirt, SHIRT, SHIRT_LINE, int(5 * k))
    d.line([P(-96, 348), P(-70, 405), P(0, 440), P(70, 405), P(96, 348)], fill=ACC, width=int(7 * k))     # cuello lima
    for sgn in (-1, 1):                                                                      # sisas lima
        d.line([P(sgn * 150, 354), P(sgn * 178, 432), P(sgn * 208, 527), P(sgn * 236, 577)], fill=ACC, width=int(6 * k))
        # pectorales marcados en la camiseta
        xa, xb = (15, 205) if sgn > 0 else (-205, -15)
        a0, a1 = P(xa, 455), P(xb, 600)
        d.arc([a0[0], a0[1], a1[0], a1[1]], 15, 165, fill=SHIRT_LINE, width=int(6 * k))
    # logo Fe grande
    lg = _logo(int(180 * k))
    c = P(0, 720)
    canvas.alpha_composite(lg, (int(c[0] - lg.width / 2), int(c[1] - lg.height / 2)))
    # deltoides
    for sgn in (-1, 1):
        circ(P(sgn * 258, 432), 80, SKIN)
        a0, a1 = P(sgn * 258 - 60, 395), P(sgn * 258 + 60, 475)
        d.arc([a0[0], a0[1], a1[0], a1[1]], 200, 340, fill=SKIN_SH, width=int(5 * k))

    for side in ("L", "R"):
        draw_arm(side)

    # ---- cuello y cabeza (se mueven un poco menos que el cuerpo)
    tilt = 2.0 * math.sin(t * 1.3)
    H = lambda x, y: P(x + tilt, y, body=False)
    poly([H(-64, 240), H(64, 240), H(84, 340), H(-84, 340)], SKIN)
    d.line([H(-30, 300), H(-20, 330)], fill=SKIN_SH, width=int(5 * k))
    d.line([H(30, 300), H(20, 330)], fill=SKIN_SH, width=int(5 * k))
    for sgn in (-1, 1):                                                                       # orejas
        e0, e1 = H(sgn * 112, 130), H(sgn * 140, 205)
        d.ellipse([min(e0[0], e1[0]), e0[1], max(e0[0], e1[0]), e1[1]], fill=SKIN, outline=SKIN_LINE, width=lw)
    f0, f1 = H(-116, 22), H(116, 288)
    d.rounded_rectangle([f0[0], f0[1], f1[0], f1[1]], radius=int(96 * k), fill=SKIN, outline=SKIN_LINE, width=lw)
    # mandíbula marcada
    d.arc([H(-104, 150)[0], H(0, 150)[1], H(104, 0)[0], H(0, 286)[1]], 25, 155, fill=SKIN_SH, width=int(5 * k))
    # cabello corto con copete
    hair = [H(-120, 120), H(-122, 60), H(-100, 12), H(-50, -14), H(10, -26), H(70, -16), H(108, 14), H(124, 60),
            H(122, 120), H(108, 92), H(96, 70), H(40, 62), H(-10, 72), H(-60, 70), H(-100, 84), H(-110, 104)]
    d.polygon(hair, fill=HAIR)
    # cejas
    lift = -12 if expr == "wow" else 0
    for sgn in (-1, 1):
        d.line([H(sgn * 82, 128 + lift), H(sgn * 52, 118 + lift), H(sgn * 26, 122 + lift)], fill=HAIR, width=int(15 * k), joint="curve")
    # ojos (parpadean)
    blink = (t % 3.3) < 0.13
    for sgn in (-1, 1):
        cx, cy = H(sgn * 52, 156)
        wink = expr == "wink" and sgn > 0
        if blink or wink:
            d.arc([cx - 22 * k, cy - 12 * k, cx + 22 * k, cy + 10 * k], 20, 160, fill=HAIR, width=int(6 * k))
        else:
            d.ellipse([cx - 23 * k, cy - 15 * k, cx + 23 * k, cy + 15 * k], fill=EYE_W, outline=SKIN_LINE, width=lw)
            d.ellipse([cx - 11 * k, cy - 11 * k, cx + 11 * k, cy + 11 * k], fill=IRIS)
            d.ellipse([cx - 5 * k, cy - 5 * k, cx + 5 * k, cy + 5 * k], fill=(18, 14, 12))
            d.ellipse([cx + 2 * k, cy - 7 * k, cx + 7 * k, cy - 2 * k], fill=(255, 255, 255))
    # nariz
    d.line([H(-4, 168), H(-12, 205), H(8, 212)], fill=SKIN_SH, width=int(6 * k), joint="curve")
    # boca: habla, sonríe o se sorprende
    mx, my = H(0, 240)
    talking = t < talk_until
    if talking:
        op = 0.25 + 0.75 * abs(math.sin(t * 11.0) * math.sin(t * 4.3 + 0.7))
    elif expr == "wow":
        op = 0.8
    else:
        op = 0.0
    if op > 0.05:
        hgt = (10 + 30 * op) * k
        d.rounded_rectangle([mx - 34 * k, my - 8 * k, mx + 34 * k, my - 8 * k + hgt], radius=int(min(hgt / 2, 18 * k)), fill=MOUTH, outline=SKIN_LINE, width=lw)
        d.rectangle([mx - 26 * k, my - 6 * k, mx + 26 * k, my + 2 * k], fill=TEETH)
    else:
        d.arc([mx - 42 * k, my - 34 * k, mx + 42 * k, my + 14 * k], 20, 160, fill=MOUTH, width=int(8 * k))



def render_host(size, t, origin, k, **kw):
    """Atajo: imagen RGBA de `size` con el personaje (supermuestreo 2x)."""
    ss = 2
    big = Image.new("RGBA", (size[0] * ss, size[1] * ss), (0, 0, 0, 0))
    draw_host(big, t, origin, k, ss=ss, **kw)
    return big.reduce(ss)
