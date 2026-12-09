"""Cuerpo del narrador como UNA sola pieza.

En lugar de figuras encimadas (hombro, brazo, antebrazo con contorno cada una), el cuerpo se modela con
campos de distancia (SDF) unidos suavemente y un mapa de alturas. La luz (arriba a la izquierda) se calcula
con las normales de esa superficie, así cuello, trapecios, hombros, brazos y torso se funden sin costuras.
El contorno café sólo va en la silueta y donde un brazo pasa por delante del torso.

Coordenadas de diseño: x a la derecha, y hacia abajo, origen = centro superior de la cabeza (igual que
personaje.py). La imagen cubre x ±700, y -290..1630 a 1 px por unidad.
"""
import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

SC = 0.8                                  # píxeles por unidad de diseño
DW, DH, OX, OY = 1520, 3330, 760, 300     # extensión del diseño: cuerpo completo, de la cabeza a los pies
W, H = int(DW * SC), int(DH * SC)
BIG = 1.0e4

SKIN_STOPS = [(0.0, (98, 54, 42)), (0.3, (152, 94, 70)), (0.55, (206, 150, 113)), (0.8, (232, 184, 146)),
              (1.0, (247, 210, 178))]
SHORTS_STOPS = [(0.0, (8, 8, 11)), (0.35, (19, 20, 25)), (0.62, (33, 35, 42)), (0.86, (52, 55, 66)),
                (1.0, (74, 78, 92))]
SHOE_STOPS = [(0.0, (10, 11, 14)), (0.4, (26, 28, 34)), (0.7, (46, 49, 58)), (0.9, (82, 86, 100)), (1.0, (124, 130, 146))]
SHIRT_STOPS = [(0.0, (16, 18, 24)), (0.33, (31, 35, 44)), (0.6, (50, 55, 68)), (0.85, (74, 81, 98)),
               (1.0, (98, 106, 126))]
TRIM_STOPS = [(0.0, (78, 104, 16)), (0.4, (146, 196, 42)), (0.7, (200, 255, 61)), (1.0, (232, 255, 160))]
LINE = np.array((70, 38, 26), np.float32)
SHIRT_LINE = np.array((12, 14, 19), np.float32)
ACC = np.array((200, 255, 61), np.float32)
_l = np.array((-0.5, -0.66, 0.78), np.float32)
LIGHT = _l / np.linalg.norm(_l)
_h = LIGHT + np.array((0, 0, 1), np.float32)
HALF = _h / np.linalg.norm(_h)

UA, FA = 400, 350            # proporciones realistas (cabeza ≈ 370 de alto)
SHX, SHY = 300, 560
HS = 1.55                    # escala de las manos
ARM_POSES = {
    # (ángulo brazo, ángulo antebrazo, mano) en grados de pantalla (y hacia abajo); "L" = izquierda de pantalla
    "hips":    {"L": (122, 48, "fist"), "R": (58, 132, "fist")},
    "present": {"L": (95, -128, "open", 0.8), "R": (58, 132, "fist")},   # 0.85: antebrazo en escorzo
    "wave":    {"L": (128, -92, "open"), "R": (58, 132, "fist")},
    "flex":    {"L": (205, -40, "fist"), "R": (-25, -140, "fist")},
    "thumbs":  {"L": (122, 48, "fist"), "R": (62, -96, "thumb")},
}


# ---------------------------------------------------------------------------------------------- primitivas
@lru_cache(maxsize=1)
def _grid():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    return xx / SC - OX, yy / SC - OY


def _win(x0, y0, x1, y1):
    c0 = max(0, int(math.floor((x0 + OX) * SC))); c1 = min(W, int(math.ceil((x1 + OX) * SC)) + 1)
    r0 = max(0, int(math.floor((y0 + OY) * SC))); r1 = min(H, int(math.ceil((y1 + OY) * SC)) + 1)
    return slice(r0, max(r0, r1)), slice(c0, max(c0, c1))


def _local(win):
    gx, gy = _grid()
    return gx[win], gy[win]


def smin(a, b, k):
    k = np.maximum(k, 1e-3)
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def tube(S, R):
    s = np.clip(-S, 0, R)
    return np.sqrt(s * (2 * R - s))


