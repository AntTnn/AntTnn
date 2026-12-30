"""The two smaller scenes. Run: python panels.py"""
import math
import random
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from pix import *

W, H = 426, 120
FLOOR = 106
YY, XX = np.mgrid[0:H, 0:W].astype(float)


def room(lights, hues):
    v = np.zeros((H, W))
    for x, s in lights: v = np.maximum(v, 1 - np.hypot((XX-x)/s, (YY-4)/105))
    a = ramp(np.clip(v, 0, 1), [rgb(h) for h in hues])
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    for x in range(0, W, 38): d.line((x, 6, x, FLOOR), fill=rgb(hues[0]))
    d.line((0, 84, W, 84), fill=rgb(hues[0]))
    d.rectangle((0, 0, W, 6), fill=C["hull1"]); d.line((0, 6, W, 6), fill=C["ink"]); d.line((0, 1, W, 1), fill=C["hull3"])
    d.rectangle((0, FLOOR, W, H), fill=C["hull1"]); d.line((0, FLOOR, W, FLOOR), fill=C["hull4"]); d.line((0, FLOOR+1, W, FLOOR+1), fill=C["hull2"])
    for x in range(0, W, 14): d.line((x, FLOOR+3, x-5, H), fill=C["hull0"])
    for x in range(6, W, 19): d.point((x, 4), fill=C["ink"])
    for x, s in lights: d.rectangle((x-16, 5, x+16, 7), fill=C["cream"])
    return im


def frame_box(d, x0, y0, x1, y1, fill):
    d.rectangle((x0-3, y0-3, x1+3, y1+3), fill=C["ink"]); d.rectangle((x0-2, y0-2, x1+2, y1+2), fill=C["hull2"])
    d.line((x0-2, y0-2, x1+2, y0-2), fill=C["hull4"]); d.rectangle((x0, y0, x1, y1), fill=fill)


# ---------- workshop: a sea world on the left tank, code in the middle, slimes on the right ----------
SX, SY, SW, SH = 12, 16, 150, 74
SKY = ramp(np.clip((YY[:SH, :SW])/58, 0, 1), [rgb(x) for x in ("#121a3f", "#25306a", "#5a4a8a", "#b0688f", "#f2a07c", "#ffd9a0")])
SHOP = room([(80, 120), (222, 90), (350, 110)], ("#1a1a36", "#2a2548", "#443257", "#6b4562"))
CODE = random.Random(5)
LINES = [[(CODE.choice(["pink", "teal", "lime", "amber", "hull3"]), CODE.randint(3, 10)) for _ in range(CODE.randint(1, 4))] + [CODE.choice([0, 0, 4, 4, 8])] for _ in range(24)]


