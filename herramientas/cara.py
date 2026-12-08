"""Piel del rostro y orejas con la misma luz por normales que el cuerpo (cuerpo.py).

El rostro es una superficie (mapa de alturas) con volúmenes anatómicos: frente, arco de las cejas, cuencas de
los ojos, pómulos, nariz, labios, mentón. Los rasgos (ojos, cejas, boca, cabello) se pintan encima en
personaje.py.
"""
import math

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

from cuerpo import SKIN_STOPS, LIGHT, HALF, ACC, LINE, _ramp, catmull


def _grid(w, h, ox, oy, S):
    yy, xx = np.mgrid[0:h * S, 0:w * S].astype(np.float32)
    return xx / S - ox, yy / S - oy


def sdf_polygon(X, Y, pts):
    P = np.array(pts, np.float32)
    d = (X - P[0, 0]) ** 2 + (Y - P[0, 1]) ** 2
    s = np.ones_like(X)
    for i in range(len(P)):
        vi, vj = P[i], P[i - 1]
        ex, ey = vj[0] - vi[0], vj[1] - vi[1]
        wx, wy = X - vi[0], Y - vi[1]
        t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-9), 0, 1)
        bx, by = wx - ex * t, wy - ey * t
        d = np.minimum(d, bx * bx + by * by)
        c1 = Y >= vi[1]; c2 = Y < vj[1]; c3 = ex * wy > ey * wx
        s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s * np.sqrt(d)


def sdf_ellipse(X, Y, c, ang, a, b):
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    u = (X - c[0]) * ca + (Y - c[1]) * sa
    v = -(X - c[0]) * sa + (Y - c[1]) * ca
    q = np.sqrt((u / a) ** 2 + (v / b) ** 2)
    return (q - 1) * min(a, b)


def bump(X, Y, c, ang, a, b, amp, power=2):
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    u = (X - c[0]) * ca + (Y - c[1]) * sa
    v = -(X - c[0]) * sa + (Y - c[1]) * ca
    q = np.clip((u / a) ** 2 + (v / b) ** 2, 0, 1)
    return amp * (1 - q) ** power


def tube(S, R):
    s = np.clip(-S, 0, R)
    return np.sqrt(s * (2 * R - s))


def light(Hh, S, px, stops=SKIN_STOPS, spec=0.1, power=24, ao_sig=10, rim=0.5):
    """Color iluminado de una superficie. px = píxeles por unidad de diseño."""
    Hs = gaussian_filter(Hh, 0.8 * px)
    gy, gx = np.gradient(Hs)
    gx *= px; gy *= px
    nz = 1.0 / np.sqrt(gx * gx + gy * gy + 1.0)
    nx, ny = -gx * nz, -gy * nz
    d = nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]
    v = np.clip((d + 0.28) / 1.18, 0, 1)
    col = _ramp(v, stops)
    sp = np.clip(nx * HALF[0] + ny * HALF[1] + nz * HALF[2], 0, 1) ** power * spec
    col += sp[..., None] * np.array((255, 240, 226), np.float32)
    cav = gaussian_filter(Hh, ao_sig * px) - Hh
    col *= (1 - 0.45 * np.clip(cav / 18.0, 0, 1))[..., None]
    near = np.clip(1 + S / 8.0, 0, 1)
    r = np.clip((nx - 0.25) / 0.5, 0, 1) * near * rim
    col = col * (1 - r[..., None]) + ACC * r[..., None]
    return col


def _line(S, w, px):
    return np.clip((w / 2 - np.abs(S + w / 2)) * px + 0.5, 0, 1)


FACE_H = [  # volúmenes del rostro: (centro, ángulo, a, b, amplitud)
    ((0, 108), 0, 104, 72, 8),           # frente
    ((-52, 182), -6, 50, 15, 9), ((52, 182), 6, 50, 15, 9), ((0, 182), 0, 18, 15, 5),   # arco de cejas
    ((-55, 206), 0, 40, 21, -15), ((55, 206), 0, 40, 21, -15),                           # cuencas
    ((-84, 232), -20, 40, 24, 6), ((84, 232), 20, 40, 24, 6),                            # pómulos
    ((-94, 266), 0, 26, 26, -3), ((94, 266), 0, 26, 26, -3),                             # bajo el pómulo
    ((-109, 150), 0, 18, 38, -4), ((109, 150), 0, 18, 38, -4),                           # sienes
    ((0, 228), 0, 13, 42, 10),           # puente de la nariz
    ((0, 259), 0, 18, 14, 12),           # punta de la nariz
    ((-16, 267), 0, 11, 9, 5), ((16, 267), 0, 11, 9, 5),                                 # aletas
    ((0, 300), 0, 50, 32, 8),            # zona de la boca
    ((0, 293), 0, 34, 7, 4), ((0, 307), 0, 28, 8, 5),                                    # labios
    ((0, 321), 0, 24, 6, -4),            # surco bajo el labio
    ((0, 338), 0, 38, 18, 7),            # mentón
    ((-100, 290), -30, 22, 42, 4), ((100, 290), 30, 22, 42, 4),                          # ángulo de la mandíbula
]