def capsule(a, b, radii, pad=48):
    """Cápsula con radio variable [(t, r)]; devuelve (ventana, sdf, altura de tubo)."""
    rs = [r for _, r in radii]
    m = max(rs) + pad
    win = _win(min(a[0], b[0]) - m, min(a[1], b[1]) - m, max(a[0], b[0]) + m, max(a[1], b[1]) + m)
    X, Y = _local(win)
    ex, ey = b[0] - a[0], b[1] - a[1]
    L2 = ex * ex + ey * ey or 1.0
    t = np.clip(((X - a[0]) * ex + (Y - a[1]) * ey) / L2, 0, 1)
    dx = X - a[0] - ex * t; dy = Y - a[1] - ey * t
    d = np.sqrt(dx * dx + dy * dy)
    r = np.interp(t, [p[0] for p in radii], rs).astype(np.float32)
    return win, d - r, np.sqrt(np.maximum(r * r - d * d, 0))


def ellipse(c, ang, a, b, depth=None, pad=48):
    m = max(a, b) + pad
    win = _win(c[0] - m, c[1] - m, c[0] + m, c[1] + m)
    X, Y = _local(win)
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    u = (X - c[0]) * ca + (Y - c[1]) * sa
    v = -(X - c[0]) * sa + (Y - c[1]) * ca
    q = np.sqrt((u / a) ** 2 + (v / b) ** 2)
    return win, (q - 1) * min(a, b), (depth or min(a, b)) * np.sqrt(np.maximum(1 - q * q, 0))


def rbox(c, ang, hx, hy, rr, pad=40):
    m = max(hx, hy) + pad
    win = _win(c[0] - m, c[1] - m, c[0] + m, c[1] + m)
    X, Y = _local(win)
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    u = (X - c[0]) * ca + (Y - c[1]) * sa
    v = -(X - c[0]) * sa + (Y - c[1]) * ca
    qx = np.abs(u) - (hx - rr); qy = np.abs(v) - (hy - rr)
    S = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2) + np.minimum(np.maximum(qx, qy), 0) - rr
    qe = (u / hx) ** 2 + (v / hy) ** 2
    Hh = tube(S, rr) + 0.35 * min(hx, hy) * np.sqrt(np.maximum(1 - qe, 0))
    return win, S, Hh


def polygon(pts, pad=48):
    P = np.array(pts, np.float32)
    win = _win(P[:, 0].min() - pad, P[:, 1].min() - pad, P[:, 0].max() + pad, P[:, 1].max() + pad)
    X, Y = _local(win)
    d = (X - P[0, 0]) ** 2 + (Y - P[0, 1]) ** 2
    s = np.ones_like(X)
    n = len(P)
    for i in range(n):
        vi, vj = P[i], P[i - 1]
        ex, ey = vj[0] - vi[0], vj[1] - vi[1]
        wx, wy = X - vi[0], Y - vi[1]
        tt = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-9), 0, 1)
        bx, by = wx - ex * tt, wy - ey * tt
        d = np.minimum(d, bx * bx + by * by)
        c1 = Y >= vi[1]; c2 = Y < vj[1]; c3 = ex * wy > ey * wx
        s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return win, s * np.sqrt(d)


def bump(B, c, ang, a, b, amp):
    win = _win(c[0] - max(a, b) - 2, c[1] - max(a, b) - 2, c[0] + max(a, b) + 2, c[1] + max(a, b) + 2)
    X, Y = _local(win)
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    u = (X - c[0]) * ca + (Y - c[1]) * sa
    v = -(X - c[0]) * sa + (Y - c[1]) * ca
    q = np.clip((u / a) ** 2 + (v / b) ** 2, 0, 1)
    B[win] += amp * (1 - q) ** 2


def catmull(points, n=4):
    pts = list(points)
    N = len(pts)
    out = []
    for i in range(N):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % N], pts[(i + 2) % N]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(2)))
    return out


def _mirror(half):
    """Medio contorno (lado derecho, de arriba abajo) → contorno cerrado simétrico."""
    return list(half) + [(-x, y) for x, y in reversed(half)]


# ---------------------------------------------------------------------------------------------- torso fijo
TORSO_R = [(0, 455), (130, 450), (230, 466), (282, 500), (294, 580), (290, 660), (294, 740), (300, 820),
           (290, 920), (268, 1040), (250, 1160), (254, 1300), (258, 1430), (210, 1500), (0, 1520)]
