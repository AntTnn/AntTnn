"""Shared pixel-art helpers: palette, dithering, fonts and the crew."""
import math
import numpy as np
from PIL import Image, ImageDraw

N, MS = 96, 80            # frames in the loop, milliseconds per frame
TAU = math.tau
B4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16


def rgb(h):
    return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))


C = {k: rgb(v) for k, v in dict(
    void="#070b1c", ink="#0a1024", hull0="#28304d", hull1="#4b5878", hull2="#7f90ab", hull3="#b9c7d6", hull4="#eaf2f4",
    teal0="#1c5870", teal1="#3795ad", teal="#58bfd3", teal3="#a5ebf0", white="#ffffff",
    red="#d9434e", orange="#f27a3d", amber="#ffb648", cream="#ffe9a8", green0="#1d5a48", green="#3fae62", lime="#a6e05a",
    pink="#f0609e", plum="#4a2a5e", plum1="#7d3f7e", wood0="#5a3440", wood="#93564a", wood1="#c98a5e",
    room0="#1a2140", room1="#262f55", room2="#35416d", room3="#48578a").items()}


def ramp(v, colours):
    """Pick colours for a 0..1 field with ordered dithering."""
    h, w = v.shape
    t = np.tile(B4, (h // 4 + 1, w // 4 + 1))[:h, :w]
    i = np.clip(np.floor(np.clip(v, 0, 1) * (len(colours) - 1) + t), 0, len(colours) - 1).astype(int)
    return np.array(colours, np.uint8)[i]


FONT = {
    "A": "01110 11011 11011 11111 11011 11011 11011", "N": "11001 11101 11101 11111 10111 10111 10011",
    "T": "11111 11111 00100 01110 01110 01110 01110", "H": "11011 11011 11011 11111 11011 11011 11011",
    "O": "01110 11011 11011 11011 11011 11011 01110", "Y": "11011 11011 11011 01110 00100 01110 01110",
    "2": "01110 10001 00001 00110 01000 10000 11111", "x": "00000 00000 10001 01010 00100 01010 10001",
    "d": "00001 00001 01101 10011 10001 10011 01101", "=": "00000 00000 11111 00000 11111 00000 00000",
    "+": "00000 00100 00100 11111 00100 00100 00000", "c": "00000 00000 01110 10001 10000 10001 01110",
    "S": "00110 01001 01000 01000 01000 01000 01000 01000 10010 01100", "^": "110 001 010 111",
}
TINY = {
    "S": "011 010 010 010 110", "2": "110 001 010 100 111", "x": "000 101 010 101 000", "d": "001 001 011 101 011",
    "=": "000 111 000 111 000", "+": "000 010 111 010 000", "c": "000 011 100 100 011", "^": "11 01 11", " ": "0",
}


def text(dr, s, x, y, col, k=1, font=FONT, gap=1):
    for ch in s:
        rows = font[ch].split() if ch in font else ["00"]
        oy = -k if ch == "S" and font is FONT else 0
        for j, r in enumerate(rows):
            for i, b in enumerate(r):
                if b == "1":
                    dr.rectangle((x+i*k, y+oy+j*k, x+i*k+k-1, y+oy+j*k+k-1), fill=col)
        x += (len(rows[0]) + gap) * k
    return x


def crew(dr, x, y, c=3, look=0, blink=False, step=0, suit=None, arm=0):
    """The avatar creature. x, y is its top-left corner; it is 5c wide and tall."""
    lo, mid, hi = suit or (C["teal1"], C["teal"], C["teal3"])
    def r(a, b, w, h, f):
        dr.rectangle((x+a, y+b, x+a+w-1, y+b+h-1), fill=f)
    r(-1, -1, 5*c+2, c+2, C["ink"]); r(c-1, 0, 3*c+2, 5*c+1, C["ink"]); r(-1, 3*c-1-arm, 5*c+2, c+2, C["ink"])
    r(0, 0, 5*c, c, mid); r(0, 0, 5*c, 1, hi)
    r(c, c, 3*c, 3*c, mid); r(c, c, 1, 3*c, hi); r(4*c-1, c, 1, 3*c, lo)
    r(0, 3*c-arm, c, c, mid); r(4*c, 3*c-arm, c, c, lo); r(0, 3*c-arm, c, 1, hi)
    r(c, 4*c, 3*c, c, lo)
    if step:
        r(c if step > 0 else 3*c, 5*c-1, c, 1, C["ink"])
    r(2*c, 4*c+1, max(1, c-2), c-1, C["ink"])
    if blink:
        r(2*c, c + c//2, c, 1, lo)
    else:
        r(2*c, c, c, c, C["white"])
        if c > 2:
            r(2*c + 1 + look, c+1, max(1, c-2), max(1, c-2), C["ink"])


def wave(f, n=1, p=0.0):
    return math.sin(TAU * (n * f / N + p))


def save(frames, name, still, k=3):
    big = [Image.fromarray(np.asarray(f).repeat(k, 0).repeat(k, 1)) for f in frames]
    big[0].save(f"{name}.webp", save_all=True, append_images=big[1:], duration=MS, loop=0, lossless=True, quality=40, method=2, minimize_size=False)
    big[still].save(f"{name}-still.png", optimize=True)
