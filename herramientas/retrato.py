"""Retrato del personaje para foto de perfil (1080x1080): doble bíceps dentro de un aro lima.

Uso: python3 herramientas/retrato.py perfil_personaje.png
"""
import sys
from PIL import Image, ImageDraw, ImageFilter

import personaje as P

S = 1080
ACC = (200, 255, 61)


def retrato(path):
    bg = Image.new("RGB", (S, S), (13, 15, 18))
    glow = Image.new("L", (S, S), 0)
    ImageDraw.Draw(glow).ellipse([140, 120, 940, 980], fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(150))
    bg = Image.composite(Image.new("RGB", (S, S), (62, 84, 28)), bg, glow.point(lambda v: int(v * 0.75)))
    fig = bg.copy()
    P.paste_host(fig, 0.5, (540, 190), 0.84, pose="flex", expr="smile")
    m = Image.new("L", (S * 4, S * 4), 0)
    ImageDraw.Draw(m).ellipse([4 * 34, 4 * 34, 4 * (S - 34), 4 * (S - 34)], fill=255)
    m = m.resize((S, S), Image.LANCZOS)
    out = Image.composite(fig, bg, m)
    ring = Image.new("RGBA", (S * 4, S * 4), (0, 0, 0, 0))
    ImageDraw.Draw(ring).ellipse([4 * 30, 4 * 30, 4 * (S - 30), 4 * (S - 30)], outline=ACC + (255,), width=4 * 14)
    ring = ring.resize((S, S), Image.LANCZOS)
    out.paste(ring, (0, 0), ring)
    out.save(path)


if __name__ == "__main__":
    retrato(sys.argv[1] if len(sys.argv) > 1 else "perfil_personaje.png")