SHIRT_R = [(0, 604), (64, 576), (100, 524), (116, 445), (122, 330), (204, 330), (210, 445), (218, 520), (230, 590),
           (250, 650), (276, 700), (360, 726), (360, 1322), (240, 1338), (120, 1346), (0, 1350)]
SHORTS_R = [(0, 1236), (258, 1236), (266, 1320), (276, 1460), (272, 1600), (264, 1722), (150, 1738), (52, 1702),
            (0, 1566)]


def _put(S, Hh, win, Sl, Hl, k, kh=None):
    S[win] = smin(S[win], Sl, k)
    Hh[win] = smax(Hh[win], Hl, kh if kh is not None else k)


@lru_cache(maxsize=1)
def _torso():
    S = np.full((H, W), BIG, np.float32)
    Hh = np.zeros((H, W), np.float32)
    win, Sp = polygon(catmull(_mirror(TORSO_R), 3))
    S[win] = Sp
    Hh[win] = tube(Sp, 150)
    _put(S, Hh, *capsule((0, 280), (0, 476), [(0, 96), (0.6, 102), (1, 118)]), 30)
    for sgn in (-1, 1):
        _put(S, Hh, *capsule((sgn * 40, 400), (sgn * 300, 500), [(0, 58), (0.5, 50), (1, 34)]), 36)
    B = np.zeros((H, W), np.float32)
    for sgn in (-1, 1):
        bump(B, (sgn * 132, 676), sgn * 8, 138, 88, 40)          # pectorales
        bump(B, (sgn * 166, 440), sgn * 21, 124, 36, 14)         # trapecios
        bump(B, (sgn * 128, 470), sgn * 3, 110, 10, 6)           # clavículas
        bump(B, (sgn * 52, 396), 90 + sgn * 23.6, 76, 16, 8)     # esternocleidomastoideos
        bump(B, (sgn * 256, 820), 82 * sgn, 130, 44, 10)         # dorsales
    bump(B, (0, 472), 0, 22, 12, -6)                             # escotadura del esternón
    F = np.zeros((H, W), np.float32)                             # pliegues de la tela (sólo en la camiseta)
    for c, ang, a, b, amp in (((-200, 1150), 72, 116, 22, 9), ((190, 1190), 108, 100, 20, 8),
                              ((-40, 1290), 14, 124, 24, 6)):
        bump(F, c, ang, a, b, amp)
    win, Sshirt = polygon(catmull(_mirror(SHIRT_R), 3))
    Sp_full = np.full((H, W), BIG, np.float32)
    Sp_full[win] = Sshirt
    return S, Hh, B, F, Sp_full


# ---------------------------------------------------------------------------------------------- brazos
def _dir(a):
    r = math.radians(a)
    return (math.cos(r), math.sin(r))


def _add(p, v, k=1.0):
    return (p[0] + v[0] * k, p[1] + v[1] * k)


def _ang(v):
    return math.degrees(math.atan2(v[1], v[0]))