def face_skin(w, h, ox, oy, S, face_pts, ear_pts_l):
    """RGBA del rostro y orejas iluminados, al tamaño del lienzo de la cabeza."""
    X, Y = _grid(w, h, ox, oy, S)
    out = np.zeros((h * S, w * S, 4), np.float32)
    # orejas (detrás del contorno del rostro)
    for sgn in (-1, 1):
        ear = [(sgn * abs(x), y) for x, y in ear_pts_l]
        if sgn > 0:
            ear = ear[::-1]
        Se = sdf_polygon(X, Y, catmull(ear, 4))
        He = tube(Se, 16) + bump(X, Y, (sgn * 134, 198), 0, 12, 26, -8)
        col = light(He, Se, S, rim=0.35 if sgn > 0 else 0)
        a = np.clip(0.5 - Se * S, 0, 1)
        col = col * (1 - _line(Se, 2.6, S)[..., None]) + LINE * _line(Se, 2.6, S)[..., None]
        a = np.maximum(a, _line(Se, 2.6, S))
        out[..., :3] = out[..., :3] * (1 - a[..., None]) + col * a[..., None]
        out[..., 3] = np.maximum(out[..., 3], a)
    Sf = sdf_polygon(X, Y, catmull(face_pts, 6))
    Hh = tube(gaussian_filter(Sf, 4 * S), 58)          # rostro de planos amplios, sin crestas
    for c, ang, a, b, amp in FACE_H:
        Hh += bump(X, Y, c, ang, a, b, amp)
    Hh *= np.clip(-Sf * S, 0, 1)
    col = light(Hh, Sf, S, spec=0.06, power=18)
    # calidez en mejillas y nariz
    warm = (bump(X, Y, (-70, 252), 0, 40, 26, 1) + bump(X, Y, (70, 252), 0, 40, 26, 1) +
            bump(X, Y, (0, 258), 0, 16, 14, 0.8))
    col = col * (1 - 0.14 * warm[..., None]) + np.array((214, 112, 98), np.float32) * 0.14 * warm[..., None]
    # barba incipiente con textura fina
    stub = np.clip(bump(X, Y, (0, 318), 0, 118, 52, 1, 1) * 1.6 - bump(X, Y, (0, 300), 0, 40, 16, 1, 1) * 1.2, 0, 1)
    stub *= np.clip((Y - 236) / 30.0, 0, 1)
    rng = np.random.default_rng(7)
    grain = gaussian_filter(rng.random(X.shape).astype(np.float32), 0.7)
    stub = stub * (0.8 + 0.4 * grain)
    col = col * (1 - 0.15 * stub[..., None]) + np.array((84, 62, 54), np.float32) * 0.15 * stub[..., None]
    a = np.clip(0.5 - Sf * S, 0, 1)
    ln = _line(Sf, 2.8, S)
    col = col * (1 - ln[..., None]) + LINE * ln[..., None]
    a = np.maximum(a, ln)
    out[..., :3] = out[..., :3] * (1 - a[..., None]) + col * a[..., None]
    out[..., 3] = np.maximum(out[..., 3], a)
    out[..., 3] *= 255
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


HAIR_STOPS = [(0.0, (6, 4, 3)), (0.45, (15, 10, 8)), (0.7, (28, 19, 14)), (0.88, (52, 37, 27)), (1.0, (92, 66, 48))]


def lit_shape(w, h, ox, oy, S, pts, stops, R, bumps=(), spec=0.1, power=24, rim=0.4, smooth=6):
    """Forma rellena con volumen (para el cabello): RGBA sin contorno."""
    X, Y = _grid(w, h, ox, oy, S)
    Sd = sdf_polygon(X, Y, catmull(pts, smooth))
    Hh = tube(gaussian_filter(Sd, 3 * S), R)
    for c, ang, a, b, amp in bumps:
        Hh += bump(X, Y, c, ang, a, b, amp)
    Hh *= np.clip(-Sd * S, 0, 1)
    col = light(Hh, Sd, S, stops=stops, spec=spec, power=power, ao_sig=6, rim=rim)
    a = np.clip(0.5 - Sd * S, 0, 1) * 255
    return Image.fromarray(np.dstack([np.clip(col, 0, 255), a]).astype(np.uint8), "RGBA")
