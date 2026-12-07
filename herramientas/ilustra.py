"""Utilidades de ilustración vectorial con sombreado (estilo semirrealista) sobre Pillow.

Las formas se definen con puntos de control y se suavizan con splines Catmull-Rom.
Cada capa se dibuja en una imagen RGBA a escala S (supermuestreo) y se recorta con máscaras.
"""
import math
from PIL import Image, ImageDraw, ImageFilter, ImageChops


def catmull(points, closed=True, n=10):
    """Curva suave que pasa por los puntos de control."""
    P = list(points)
    if len(P) < 3:
        return P
    out = []
    L = len(P)
    rng = range(L) if closed else range(L - 1)
    for i in rng:
        p0 = P[(i - 1) % L] if (closed or i > 0) else P[0]
        p1 = P[i]
        p2 = P[(i + 1) % L]
        p3 = P[(i + 2) % L] if (closed or i + 2 < L) else P[-1]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    if not closed:
        out.append(P[-1])
    return out


class Lienzo:
    """Lienzo RGBA con transformación de coordenadas de diseño -> píxeles."""

    def __init__(self, w, h, ox, oy, S):
        # (ox, oy): posición en píxeles (a escala 1) del origen de diseño; S: supermuestreo
        self.S = S
        self.ox, self.oy = ox, oy
        self.size = (int(w * S), int(h * S))
        self.img = Image.new("RGBA", self.size, (0, 0, 0, 0))

    def T(self, p):
        return ((self.ox + p[0]) * self.S, (self.oy + p[1]) * self.S)

    def pts(self, pts):
        return [self.T(p) for p in pts]

    def new(self):
        return Image.new("RGBA", self.size, (0, 0, 0, 0))

    def _box(self, P, margin):
        xs = [q[0] for q in P]; ys = [q[1] for q in P]
        return (max(0, int(min(xs) - margin)), max(0, int(min(ys) - margin)),
                min(self.size[0], int(max(xs) + margin) + 1), min(self.size[1], int(max(ys) + margin) + 1))

    def _comp(self, lay, box, clip):
        if clip is not None:
            lay.putalpha(ImageChops.multiply(lay.getchannel("A"), clip.crop(box)))
        self.img.alpha_composite(lay, (box[0], box[1]))

    def mask(self, pts, smooth=True, n=10, blur=0):
        m = Image.new("L", self.size, 0)
        P = self.pts(catmull(pts, True, n) if smooth else pts)
        ImageDraw.Draw(m).polygon(P, fill=255)
        if blur:
            box = self._box(P, int(3 * blur * self.S) + 4)
            m.paste(m.crop(box).filter(ImageFilter.GaussianBlur(blur * self.S)), box[:2])
        return m

    def fill(self, pts, color, smooth=True, n=10, outline=None, width=0, alpha=255, clip=None, blur=0):
        """Rellena una forma; opcionalmente recortada por la máscara `clip` y difuminada."""
        P = self.pts(catmull(pts, True, n) if smooth else pts)
        box = self._box(P, int(3 * blur * self.S) + 4)
        if box[2] > box[0] and box[3] > box[1]:
            lay = Image.new("RGBA", (box[2] - box[0], box[3] - box[1]), (0, 0, 0, 0))
            ImageDraw.Draw(lay).polygon([(x - box[0], y - box[1]) for x, y in P], fill=tuple(color[:3]) + (alpha,))
            if blur:
                lay = lay.filter(ImageFilter.GaussianBlur(blur * self.S))
            self._comp(lay, box, clip)
        if outline and width:
            ImageDraw.Draw(self.img).line(P + [P[0]], fill=outline, width=max(1, int(width * self.S)), joint="curve")

    def stroke(self, pts, color, width, smooth=True, n=10, alpha=255, clip=None, taper=False, blur=0):
        """Trazo (línea) suave; taper=True adelgaza los extremos."""
        P = self.pts(catmull(pts, False, n) if smooth and len(pts) > 2 else pts)
        box = self._box(P, width * self.S + int(3 * blur * self.S) + 4)
        if box[2] <= box[0] or box[3] <= box[1]:
            return
        P = [(x - box[0], y - box[1]) for x, y in P]
        lay = Image.new("RGBA", (box[2] - box[0], box[3] - box[1]), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        col = tuple(color[:3]) + (alpha,)
        if not taper:
            d.line(P, fill=col, width=max(1, int(width * self.S)), joint="curve")
            r = width * self.S / 2
            for q in (P[0], P[-1]):
                d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=col)
        else:
            N = len(P)
            for i in range(N - 1):
                u = i / max(1, N - 2)
                w = width * self.S * math.sin(math.pi * min(max(u, 0.0), 1.0)) ** 0.6
                w = max(w, 1)
                d.line([P[i], P[i + 1]], fill=col, width=int(w))
                r = w / 2
                d.ellipse([P[i + 1][0] - r, P[i + 1][1] - r, P[i + 1][0] + r, P[i + 1][1] + r], fill=col)
        if blur:
            lay = lay.filter(ImageFilter.GaussianBlur(blur * self.S))
        self._comp(lay, box, clip)

    def ellipse(self, c, rx, ry, color, alpha=255, clip=None, blur=0, outline=None, width=0):
        x, y = self.T(c)
        P = [(x - rx * self.S, y - ry * self.S), (x + rx * self.S, y + ry * self.S)]
        box = self._box(P, int(3 * blur * self.S) + 4 + width * self.S)
        if box[2] <= box[0] or box[3] <= box[1]:
            return
        lay = Image.new("RGBA", (box[2] - box[0], box[3] - box[1]), (0, 0, 0, 0))
        ImageDraw.Draw(lay).ellipse([P[0][0] - box[0], P[0][1] - box[1], P[1][0] - box[0], P[1][1] - box[1]],
                                    fill=tuple(color[:3]) + (alpha,), outline=outline,
                                    width=max(1, int(width * self.S)) if outline else 0)
        if blur:
            lay = lay.filter(ImageFilter.GaussianBlur(blur * self.S))
        self._comp(lay, box, clip)

    def gradient(self, clip, top_col, bot_col, y0, y1, alpha=255):
        """Degradado vertical (coordenadas de diseño y0->y1) recortado por `clip`."""
        h = self.size[1]
        g = Image.new("RGBA", (1, h))
        Y0, Y1 = self.T((0, y0))[1], self.T((0, y1))[1]
        for yy in range(h):
            u = min(max((yy - Y0) / max(1, (Y1 - Y0)), 0), 1)
            c = tuple(int(top_col[i] + (bot_col[i] - top_col[i]) * u) for i in range(3))
            g.putpixel((0, yy), c + (alpha,))
        g = g.resize(self.size)
        g.putalpha(ImageChops.multiply(g.getchannel("A"), clip))
        self.img.alpha_composite(g)

    def outline_of(self, mask, color, width):
        """Contorno exterior de una máscara (para el trazo café del estilo)."""
        w = max(1, int(width * self.S))
        bb = mask.getbbox()
        if not bb:
            return
        box = (max(0, bb[0] - w - 2), max(0, bb[1] - w - 2), min(self.size[0], bb[2] + w + 2), min(self.size[1], bb[3] + w + 2))
        m = mask.crop(box)
        ring = ImageChops.subtract(m.filter(ImageFilter.MaxFilter(2 * (w // 2) + 1)), m)
        lay = Image.new("RGBA", m.size, tuple(color[:3]) + (0,))
        lay.putalpha(ring)
        self.img.alpha_composite(lay, box[:2])

    def edge_over(self, front, back, color, width, alpha=255, blur=0):
        """Línea de contorno interno: borde de la máscara `front` donde se encima sobre `back`."""
        w = max(1, int(width * self.S))
        bb = front.getbbox()
        if not bb:
            return
        box = (max(0, bb[0] - w - 8), max(0, bb[1] - w - 8), min(self.size[0], bb[2] + w + 8), min(self.size[1], bb[3] + w + 8))
        f = front.crop(box)
        ring = ImageChops.subtract(f.filter(ImageFilter.MaxFilter(2 * (w // 2) + 1)), f)
        ring = ImageChops.multiply(ring, back.crop(box))
        if blur:
            ring = ring.filter(ImageFilter.GaussianBlur(blur * self.S))
        if alpha < 255:
            ring = ring.point(lambda v: v * alpha // 255)
        lay = Image.new("RGBA", f.size, tuple(color[:3]) + (0,))
        lay.putalpha(ring)
        self.img.alpha_composite(lay, box[:2])

    def result(self, scale=1.0):
        """Imagen final reducida a escala `scale` de diseño."""
        w = int(self.size[0] / self.S * scale)
        h = int(self.size[1] / self.S * scale)
        return self.img.resize((w, h), Image.LANCZOS)