def _hand(kind, wr, u, pt):
    """Primitivas de la mano en el marco (u = a lo largo del antebrazo, pt = lado del pulgar).
    Devuelve [(nombre, (ventana, sdf, altura))] y trazos de detalle [(puntos, ancho)]."""
    L = lambda x, y: (wr[0] + u[0] * x * HS + pt[0] * y * HS, wr[1] + u[1] * x * HS + pt[1] * y * HS)
    au = _ang(u)
    prims, details, nails = [], [], []
    if kind == "fist":
        prims.append(("palm", rbox(L(50, 0), au, 50 * HS, 46 * HS, 24 * HS)))
        prims.append(("thumb", capsule(L(22, 36), L(80, 28), [(0, 15 * HS), (1, 13 * HS)])))
        for y in (-27, -9, 9):
            details.append(([L(76, y), L(99, y + 1)], 3))
    elif kind == "open":
        prims.append(("palm", rbox(L(46, 0), au, 46 * HS, 42 * HS, 22 * HS)))
        for i, (y, a, ln) in enumerate(((28, 10, 68), (9, 3, 76), (-10, -4, 72), (-28, -11, 58))):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            d = (u[0] * ca + pt[0] * sa, u[1] * ca + pt[1] * sa)
            base = L(82, y)
            prims.append((f"f{i}", capsule(base, _add(base, d, ln * HS), [(0, 11 * HS), (1, 9.5 * HS)], pad=20)))
            nails.append((_add(base, d, (ln - 6) * HS), _ang(d)))
        ca, sa = math.cos(math.radians(34)), math.sin(math.radians(34))
        d = (u[0] * ca + pt[0] * sa, u[1] * ca + pt[1] * sa)
        b0 = L(36, 30)
        prims.append(("thumb", capsule(b0, _add(b0, d, 60 * HS), [(0, 16 * HS), (1, 12 * HS)], pad=20)))
        nails.append((_add(b0, d, 53 * HS), _ang(d)))
        details = [([L(30, -22), L(52, 0), L(58, 24)], 2.2)]
    else:  # "thumb": 👍 puño vertical, dedos enrollados de lado y pulgar grueso hacia arriba
        prims.append(("palm", rbox(L(52, -4), au, 52 * HS, 44 * HS, 22 * HS)))
        for i, x in enumerate((24, 47, 70, 92)):
            prims.append((f"r{i}", capsule(L(x, 30), L(x, -50), [(0, 12.5 * HS), (1, 12.5 * HS)], pad=16)))
        prims.append(("thumb", capsule(L(98, 30), L(168, 38), [(0, 17 * HS), (0.6, 15.5 * HS), (1, 13.5 * HS)], pad=20)))
        nails.append((L(160, 38), au))
    return prims, details, nails


UA_PROF = [(0, 84), (0.3, 90), (0.5, 90), (0.75, 76), (0.92, 64), (1, 60)]
FA_PROF = [(0, 62), (0.2, 70), (0.5, 57), (0.8, 46), (1, 42)]


def _seg_tr(X, Y, a, b, prof):
    ex, ey = b[0] - a[0], b[1] - a[1]
    t = np.clip(((X - a[0]) * ex + (Y - a[1]) * ey) / (ex * ex + ey * ey), 0, 1)
    d = np.hypot(X - a[0] - ex * t, Y - a[1] - ey * t)
    r = np.interp(t, [p[0] for p in prof], [p[1] for p in prof]).astype(np.float32)
    return d, r


def _arm(side, pose, wave_off):
    spec = ARM_POSES[pose][side]
    a1, a2, hand = spec[:3]
    fa_k = spec[3] if len(spec) > 3 else 1.0
    if pose == "wave" and side == "L":
        a2 += wave_off
    sgn = -1 if side == "L" else 1
    u1, u2 = _dir(a1), _dir(a2)
    sh = (sgn * SHX, SHY)
    el = _add(sh, u1, UA)
    wr = _add(el, u2, FA * fa_k)
    bend = 1 if (u1[0] * u2[1] - u1[1] * u2[0]) > 0 else -1
    n1 = (-u1[1] * bend, u1[0] * bend)          # normal hacia el lado que flexiona (bíceps)
    n2 = (-u2[1] * bend, u2[0] * bend)
    flex = 1.15 if pose == "flex" else 1.0
    dc = _add(_add(sh, u1, 52), (sgn * 4, -12))
    S = np.full((H, W), BIG, np.float32)
    win, Sd, _ = ellipse(dc, _ang(u1), 140, 96)
    S[win] = Sd
    Sdelt = S.copy()
    for (w, Sl, _), k in ((capsule(sh, el, UA_PROF), 30),
                          (ellipse(_add(_add(sh, u1, UA * 0.55), n1, 20 * flex), _ang(u1), 140, 60 * flex), 24),
                          (ellipse(_add(_add(sh, u1, UA * 0.37), n1, -18), _ang(u1), 140, 62), 24),
                          (capsule(el, wr, FA_PROF), 22),
                          (ellipse(_add(_add(el, u2, FA * fa_k * 0.26), n2, -14), _ang(u2), 104 * fa_k, 44), 18)):
        S[w] = smin(S[w], Sl, k)
    # superficie lisa: tubo con el radio local del brazo/antebrazo (sin crestas entre piezas)
    X, Y = _grid()
    d1, r1 = _seg_tr(X, Y, sh, el, UA_PROF)
    d2, r2 = _seg_tr(X, Y, el, wr, FA_PROF)
    R = gaussian_filter(np.where(d1 - r1 < d2 - r2, r1 + 8, r2 + 6), 10 * SC)
    Hh = tube(S, R)
    B = np.zeros((H, W), np.float32)
    bump(B, _add(dc, u1, -14), _ang(u1), 130, 92, 14)                                     # deltoides
    bump(B, _add(_add(sh, u1, UA * 0.56), n1, 22 * flex), _ang(u1), 150, 56 * flex, 14 * flex)  # bíceps
    bump(B, _add(_add(sh, u1, UA * 0.4), n1, -24), _ang(u1), 150, 54, 9)                 # tríceps
    bump(B, _add(_add(el, u2, FA * fa_k * 0.25), n2, -18), _ang(u2), 110 * fa_k, 40, 9)  # extensores
    Hh += B * np.clip(-S / 6.0, 0, 1)
    # mano: lado del pulgar hacia la línea media del cuerpo
    p = (-u2[1], u2[0])
    if p[0] * (-sgn) < 0 or (abs(p[0]) < 0.2 and p[1] > 0):
        p = (-p[0], -p[1])
    prims, details, nails = _hand(hand, wr, u2, p)
    parts = {}
    Shand = np.full((H, W), BIG, np.float32)
    for name, (w, Sl, Hl) in prims:
        full = np.full((H, W), BIG, np.float32); full[w] = Sl
        parts[name] = full
        Shand = np.minimum(Shand, full)
        Hh[w] = smax(Hh[w], Hl, 4)
    Sbody = S.copy()
    S = smin(S, Shand, 10)
    root = np.exp(-((X - dc[0]) ** 2 + (Y - dc[1]) ** 2) / 120.0 ** 2)
    # el borde del deltoides se funde con pecho y trapecio (sin línea); el resto del brazo va por delante
    hard = np.clip(Sdelt / 34.0, 0, 1)
    alpha = np.clip(0.5 - S * SC, 0, 1) * hard + np.clip(-S / 22.0, 0, 1) * (1 - hard)
    return dict(S=S, H=Hh, alpha=alpha, hard=hard, root=root, parts=parts, details=details, nails=nails, Sbody=Sbody,
                Shand=Shand,
                sh=sh, el=el, wr=wr, hand=hand)