def sea(f):
    im = Image.fromarray(SKY.copy()); d = ImageDraw.Draw(im); t = f/N
    d.ellipse((100, 8, 122, 30), fill=C["cream"]); d.ellipse((104, 13, 108, 17), fill=rgb("#f2c98a")); d.ellipse((112, 19, 118, 25), fill=rgb("#f2c98a"))
    for k, (base, amp, c) in enumerate(((44, 16, "#5b4f8c"), (49, 11, "#3a3a72"))):
        for x in range(SW):
            y = base - amp*abs(math.sin(x*.041*(1+k*.5)+k*2)) - 2*math.sin(x*.3+k)
            d.line((x, y, x, 52), fill=rgb(c))
            if k == 0 and y < 35: d.line((x, y, x, y+2+x % 3), fill=C["hull4"])
    d.rectangle((0, 50, SW, SH), fill=rgb("#1d4f78"))
    for r in range(8):                                # swell
        for x in range(0, SW, 1):
            if math.sin(TAU*(x/SW*(3+r) + t*(1+r % 3)*(1 if r % 2 else -1)) + r*1.7) > .72 - r*.02: d.point((x, 51+r*3), fill=C["teal3"] if r < 2 else C["teal1"])
    for r in range(8): w = 7+3*math.sin(TAU*3*t+r); d.line((111-w, 52+r*2, 111+w, 52+r*2), fill=C["cream"] if r % 2 else C["amber"])
    b = round(1.5*wave(f, 2)); x = 30
    d.polygon([(x-5, 55+b), (x+40, 55+b), (x+33, 62+b), (x+2, 62+b)], fill=C["wood"], outline=C["ink"]); d.line((x-3, 56+b, x+38, 56+b), fill=C["wood1"])
    d.line((x+2, 55+b, x+2, 40+b), fill=C["wood0"]); d.rectangle((x, 37+b, x+4, 42+b), fill=C["amber"] if f//5 % 3 else C["cream"], outline=C["ink"])
    pull = 48 <= f < 66; crew(d, x+12, 41+b, 3, look=1, blink=f in (20, 21), arm=3 if pull else 0)
    tip = (x+45, 33+b - (4 if pull else 0)); d.line((x+27, 48+b, *tip), fill=C["cream"])
    if f < 48: d.line((*tip, 86, 56), fill=C["hull3"]); d.rectangle((85, 56+(f//4 % 2 if f > 34 else 0), 87, 58), fill=C["red"])
    elif f < 72:
        u = (f-48)/24; fx, fy = 86-34*u, 60-95*u*(1-u) - 6*u; d.line((*tip, fx, fy), fill=C["hull3"])
        d.ellipse((fx-6, fy-3, fx+5, fy+3), fill=C["orange"], outline=C["ink"]); s = f//2 % 2*2; d.polygon([(fx+5, fy), (fx+10, fy-4+s), (fx+10, fy+4-s)], fill=C["amber"]); d.point((fx-3, fy-1), fill=C["white"])
        if u < .4:
            for k in range(8): d.point((86+(k-3.5)*u*12, 56-22*u*(1-u*2.2)-k % 3*2), fill=C["white"])
    for k in range(3): x = (k*61 + SW*t) % (SW+30) - 15; y = 12+k*7; w = 2 if (f//5+k) % 2 else 0; d.line((x-3, y-w, x, y), fill=C["ink"]); d.line((x, y, x+3, y-w), fill=C["ink"])
    return im


def slime(d, x, y, r, sq, col, look=0, blink=False):
    lo, mid, hi = col; w, h = r*(1+.28*sq), r*(1.45-.5*sq)
    y -= h*.4
    d.ellipse((x-w-1, y-h-1, x+w+1, y+h*.45), fill=C["ink"]); d.rectangle((x-w-1, y-h*.3, x+w+1, y+1), fill=C["ink"])
    d.ellipse((x-w, y-h, x+w, y+h*.4), fill=mid); d.rectangle((x-w, y-h*.3, x+w, y), fill=mid); d.rectangle((x-w, y-2, x+w, y), fill=lo)
    d.line((x-w*.5, y-h*.75, x-w*.1, y-h*.86), fill=hi); d.point((x-w*.65, y-h*.5), fill=hi)
    for s in (-1, 1):
        ex = x+s*r*.4+look
        if blink: d.line((ex-1, y-h*.4, ex+1, y-h*.4), fill=C["ink"])
        else: d.rectangle((ex-1, y-h*.5, ex, y-h*.5+2), fill=C["ink"])


def workshop(f):
    im = SHOP.copy(); d = ImageDraw.Draw(im); t = f/N
    frame_box(d, SX, SY, SX+SW-1, SY+SH-1, C["ink"]); im.paste(sea(f), (SX, SY))
    d.rectangle((SX-4, 93, SX+SW+3, 105), fill=C["hull0"], outline=C["ink"]); d.line((SX-3, 94, SX+SW+2, 94), fill=C["hull3"])
    for k in range(16): d.rectangle((SX+4+k*9, 98, SX+7+k*9, 100), fill=[C["lime"], C["amber"], C["pink"]][k % 3] if (f//4+k*5) % 7 < 4 else C["ink"])
    # desk, two monitors, developer
    frame_box(d, 178, 22, 238, 66, rgb("#0c1430"))
    for r in range(11):
        ln = LINES[(r + f//4) % 24]; x = 183+ln[-1]; last = r == 10
        d.point((180, 25+r*4), fill=C["hull1"])
        for c, w in ln[:-1]:
            if x+w > 236: break
            d.line((x, 25+r*4, x+(w if not last else w*(f % 4)//3), 25+r*4), fill=C[c]); x += w+2
    if f//4 % 2: d.rectangle((228, 64, 230, 65), fill=C["white"])
    frame_box(d, 246, 34, 278, 66, rgb("#0c1430"))   # turning model
    p = [(math.cos(TAU*(t+k/4)+q)*10, z) for z in (-8, 8) for k in range(4) for q in (0,)]
    P = [(262+x, 50+z+3*math.sin(TAU*(t+(i % 4)/4))) for i, (x, z) in enumerate(p)]
    for i in range(4): d.line((*P[i], *P[(i+1) % 4]), fill=C["teal"]); d.line((*P[i+4], *P[(i+1) % 4+4]), fill=C["teal"]); d.line((*P[i], *P[i+4]), fill=C["teal3"])
    for q in P: d.point(q, fill=C["white"])
    d.rectangle((205, 69, 211, 78), fill=C["hull1"]); d.rectangle((259, 69, 265, 78), fill=C["hull1"])
    d.rectangle((172, 78, 284, 82), fill=C["wood1"], outline=C["ink"])
    for x in (176, 276): d.rectangle((x, 83, x+4, 105), fill=C["wood"], outline=C["ink"])
    d.rectangle((186, 75, 200, 77), fill=C["hull3"]); d.rectangle((275, 72, 279, 77), fill=C["red"], outline=C["ink"])
    for k in range(2): q = (t*4+k/2) % 1; d.point((277+wave(f, 4, k*.4+q), 70-q*10), fill=C["hull3"])
    d.rectangle((214, 88, 236, 105), fill=C["orange"], outline=C["ink"]); d.rectangle((222, 102, 228, 105), fill=C["hull1"])
    crew(d, 215, 76-(f % 48 < 3), 4, look=-1 if f < 60 else 1, blink=f in (33, 34, 80), arm=3 if f//2 % 2 else 1)
    # slime pen
    d.rectangle((296, 22, 416, 105), fill=C["ink"]); d.rectangle((298, 24, 414, 105), fill=rgb("#1c3b46"))
    for y in range(26, 100, 4):
        for x in range(299+(y//4 % 2)*3, 414, 6): d.point((x, y), fill=rgb("#27545a"))
    d.rectangle((298, 98, 414, 105), fill=C["green0"]); d.line((298, 98, 414, 98), fill=C["green"])
    for x in range(300, 414, 5): d.line((x, 98, x+wave(f, 2, x*.01), 95-x % 3), fill=C["lime"] if x % 2 else C["green"])
    d.rectangle((298, 60, 330, 63), fill=C["wood1"], outline=C["ink"]); d.rectangle((384, 48, 414, 51), fill=C["wood1"], outline=C["ink"])
    G = (rgb("#2b8a4e"), rgb("#5fd06a"), rgb("#d3ffb0")); PK = (rgb("#a63c74"), C["pink"], rgb("#ffc4dc")); BL = (C["teal0"], C["teal"], C["white"]); GO = (rgb("#b86a1e"), C["amber"], C["cream"])
    def hop(n, ph): u = (t*n+ph) % 1; a = max(0, math.sin(math.pi*min(1, u/.6))); return a, (.9 if u > .6 and u < .72 else -.35*a)
    a, s = hop(6, 0); slime(d, 326, 104-a*20, 11, s, G, 1, f in (50, 51))
    a, s = hop(4, .4); slime(d, 392, 104-a*32, 13, s, PK, -1, f in (14, 15))
    a, s = hop(8, .7); slime(d, 312, 60-a*9, 6, s, GO)
    a, s = hop(4, .15); slime(d, 401, 48-a*10, 7, s, BL, -1)
    a, s = hop(6, .5); slime(d, 358, 104-a*14, 7, s, GO, 0)
    crew(d, 351, 104-a*14-7*(1.45-.5*s)*1.4-10, 2, look=0, arm=2)
    for k in range(7): q = (t*2+k/7) % 1; d.rectangle((302+k*17+2*wave(f, 2, k*.2), 96-q*66, 303+k*17+2*wave(f, 2, k*.2), 97-q*66), fill=C["lime"] if k % 2 else C["teal3"])
    for x in range(298, 415, 29): d.line((x, 24, x, 105), fill=C["hull2"])
    d.line((300, 28, 312, 28), fill=C["white"]); d.line((300, 30, 306, 30), fill=C["white"])
    return im


# ---------- lab: handwriting board and a neural network ----------
LAB = room([(120, 160), (330, 130)], ("#101c3a", "#16294c", "#1f3f63", "#2f6079"))
LAYERS = [(278, 4), (312, 6), (346, 6), (380, 4), (408, 2)]
NODES = [[(x, 20+(i+.5)*66/n) for i in range(n)] for x, n in LAYERS]


def lab(f):
    im = LAB.copy(); d = ImageDraw.Draw(im); t = f/N
    frame_box(d, 14, 18, 236, 84, rgb("#0f2f45"))
    for x in range(20, 236, 8): d.line((x, 18, x, 84), fill=rgb("#174257"))
    for y in range(24, 84, 8): d.line((14, y, 236, y), fill=rgb("#174257"))
    ink = C["hull4"]; x = text(d, "S", 24, 40, ink, 3); x = text(d, "2x", x+1, 40, ink, 3); x = text(d, "dx", x+6, 40, ink, 3); x = text(d, "=", x+3, 40, ink, 3)+4
    pen = None
    if f < 40:
        text(d, "2", x, 40, ink, 3)
        if f >= 16:
            n = (f-16)*3; pts = [(x-4 + k*.45, 50 + 13*math.sin(k*.5)) for k in range(min(56, n)+1)]
            if len(pts) > 1: d.line(pts, fill=C["red"], width=2)
            pen = pts[-1]
    elif f < 45:
        r = random.Random(f)
        for _ in range(46-(f-40)*9): d.point((x+r.uniform(-6, 20)*(1+(f-40)*.12), 50+r.uniform(-14, 14)), fill=r.choice([C["red"], C["pink"], ink]))
    else:
        q = x
        for i, (ch, k, oy) in enumerate((("x", 3, 0), ("^", 2, -5), ("+", 3, 0), ("c", 3, 0))):
            on = 48+i*5
            if f >= on:
                nx = text(d, ch, q, 40+oy, C["cream"] if f < on+3 else C["teal3"], k); pen = (nx, 52) if f < on+5 else pen
            q += {"x": 17, "^": 9, "+": 17, "c": 0}[ch]
    if f > 68:
        w = min(204, (f-68)*14); d.rectangle((22, 74, 22+w, 76), fill=C["lime"])
        for k in range(12):
            u = (f-68)/28; a = k*TAU/12; d.point((x+30+math.cos(a)*52*u, 49+math.sin(a)*22*u), fill=[C["amber"], C["pink"], C["teal3"]][k % 3])
    d.rectangle((10, 90, 240, 93), fill=C["wood1"], outline=C["ink"])
    for k, c in enumerate(("red", "teal", "amber", "green", "pink", "hull3", "orange")): d.rectangle((16+k*5, 97+k % 3, 19+k*5, 105), fill=C[c], outline=C["ink"])
    d.rectangle((60, 98, 84, 105), fill=C["wood"], outline=C["ink"]); d.line((62, 101, 82, 101), fill=C["wood1"])
    # writer hovers on a small platform and follows the pen
    tx, ty = pen if pen else (x+30, 60)
    keys = [(0, x+36, 62), (16, x+12, 62), (38, x+36, 62), (48, x+24, 62), (66, min(212, x+60), 62), (96, x+36, 62)]
    for (a, xa, ya), (b, xb, yb) in zip(keys, keys[1:]):
        if a <= f < b: u = (f-a)/(b-a); u = u*u*(3-2*u); hx = xa+(xb-xa)*u
    hx = min(hx, 212); hy = 63+1.5*wave(f, 4)
    if pen: d.line((hx+2, hy+9, tx, ty+2), fill=C["amber"], width=2); d.rectangle((tx-1, ty+1, tx, ty+2), fill=C["white"])
    crew(d, int(hx), int(hy), 3, look=-1, blink=f in (70, 71, 88), arm=2 if pen else (4 if f > 68 and f//3 % 2 else 0))
    d.rectangle((hx-2, hy+17, hx+17, hy+19), fill=C["orange"], outline=C["ink"])
    for k in range(3): q = (t*12+k/3) % 1; d.point((hx+3+k*4, hy+21+q*6), fill=C["amber"])
    # neural network
    frame_box(d, 262, 16, 418, 88, rgb("#0c1230"))
    for a, b in zip(NODES, NODES[1:]):
        for i, p in enumerate(a):
            for j, q in enumerate(b): d.line((*p, *q), fill=rgb("#33306a") if (i*3+j*5) % 4 else rgb("#6a3b80"))
    phase = (t*3) % 1 * 5                            # three forward passes a loop
    r = random.Random(int(t*3)+1)
    for L in range(4):
        u = phase - L
        if 0 <= u < 1:
            for _ in range(13):
                p, q = r.choice(NODES[L]), r.choice(NODES[L+1]); x0, y0 = p[0]+(q[0]-p[0])*u, p[1]+(q[1]-p[1])*u
                d.line((p[0]+(q[0]-p[0])*max(0, u-.25), p[1]+(q[1]-p[1])*max(0, u-.25), x0, y0), fill=C["pink"]); d.rectangle((x0-1, y0-1, x0, y0), fill=C["cream"])
        else:
            for _ in range(26): r.random()
    for L, ns in enumerate(NODES):
        hot = abs(phase - L) < .45
        for i, (nx, ny) in enumerate(ns):
            on = hot and (i*7+L*3+int(t*3)*5) % 3; win = L == 4 and phase > 4 and i == int(t*3) % 2
            d.ellipse((nx-4, ny-4, nx+4, ny+4), fill=C["ink"], outline=C["cream"] if on or win else C["teal"])
            d.ellipse((nx-2, ny-2, nx+2, ny+2), fill=C["lime"] if win else C["amber"] if on else C["teal0"])
    d.rectangle((262, 92, 418, 105), fill=C["hull0"], outline=C["ink"]); d.line((263, 93, 417, 93), fill=C["hull3"])
    loss = [(330+k*2, 96+7*(1-math.exp(-k*.12)) - (k*7 % 3)*.5) for k in range(int(4+38*t))]
    d.rectangle((328, 95, 414, 104), fill=C["ink"]); d.line(loss, fill=C["lime"])
    for k in range(8): d.rectangle((300+k % 4*6, 96+k//4*4, 302+k % 4*6, 97+k//4*4), fill=[C["red"], C["amber"], C["lime"], C["teal3"]][(k+f//5) % 4])
    crew(d, 274, 90, 3, look=1, blink=f in (44, 45), suit=(rgb("#a63c5c"), C["pink"], rgb("#ffb3c8")), arm=2 if f//3 % 3 == 0 else 0)
    sx = 244+3*wave(f, 1); d.rectangle((sx, 97, sx+9, 103), fill=C["hull3"], outline=C["ink"]); d.rectangle((sx+2, 99, sx+4, 100), fill=C["red"] if f//8 % 2 else C["wood0"]); d.line((sx+1, 104, sx+8, 104), fill=C["ink"])
    return im


SCENES = dict(workshop=(workshop, 60), lab=(lab, 66))
if __name__ == "__main__":
    for name in sys.argv[1:] or SCENES:
        fn, still = SCENES[name]
        save([fn(f) for f in range(N)], str(Path(__file__).parent / "assets" / name), still)