TH_PROF = [(0, 132), (0.25, 128), (0.55, 112), (0.85, 84), (1, 70)]
CA_PROF = [(0, 68), (0.18, 82), (0.35, 86), (0.6, 66), (0.85, 48), (1, 44)]


def _unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy) or 1.0
    return (dx / n, dy / n)


@lru_cache(maxsize=1)
def _lower():
    """Piernas (una pieza cada una), tenis y short. De pie, con los pies un poco separados."""
    X, Y = _grid()
    S = np.full((H, W), BIG, np.float32); Hh = np.zeros((H, W), np.float32)
    Sshoe = np.full((H, W), BIG, np.float32); Ssole = np.full((H, W), BIG, np.float32)
    Hshoe = np.zeros((H, W), np.float32)
    for sgn in (-1, 1):
        hp, kn, an = (sgn * 128, 1420), (sgn * 150, 2180), (sgn * 172, 2800)
        ut, uc = _unit(hp, kn), _unit(kn, an)
        at, ac = _ang(ut), _ang(uc)
        inw = (-sgn, 0)
        Sl = np.full((H, W), BIG, np.float32)
        w, s_, _ = capsule(hp, kn, TH_PROF); Sl[w] = s_
        for (w, s_, _), k in ((ellipse(_add(_add(hp, ut, 200), inw, 44), at, 220, 90), 30),      # aductores
                              (ellipse(_add(_add(hp, ut, 390), inw, -44), at, 320, 88), 30),     # vasto lateral
                              (ellipse(_add(_add(kn, ut, -125), inw, 48), at, 96, 58), 20),      # vasto medial
                              (ellipse(kn, at, 70, 66), 20),                                     # rodilla
                              (capsule(kn, an, CA_PROF), 24),
                              (ellipse(_add(_add(kn, uc, 210), inw, 32), ac, 160, 66), 22),      # gemelo interno
                              (ellipse(_add(_add(kn, uc, 190), inw, -30), ac, 150, 60), 22)):    # gemelo externo
            Sl[w] = smin(Sl[w], s_, k)
        d1, r1 = _seg_tr(X, Y, hp, kn, TH_PROF)
        d2, r2 = _seg_tr(X, Y, kn, an, CA_PROF)
        R = gaussian_filter(np.where(d1 - r1 < d2 - r2, r1 + 10, r2 + 8), 10 * SC)
        Hl = tube(Sl, R)
        B = np.zeros((H, W), np.float32)
        bump(B, _add(_add(kn, ut, -130), inw, 40), at, 92, 46, 16)
        bump(B, _add(_add(hp, ut, 390), inw, -44), at, 300, 60, 12)
        bump(B, _add(hp, ut, 360), at, 270, 52, 10)
        bump(B, _add(kn, uc, 12), ac, 36, 32, 10)
        bump(B, _add(_add(kn, uc, 230), inw, 32), ac, 150, 46, 14)
        bump(B, _add(_add(kn, uc, 205), inw, -28), ac, 130, 40, 10)
        Hl += B * np.clip(-Sl / 6.0, 0, 1)
        S = np.minimum(S, Sl); Hh = np.maximum(Hh, Hl)
        w, s_, h_ = rbox((sgn * 190, 2856), 0, 88, 62, 44)                                     # tenis
        Sshoe[w] = np.minimum(Sshoe[w], s_); Hshoe[w] = np.maximum(Hshoe[w], h_)
        w, s_, h_ = rbox((sgn * 192, 2906), 0, 96, 17, 15)                                     # suela lima
        Ssole[w] = np.minimum(Ssole[w], s_); Hshoe[w] = np.maximum(Hshoe[w], h_ * 0.8)
    win, Sp = polygon(catmull(_mirror(SHORTS_R), 3))
    Ssh = np.full((H, W), BIG, np.float32); Ssh[win] = Sp
    Hs = np.maximum(tube(Ssh, 110), 0.55 * (Hh + 14) * np.clip(-S * SC, 0, 1))
    Fs = np.zeros((H, W), np.float32)
    for sgn in (-1, 1):
        bump(Fs, (sgn * 62, 1610), 90 - sgn * 35, 110, 10, 6)
        bump(Fs, (sgn * 205, 1500), 90 + sgn * 15, 90, 9, 5)
    Hs = gaussian_filter(Hs, 12 * SC) + Fs
    Sstr = np.full((H, W), BIG, np.float32)
    for sgn in (-1, 1):
        w, s_, _ = capsule((sgn * 262, 1296), (sgn * 268, 1716), [(0, 9), (1, 9)], pad=6)
        Sstr[w] = np.minimum(Sstr[w], s_)
    return dict(S_legs=S, H_legs=Hh, S_shoe=np.minimum(Sshoe, Ssole), S_sole=Ssole, H_shoe=Hshoe,
                S_shorts=Ssh, H_shorts=Hs, S_stripe=Sstr)


# ---------------------------------------------------------------------------------------------- luz
def _ramp(v, stops):
    xs = [s[0] for s in stops]
    return np.stack([np.interp(v, xs, [s[1][c] for s in stops]) for c in range(3)], -1).astype(np.float32)


def _shade(Hh, stops, spec=0.09, power=22, sig=1.1):
    Hs = gaussian_filter(Hh, sig)
    gy, gx = np.gradient(Hs)
    gx *= SC; gy *= SC
    nz = 1.0 / np.sqrt(gx * gx + gy * gy + 1.0)
    nx, ny = -gx * nz, -gy * nz
    d = nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]
    v = np.clip((d + 0.28) / 1.18, 0, 1)
    col = _ramp(v, stops)
    sp = np.clip(nx * HALF[0] + ny * HALF[1] + nz * HALF[2], 0, 1) ** power * spec
    col += sp[..., None] * np.array((255, 240, 226), np.float32)
    cav = gaussian_filter(Hh, 13 * SC) - Hh
    col *= (1 - 0.45 * np.clip(cav / 26.0, 0, 1))[..., None]
    return col, v, nx


def _a(S, w=0.5):
    return np.clip(w - S * SC, 0, 1)


def _line(S, w):
    return np.clip((w / 2 - np.abs(S + w / 2)) * SC + 0.5, 0, 1)


def _mix(col, c2, a):
    return col * (1 - a[..., None]) + c2 * a[..., None]


def _over(col, color, a):
    return col * (1 - a[..., None]) + np.asarray(color, np.float32) * a[..., None]


# ---------------------------------------------------------------------------------------------- render
def render_body(pose="hips", wave_off=0.0):
    St, Ht, Bt, Ft, Sshirt = _torso()
    LW = _lower()
    arms = [_arm("L", pose, wave_off), _arm("R", pose, wave_off)]
    in_t = _a(St)
    Sb = St.copy()
    for A in arms:
        Sb = smin(Sb, A["S"], 30 * A["root"])
    S = np.minimum(np.minimum(Sb, LW["S_legs"]), np.minimum(LW["S_shorts"], LW["S_shoe"]))
    alpha = _a(S)
    near = np.clip(1 + S / 10.0, 0, 1) * alpha

    def rimmed(c, nx, k=0.45):                      # luz de borde lima en el lado derecho de la silueta
        r = np.clip((nx - 0.25) / 0.5, 0, 1) * near * k
        return _mix(c, ACC, r)

    col = np.zeros((H, W, 3), np.float32)
    # piernas y tenis
    a_l = _a(LW["S_legs"])
    c, _, nx = _shade(LW["H_legs"], SKIN_STOPS)
    col = _mix(col, rimmed(c, nx), a_l)
    c, _, nx = _shade(LW["H_shoe"], SHOE_STOPS, spec=0.14)
    sole, _, _ = _shade(LW["H_shoe"], TRIM_STOPS, spec=0.1)
    c = _mix(c, sole, _a(LW["S_sole"]))
    col = _mix(col, rimmed(c, nx, 0.3), _a(LW["S_shoe"]))
    col = _over(col, SHIRT_LINE, _line(LW["S_shoe"], 3.6) * _a(LW["S_legs"], 2) * 0.9)
    # torso (piel)
    Hb = np.maximum(Ht + Bt * in_t, tube(Sb, 16))
    skin, v, nx = _shade(Hb, SKIN_STOPS)
    col = _mix(col, rimmed(skin, nx), in_t)
    # short (cubre la cadera y medio muslo) con franja lima y sombra sobre los muslos
    a_sh = _a(LW["S_shorts"])
    sh = gaussian_filter(np.roll(a_sh, int(18 * SC), 0), 8 * SC) * (1 - a_sh) * a_l
    col *= (1 - 0.5 * sh)[..., None]
    c, _, nx = _shade(LW["H_shorts"], SHORTS_STOPS, spec=0.06, power=16)
    stripe, _, _ = _shade(LW["H_shorts"], TRIM_STOPS, spec=0.1)
    c = _mix(c, stripe, _a(LW["S_stripe"]))
    col = _mix(col, rimmed(c, nx, 0.3), a_sh)
    col = _over(col, SHIRT_LINE, _line(LW["S_shorts"], 3.6) * _a(LW["S_legs"], 2) * 0.9)
    # camiseta sobre torso y short
    arm_in = np.maximum(_a(arms[0]["S"]), _a(arms[1]["S"]))
    Hc = gaussian_filter(Hb, 7 * SC) + Ft
    cloth, vc, nxc = _shade(Hc, SHIRT_STOPS, spec=0.07, power=18)
    trim, _, _ = _shade(Hc, TRIM_STOPS, spec=0.12, power=20)
    shirt = _a(Sshirt) * in_t * (1 - arm_in)
    sh = gaussian_filter(np.roll(shirt, int(14 * SC), 0), 7 * SC) * (1 - shirt) * a_sh
    col *= (1 - 0.45 * sh)[..., None]
    col = _mix(col, rimmed(cloth, nxc, 0.25), shirt)
    gx_, gy_ = _grid()
    band = np.clip((-Sshirt - 2) * SC, 0, 1) * np.clip((14 + Sshirt) * SC, 0, 1) * shirt * (gy_ < 1290)
    col = _mix(col, trim, band)
    col = _over(col, SHIRT_LINE, _line(Sshirt, 3.0) * in_t * (1 - arm_in) * 0.9)
    # logo Fe impreso en la tela (sigue la luz)
    from avatar import _logo
    lg = np.asarray(_logo(int(200 * SC)).convert("RGBA"), np.float32)
    lx, ly = int(OX * SC) - lg.shape[1] // 2, int((OY + 900) * SC) - lg.shape[0] // 2
    reg = (slice(ly, ly + lg.shape[0]), slice(lx, lx + lg.shape[1]))
    f = np.clip(0.6 + 0.62 * vc[reg], 0.55, 1.15)[..., None]
    la = (lg[..., 3:4] / 255.0) * shirt[reg][..., None]
    col[reg] = col[reg] * (1 - la) + np.clip(lg[..., :3] * f, 0, 255) * la
    # sombra de la cabeza sobre el cuello
    hs = Image.new("L", (W, H), 0)
    cx, cy = (OX + 10) * SC, (OY + 368) * SC
    ImageDraw.Draw(hs).ellipse([cx - 120 * SC, cy - 56 * SC, cx + 120 * SC, cy + 56 * SC], fill=255)
    hsh = gaussian_filter(np.asarray(hs, np.float32) / 255.0, 15 * SC) * in_t * (1 - arm_in)
    col *= (1 - 0.5 * hsh)[..., None]
    # brazos por delante: su propia superficie, sombra proyectada y línea de oclusión
    behind = np.maximum(in_t, a_sh)
    for A in arms:
        af = A["alpha"]
        sh = np.roll(np.roll(_a(A["S"]) * A["hard"], int(22 * SC), 0), int(16 * SC), 1)
        sh = gaussian_filter(sh, 12 * SC) * (1 - arm_in) * behind
        col *= (1 - 0.42 * sh)[..., None]
        fcol, _, fnx = _shade(A["H"], SKIN_STOPS)
        col = _mix(col, rimmed(fcol, fnx), af)
        other = arms[1] if A is arms[0] else arms[0]
        others = np.maximum(behind, _a(other["S"]))
        col = _over(col, LINE, _line(A["S"], 3.4) * A["hard"] * others * 0.9)
        col = _over(col, LINE, _line(A["Shand"], 3.0) * np.maximum(_a(A["Sbody"], 2), behind) * 0.9)
        parts = A["parts"]
        for name, Sp in parts.items():          # costuras entre dedos / pulgar sobre el puño
            if name == "palm":
                continue
            rest = np.full((H, W), BIG, np.float32)
            for n2, S2 in parts.items():
                if n2 != name:
                    rest = np.minimum(rest, S2)
            col = _over(col, LINE, _line(Sp, 2.6) * _a(rest, 1.5) * 0.8)
    # contorno de la silueta
    cloth_m = gaussian_filter(np.maximum(np.maximum(shirt, a_sh), _a(LW["S_shoe"])), 2) > 0.5
    outline_col = np.where(cloth_m[..., None], SHIRT_LINE, LINE)
    a_out = _line(S, 4.4)
    col = col * (1 - a_out[..., None]) + outline_col * a_out[..., None]
    rgba = np.dstack([np.clip(col, 0, 255), np.clip(np.maximum(alpha, a_out) * 255, 0, 255)]).astype(np.uint8)
    img = Image.fromarray(rgba, "RGBA")
    _details(img, arms)
    return img


def _details(img, arms):
    """Pliegues de nudillos y uñas encima (líneas finas)."""
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    T = lambda p: ((p[0] + OX) * SC, (p[1] + OY) * SC)
    for A in arms:
        for pts, w in A["details"]:
            if w > 0:
                d.line([T(p) for p in pts], fill=tuple(int(c) for c in LINE) + (150,), width=max(1, int(w * SC)), joint="curve")
        for c, ang in A["nails"]:
            ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            pts = [T((c[0] + (ca * x - sa * y) * HS, c[1] + (sa * x + ca * y) * HS)) for x, y in
                   [(-7, -6), (4, -6.5), (8, 0), (4, 6.5), (-7, 6)]]
            d.polygon(pts, fill=(238, 204, 186, 170), outline=(176, 120, 96, 150))
    for sgn in (-1, 1):
        for k in range(3):
            y = 2822 + k * 15
            d.line([T((sgn * 190 - 20, y)), T((sgn * 190 + 20, y + 3))], fill=(196, 200, 210, 200), width=max(1, int(3 * SC)))
    img.alpha_composite(lay)


if __name__ == "__main__":
    import sys
    import time
    t0 = time.time()
    im = render_body(sys.argv[2] if len(sys.argv) > 2 else "hips")
    print("s", round(time.time() - t0, 1))
    bg = Image.new("RGB", im.size, (30, 33, 41)); bg.paste(im, (0, 0), im)
    bg.save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/cuerpo.png")
