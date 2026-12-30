"""The banner: a cutaway spaceship. Run: python ship.py"""
import math
import random
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from pix import *

W, H = 426, 240
rng = random.Random(11)
YY, XX = np.mgrid[0:H, 0:W].astype(float)
CY = 134


# ---------- space ----------
def noise(seed, scale, terms=16):
    g = np.random.default_rng(seed); v = np.zeros((H, W))
    for _ in range(terms):
        a, q = g.uniform(0, TAU), g.uniform(.4, 2.2) / scale
        v += np.sin((XX*np.cos(a) + YY*np.sin(a)) * q + g.uniform(0, TAU)) / (q*scale + .4)
    return (v - v.min()) / (v.max() - v.min())


cloud = np.clip(noise(4, 42) * .75 + noise(9, 15) * .25 - np.abs(YY - 60 - XX*.22) / 260 - .16, 0, 1) * 1.7
SPACE = ramp(cloud, [rgb(x) for x in ("#070b1c", "#0b1229", "#121a3a", "#1d2350", "#332a62", "#573374", "#8a4380")])
FAR = [(rng.randrange(W), rng.randrange(H), rng.random(), rng.choice([1, 2, 3])) for _ in range(170)]
MID = [(rng.randrange(W), rng.randrange(H)) for _ in range(34)]
FAST = [(rng.randrange(W), rng.randrange(H), rng.randrange(5, 15)) for _ in range(13)]

PX, PY, PR = 356, 52, 46
nx, ny = (XX-PX)/PR, (YY-PY)/PR
DISC = nx**2 + ny**2 <= 1
nz = np.sqrt(np.clip(1 - nx**2 - ny**2, 0, 1))
tilt = .38
lat = ny*math.cos(tilt) - nx*math.sin(tilt)
lon = np.arctan2(nx*math.cos(tilt) + ny*math.sin(tilt), nz)
LIGHT = np.clip(-nx*.62 - ny*.42 + nz*.55, 0, 1)
PLANET = [rgb(x) for x in ("#1d1238", "#43204f", "#7c2f59", "#b84b57", "#e6764f", "#f9ab62", "#ffdf9b")]
rx = (XX-PX)*math.cos(tilt) + (YY-PY)*math.sin(tilt)
ry = -(XX-PX)*math.sin(tilt) + (YY-PY)*math.cos(tilt)
RR = np.hypot(rx, ry/.2) / PR
RING = (RR > 1.32) & (RR < 1.95) & ~((RR > 1.6) & (RR < 1.67))
RINGCOL = ramp(np.clip(.45 + .4*np.sin(RR*31) - (nx > .1)*.25, 0, 1), [rgb(x) for x in ("#5b3560", "#9a5a72", "#d8957f", "#ffd9a6")])


def space(f):
    a = SPACE.copy(); t = f / N
    for x, y, p, n in FAR:
        b = .5 + .5*math.sin(TAU*(n*t + p))
        a[y, x] = C["hull3"] if b > .75 else C["hull1"] if b > .25 else C["room2"]
    bands = np.sin(lat*13 + .9*np.sin(3*(lon + TAU/3*t) + lat*5) + .4*np.sin(6*(lon + TAU/3*t) - lat*9))
    spot = np.exp(-(((lat-.32)/.13)**2 + (((lon + 1.6 + TAU/3*0 - 3.2*((t*1) % 1)))/.36)**2))
    pl = ramp(np.clip(LIGHT*.86 + bands*.13 - spot*.22, 0, 1), PLANET)
    back, front = RING & (ry < 0), RING & (ry >= 0)
    a[back] = RINGCOL[back]; a[DISC] = pl[DISC]; a[front] = RINGCOL[front]
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    # moon going around the planet
    m = TAU*t; mx, my = PX - 74*math.cos(m), PY + 30 + 12*math.sin(m)
    if math.sin(m) > -.2:
        d.ellipse((mx-5, my-5, mx+5, my+5), fill=C["hull1"]); d.ellipse((mx-5, my-5, mx+2, my+3), fill=C["hull3"]); d.point((mx-2, my-1), fill=C["hull1"])
    for x, y in MID:
        x = (x - 213*t) % 213
        for q in (x, x+213):
            d.point((q, y), fill=C["hull3"])
    for i, (x, y, l) in enumerate(FAST):
        x = (x - W*2*t) % (W+20)*1.0
        d.line((x, y, x+l, y), fill=C["teal1"] if i % 3 else C["hull2"]); d.point((x, y), fill=C["white"])
    # a freighter far behind
    x = int((t*1.0) * (W+70)) - 40; y = 24
    d.rectangle((x, y, x+20, y+3), fill=C["room3"]); d.rectangle((x+3, y-2, x+8, y), fill=C["room2"]); d.rectangle((x+16, y-1, x+22, y+2), fill=C["hull1"])
    for q in range(5, 19, 3): d.point((x+q, y+2), fill=C["amber"])
    d.line((x-7-f % 3, y+1, x-1, y+1), fill=C["orange"])
    # tumbling rocks
    for k, (oy, sp, r) in enumerate(((222, 1, 6), (12, 1, 4), (206, 2, 3))):
        x = W+20 - ((t*sp + k*.37) % 1)*(W+40); a0 = TAU*t*2 + k
        p = [(x + r*(1+.28*math.sin(j*2.3+k))*math.cos(a0+j*TAU/7), oy + r*(1+.28*math.sin(j*2.3+k))*math.sin(a0+j*TAU/7)) for j in range(7)]
        d.polygon(p, fill=C["wood0"], outline=C["ink"]); d.line((p[4], p[5]), fill=C["wood1"])
    return im


# ---------- hull ----------
def half(x):
    if x > 300: return 58*math.sqrt(max(0, 1 - ((x-300)/98)**2))
    if x < 104: return 58 - (104-x)*.42
    return 58


HALF = np.array([half(x) if 66 <= x <= 398 else 0 for x in range(W)])
HULL = np.abs(YY-CY) <= HALF[None, :]
HULL &= (XX >= 66) & (XX < 398)
def shrink(m, n):
    for _ in range(n):
        m = m & np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)
    return m
INNER = shrink(HULL, 7)
UP, UPB, LO, LOB = 83, 125, 131, 177
ROOMS = dict(bunk=(92, UP, 150, UPB), study=(155, UP, 249, UPB), bridge=(254, UP, 392, UPB),
             engine=(84, LO, 160, LOB), cargo=(165, LO, 251, LOB), garden=(256, LO, 392, LOB))


def base():
    v = np.clip(1.02 - (YY - (CY-58)) / 128, 0, 1)
    a = np.zeros((H, W, 4), np.uint8)
    a[..., :3] = ramp(v, [C["hull0"], C["hull1"], C["hull2"], C["hull3"], C["hull4"]]); a[..., 3] = HULL*255
    im = Image.fromarray(a, "RGBA"); d = ImageDraw.Draw(im)
    r = random.Random(3)
    for x in range(78, 390, 17):                      # plating and rivets
        top, bot = CY-half(x), CY+half(x)
        d.line((x, top, x, top+7), fill=C["hull2"]); d.line((x, bot-12, x, bot), fill=C["hull0"])
        for q in (3, 13): d.point((x+q, bot-3), fill=C["hull3"])
    d.rectangle((100, 185, 318, 187), fill=C["orange"]); d.line((100, 185, 318, 185), fill=C["amber"])
    for x in range(122, 300, 34):                     # vents
        d.rectangle((x, 180, x+12, 183), fill=C["hull0"])
        for q in range(0, 13, 3): d.line((x+q, 180, x+q, 183), fill=C["ink"])
    b = np.array(im); edge = HULL & ~shrink(HULL, 1); b[edge] = (*C["ink"], 255)
    lit = shrink(HULL, 1) & ~shrink(HULL, 2) & (YY < CY-20); b[lit] = (*C["white"], 255)
    rim = shrink(HULL, 6) & ~INNER & (YY < 184); 
    im = Image.fromarray(b, "RGBA")
    for n, (x0, y0, x1, y1) in ROOMS.items():
        m = INNER & (XX >= x0) & (XX <= x1) & (YY >= y0) & (YY <= y1)
        hue = dict(bunk=("#30213f", "#4c2f4f", "#6f4358", "#96604f"), study=("#152544", "#1c3558", "#27496e", "#34638a"),
                   bridge=("#141b38", "#1e2a50", "#2a3b68", "#3c5284"), engine=("#1d1733", "#382044", "#5d2b50", "#85394f"),
                   cargo=("#23263c", "#343a55", "#4a5271", "#636d8b"), garden=("#122f3a", "#19483f", "#256447", "#3b8450"))[n]
        glow = 1 - np.hypot((XX-(x0+min(x1, 370))/2)/((x1-x0)*.72), (YY-y0)/52)
        b = np.array(im); col = ramp(np.clip(glow, 0, 1), [rgb(h) for h in hue]); b[m, :3] = col[m]
        for g in range(1, 7):                         # wall panels
            q = x0 + g*19
            mm = m & (XX == q); b[mm, :3] = rgb(hue[0])
        mm = m & (YY == y1-9); b[mm, :3] = rgb(hue[0])
        e = m & ~shrink(m, 1); b[e, :3] = C["ink"]
        fl = m & (YY >= y1-2); b[fl, :3] = C["hull1"]; fl = m & (YY == y1-2); b[fl, :3] = C["hull3"]
        im = Image.fromarray(b, "RGBA")
        d = ImageDraw.Draw(im); cx = (x0+min(x1, 360))//2
        d.rectangle((cx-9, y0+1, cx+9, y0+2), fill=C["cream"])
    return im


BASE = base()
CLIP = Image.fromarray((INNER*255).astype(np.uint8))


# ---------- rooms ----------
def bunk(d, f):
    d.rectangle((97, 108, 131, 111), fill=C["wood"]); d.line((97, 108, 131, 108), fill=C["wood1"])
    for x in (97, 130): d.rectangle((x, 104, x+1, 122), fill=C["wood0"])
    d.rectangle((99, 104, 107, 107), fill=C["hull4"])
    up = 1 if wave(f, 3) > 0 else 0
    crew(d, 101, 93+0, 3, blink=True)
    d.rectangle((108, 101-up, 130, 107), fill=C["red"]); d.line((108, 101-up, 130, 101-up), fill=C["pink"])
    for x in range(111, 130, 6): d.line((x, 103-up, x, 107), fill=C["amber"])
    for k in range(3):                               # snores
        p = (f/N*3 + k/3) % 1; x, y = 117+p*8+wave(f, 3, k/3), 98-p*13; s = 2 + int(p*2)
        d.line((x, y, x+s, y), fill=C["hull4"]); d.line((x+s, y, x, y+s), fill=C["hull4"]); d.line((x, y+s, x+s, y+s), fill=C["hull4"])
    d.rectangle((135, 109, 147, 122), fill=C["wood0"], outline=C["ink"]); d.line((137, 115, 145, 115), fill=C["wood1"])
    d.rectangle((134, 96, 148, 108), fill=C["hull0"], outline=C["ink"]); d.rectangle((135, 98, 147, 107), fill=C["teal0"]); d.line((135, 98, 147, 98), fill=C["teal3"])
    fx = 141 + 4*wave(f, 2); s = 1 if math.cos(TAU*2*f/N) > 0 else -1; d.rectangle((fx-1, 102, fx+1, 103), fill=C["orange"]); d.point((fx-2*s, 102+f//3 % 2), fill=C["amber"])
    for k in range(2): d.point((138+k*6, 107-((f+k*9)//2) % 9), fill=C["white"])
    d.rectangle((134, 86, 146, 93), fill=C["ink"]); d.rectangle((135, 87, 145, 92), fill=C["plum1"]); d.polygon([(136, 92), (140, 88), (144, 92)], fill=C["amber"])
    d.rectangle((99, 118, 108, 122), fill=C["green0"], outline=C["ink"]); d.rectangle((112, 119, 118, 122), fill=C["orange"], outline=C["ink"])


def study(d, f):
    d.rectangle((160, 88, 219, 111), fill=C["ink"]); d.rectangle((161, 89, 218, 110), fill=C["teal0"])
    for x in range(165, 218, 6): d.line((x, 89, x, 110), fill=rgb("#1f6078"))
    for y in range(93, 110, 6): d.line((161, y, 218, y), fill=rgb("#1f6078"))
    d.line((160, 89+(f*2//3) % 22, 219, 89+(f*2//3) % 22), fill=C["teal1"])
    x = text(d, "S2x dx=", 163, 97, C["white"], 1, TINY)
    if f < 34:
        text(d, "2", x+1, 97, C["white"], 1, TINY)
        if f > 20:
            for q in range(min(5, (f-20)//2)): d.line((x-1+q*2, 95 + (q % 2)*8, x+1+q*2, 103 - (q % 2)*8), fill=C["red"])
    else:
        s = ["x", "^", "+", "c"][:max(0, (f-38)//5)]; q = x+1
        for ch in s:
            q = text(d, ch, q, 97-(3 if ch == "^" else 0), C["cream"], 1, TINY)
    if f > 62 and f//4 % 2 == 0: d.rectangle((163, 106, 163+min(52, (f-62)*4), 107), fill=C["lime"])
    d.line((189, 111, 189, 123), fill=C["hull1"]); d.line((180, 122, 198, 122), fill=C["hull2"])
    w = abs(wave(f, 6)) if 10 < f < 62 else 0
    crew(d, 217, 107 - (2 if 62 < f < 74 and f//3 % 2 else 0), 3, look=-1, blink=f in (80, 81), arm=int(4*w))
    d.line((216, 114-4*w, 212, 110-4*w), fill=C["cream"]); d.point((211, 109-4*w), fill=C["white"])
    for j, y in enumerate((92, 101)):                # shelves
        d.line((224, y+7, 246, y+7), fill=C["wood1"])
        for k in range(7):
            h = 4+(k*5+j*3) % 3; col = [C["red"], C["amber"], C["teal"], C["green"], C["hull3"], C["pink"]][(k+j*2) % 6]
            d.rectangle((225+k*3, y+7-h, 226+k*3, y+6), fill=col)
    d.rectangle((235, 113, 247, 122), fill=C["wood"], outline=C["ink"]); d.rectangle((239, 110, 242, 112), fill=C["hull4"])
    for k in range(2):
        p = (f/N*4+k*.5) % 1; d.point((240+wave(f, 4, k*.5+p), 109-p*7), fill=C["hull3"])


def bridge(d, f):
    d.rectangle((330, 80, 394, 126), fill=C["void"])
    r = random.Random(8)
    for k in range(16):                              # stars rushing past the window
        x = 332+(r.randrange(66) - 66*2*f/N*(1+k % 2)) % 66; y = r.randrange(86, 120)
        d.line((x, y, x+2+k % 2*4, y), fill=C["teal3"] if k % 3 else C["white"])
    for x in (330, 352, 373): d.rectangle((x, 80, x+2, 126), fill=C["hull1"]); d.line((x, 80, x, 126), fill=C["hull3"])
    d.line((336, 116, 349, 88), fill=C["room3"]); d.line((339, 116, 352, 88), fill=C["room2"])
    for i, x in enumerate((258, 277)):               # wall screens
        d.rectangle((x, 88, x+16, 101), fill=C["ink"], outline=C["hull1"])
        if i == 0:
            for q in range(14): d.point((x+1+q, 95+4*math.sin(TAU*(q/14*2 - 3*f/N))), fill=C["lime"])
        else:
            for q in range(5):
                h = 5+4*wave(f, 2+q % 3, q*.23); d.rectangle((x+2+q*3, 100-h, x+3+q*3, 100), fill=[C["pink"], C["amber"], C["teal"]][q % 3])
    a = TAU*2*f/N; d.ellipse((297, 86, 313, 102), fill=rgb("#123a3d"), outline=C["teal1"]); d.line((305, 94, 305+7*math.cos(a), 94+7*math.sin(a)), fill=C["lime"])
    d.point((309, 91), fill=C["red"] if f//6 % 2 else C["orange"]); d.point((301, 97), fill=C["cream"])
    d.polygon([(315, 122), (318, 110), (342, 110), (346, 122)], fill=C["hull1"], outline=C["ink"]); d.line((318, 110, 342, 110), fill=C["hull4"])
    for k in range(9):
        d.point((320+k*2.6, 113+(k % 2)*3), fill=[C["red"], C["lime"], C["amber"], C["teal3"]][(k + f//(4+k % 3)) % 4] if (f//5+k) % 4 else C["room1"])
    d.rectangle((290, 103, 293, 120), fill=C["orange"], outline=C["ink"]); d.rectangle((290, 117, 306, 119), fill=C["orange"], outline=C["ink"]); d.rectangle((297, 120, 300, 122), fill=C["hull1"])
    crew(d, 294, 101, 3, look=1, blink=f in (30, 31, 70), arm=0)
    s = 2*wave(f, 2); d.line((317, 110, 313+s, 105), fill=C["hull3"]); d.rectangle((312+s, 103, 314+s, 105), fill=C["red"])
    x = 260 + 20*(.5-.5*math.cos(TAU*f/N)); st = 1 if f//4 % 2 else -1
    crew(d, int(x), 107 - (f//4 % 2), 3, look=1 if f < N/2 else -1, step=st, suit=(rgb("#a63c5c"), C["pink"], rgb("#ffb3c8")))


def engine(d, f):
    cx, cy = 112, 153; p = .5+.5*wave(f, 4)
    d.rectangle((95, 134, 129, 139), fill=C["hull1"], outline=C["ink"]); d.rectangle((95, 168, 129, 174), fill=C["hull1"], outline=C["ink"])
    d.rectangle((99, 139, 125, 168), fill=C["plum"], outline=C["hull2"])
    for r, c in ((11+p*2, C["plum1"]), (8+p*2, C["pink"]), (5+p*2, C["orange"]), (2+p*2, C["cream"])): d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=c)
    for k in range(3):
        a = TAU*(2*f/N+k/3); d.rectangle((cx+11*math.cos(a), cy+5*math.sin(a+k), cx+11*math.cos(a)+1, cy+5*math.sin(a+k)+1), fill=C["white"])
    for x in (103, 112, 121): d.line((x, 139, x, 143), fill=C["hull3"]); d.line((x, 164, x, 168), fill=C["hull3"])
    for k in range(6): d.point((98+k*6, 171), fill=C["lime"] if (f//4+k) % 6 < 3 else C["red"])
    d.line((87, 144, 95, 144), fill=C["hull3"], width=3); d.line((87, 160, 95, 160), fill=C["hull3"], width=3)
    q = f*8//N % 1; g = (f//3) % 4
    for x in range(87, 96, 4): d.point((x+g if x+g < 96 else x, 144), fill=C["amber"]); d.point((x+g if x+g < 96 else x, 160), fill=C["amber"])
    for k in range(3):                               # pistons
        x, y = 135+k*8, 146+4*wave(f, 6, k/3)
        d.rectangle((x+1, 136, x+2, y), fill=C["hull4"]); d.rectangle((x-1, y, x+4, y+5), fill=C["orange"], outline=C["ink"]); d.rectangle((x-2, 153, x+5, 158), fill=C["hull0"], outline=C["ink"])
    a = TAU*f/N                                      # gear
    for k in range(8): d.line((152, 167, 152+7*math.cos(a+k*TAU/8), 167+7*math.sin(a+k*TAU/8)), fill=C["hull2"], width=2)
    d.ellipse((147, 162, 157, 172), fill=C["hull2"], outline=C["hull0"]); d.rectangle((151, 166, 153, 168), fill=C["ink"])
    hit = f % 12
    crew(d, 129, 159, 3, look=1, blink=f in (50, 51), arm=0 if hit < 3 else 4, suit=(rgb("#b85a24"), C["amber"], C["cream"]))
    d.line((143, 167 if hit < 3 else 162, 147, 167 if hit < 3 else 157), fill=C["hull4"])
    if hit < 3:
        for k in range(4): d.point((148+k % 2*3+hit, 163-k*2+hit), fill=[C["cream"], C["amber"]][k % 2])


def crate(d, x, y, col, s=9):
    d.rectangle((x, y, x+s, y+s), fill=col, outline=C["ink"]); d.line((x+1, y+1, x+s-1, y+1), fill=C["cream"]); d.line((x+2, y+s-2, x+s-2, y+2), fill=C["wood0"])


def cargo(d, f):
    d.rectangle((166, 134, 250, 136), fill=C["hull0"]); d.line((166, 134, 250, 134), fill=C["hull3"])
    for x, y, c in ((169, 165, "wood1"), (180, 165, "teal1"), (174, 155, "orange")): crate(d, x, y, C[c])
    for x, y, c in ((239, 165, "green"), (239, 155, "wood1")): crate(d, x, y, C[c])
    d.rectangle((194, 171, 234, 174), fill=C["hull0"], outline=C["ink"])       # conveyor
    for k in range(6): d.point((196+(k*7+f*7*4//24) % 38, 171), fill=C["amber"])
    t = f/N                                           # crane shuttles a crate, the belt brings it back
    ease = lambda u: u*u*(3-2*u)
    if t < .25: x, y, hold = 222, 140+21*ease(t/.25) , False
    elif t < .4: x, y, hold = 222, 161-17*ease((t-.25)/.15), True
    elif t < .62: x, y, hold = 222-24*ease((t-.4)/.22), 144, True
    elif t < .75: x, y, hold = 198, 144+17*ease((t-.62)/.13), True
    else: x, y, hold = 198+24*ease((t-.75)/.25), 161-21*ease((t-.75)/.25), False
    if hold: crate(d, int(x-4), int(y), C["pink"])
    elif t < .25: crate(d, 218, 161, C["pink"])
    else: crate(d, int(194+24*(t-.75)/.25), 161, C["pink"])
    d.rectangle((x-5, 134, x+6, 138), fill=C["amber"], outline=C["ink"]); d.line((x, 138, x, y-3), fill=C["hull4"])
    d.line((x-5, y-3, x+6, y-3), fill=C["amber"]); d.line((x-5, y-3, x-5, y+1), fill=C["amber"]); d.line((x+6, y-3, x+6, y+1), fill=C["amber"])
    d.rectangle((168, 139, 181, 150), fill=C["ink"], outline=C["hull2"])
    d.rectangle((170, 141, 170+(f//8) % 10, 143), fill=C["lime"]); d.line((170, 146, 176, 146), fill=C["amber"]); d.line((170, 148, 179, 148), fill=C["teal"])
    crew(d, 208-6, 145-int(3*abs(wave(f, 3))) + 12, 2, look=0, blink=f in (12, 13), suit=(C["green0"], C["lime"], C["cream"])) if .8 < t else None


def garden(d, f):
    d.rectangle((260, 134, 345, 135), fill=C["pink"])
    for x in range(262, 345, 6):
        for y in range(137, 146, 3): d.point((x+(y+f//4) % 3, y), fill=C["plum1"])
    for k, x in enumerate((260, 281, 324)):           # planters
        d.rectangle((x, 167, x+16, 174), fill=C["wood"], outline=C["ink"]); d.line((x+1, 168, x+15, 168), fill=C["wood1"])
        for j in range(4):
            h = [18, 12, 21, 15][(j+k) % 4]; bx = x+2+j*4; sw = 1.6*wave(f, 2, j*.13+k*.2)
            d.line((bx, 166, bx+sw, 166-h), fill=C["green"])
            for q in range(3, h, 4): s = 1 if (q//4) % 2 else -1; d.line((bx+sw*q/h, 166-q, bx+sw*q/h+s*3, 164-q), fill=C["lime"] if j % 2 else C["green"])
            c = [C["pink"], C["amber"], C["red"], C["cream"]][(j+k*2) % 4]; d.rectangle((bx+sw-1, 165-h, bx+sw+1, 167-h), fill=c)
    x = 300+4*wave(f, 1); crew(d, int(x), 159, 3, look=1, blink=f in (60, 61), arm=2)
    d.rectangle((x+16, 164, x+20, 168), fill=C["hull3"], outline=C["ink"]); d.line((x+20, 165, x+23, 162), fill=C["hull3"])
    for k in range(5):
        p = (f/N*8+k/5) % 1; d.point((x+23+p*5+k % 2, 162+p*p*10), fill=C["teal3"])
    d.line((346, 150, 346, 174), fill=C["hull2"]); d.rectangle((349, 146, 362, 163), fill=C["teal0"], outline=C["hull3"])
    for k in range(4): p = (f/N*2+k/4) % 1; d.rectangle((352+k*2+wave(f, 3, k*.3), 162-p*15, 353+k*2+wave(f, 3, k*.3), 162-p*15), fill=C["teal3"])
    for k in range(2):                                # butterflies
        a = f/N; bx, by = 280+k*38+12*math.sin(TAU*(a+k*.4)), 145+4*math.sin(TAU*(3*a+k*.3)); w = f//2 % 2
        d.point((bx, by), fill=C["ink"]); d.line((bx-1-w, by-1, bx-1, by), fill=C["amber"]); d.line((bx+1+w, by-1, bx+1, by), fill=C["amber"])


# ---------- outside ----------
def flame(d, x, y, r, f, k):
    L = 27+5*wave(f, 12, k*.3)+3*wave(f, 17, k)
    for c, s, l in ((C["plum1"], 1.0, 1.0), (C["pink"], .8, .84), (C["orange"], .62, .66), (C["amber"], .42, .48), (C["white"], .2, .3)):
        for i in range(int(L*l)):
            u = i/(L*l); h = r*s*(1-u**1.6) * (1+.12*math.sin(i*.9+f*TAU/6))
            if h >= .5: d.line((x-i, y-h, x-i, y+h), fill=c)
    for i in range(7):
        p = (f/N*6+i/7+k*.13) % 1; d.point((x-L*.7-p*24, y+r*.8*math.sin(i*2.4)*(1-p*.4)), fill=C["orange"] if p < .5 else C["plum1"])


def outside_back(d, f):
    for k, (y, r) in enumerate(((103, 9), (134, 12), (165, 9))):
        flame(d, 50, y, r, f, k)
        d.polygon([(48, y-r-2), (68, y-r+2), (68, y+r-2), (48, y+r+2)], fill=C["hull1"], outline=C["ink"]); d.line((49, y-r-1, 67, y-r+3), fill=C["hull4"])
        for x in (53, 58, 63): d.line((x, y-r+1, x, y+r-1), fill=C["hull0"])
        d.rectangle((47, y-r, 49, y+r), fill=C["orange"] if (f//2+k) % 2 else C["amber"])
    d.polygon([(76, 86), (56, 52), (74, 52), (112, 78)], fill=C["red"], outline=C["ink"]); d.line((58, 53, 73, 53), fill=C["pink"])
    d.polygon([(76, 182), (56, 214), (76, 214), (116, 190)], fill=rgb("#8d2c45"), outline=C["ink"])
    d.line((65, 60, 88, 82), fill=C["cream"]); d.line((65, 208, 90, 189), fill=C["orange"])
    if f//8 % 2: d.rectangle((55, 50, 57, 52), fill=C["cream"])
    # belly turret, landing lights
    d.rectangle((196, 190, 226, 198), fill=C["hull1"], outline=C["ink"]); d.ellipse((204, 193, 218, 207), fill=C["hull0"], outline=C["ink"]); d.arc((206, 195, 216, 205), 190, 270, fill=C["hull3"])
    d.rectangle((210, 199, 212, 201), fill=C["red"] if f//12 % 2 else C["wood0"])


def sign(d, f):
    x0, y0, x1, y1 = 140, 20, 320, 64
    for x in range(154, 312, 26):                    # scaffolding
        d.line((x, y1, x, 78), fill=C["hull2"], width=2); d.line((x, y1, x+26 if x < 300 else x, 78), fill=C["hull1"])
    d.rectangle((x0, y0, x1, y1), fill=C["ink"], outline=C["hull2"]); d.rectangle((x0+4, y0+4, x1-4, y1-4), fill=rgb("#10183a"))
    for y in range(y0+6, y1-4, 3): d.line((x0+5, y, x1-5, y), fill=rgb("#141f49"))
    pts = [(x, y0+2) for x in range(x0+2, x1, 6)] + [(x1-2, y) for y in range(y0+8, y1-3, 6)] + [(x, y1-2) for x in range(x1-2, x0, -6)] + [(x0+2, y) for y in range(y1-8, y0+3, -6)]
    for i, (x, y) in enumerate(pts): d.rectangle((x-1, y-1, x, y), fill=C["cream"] if (i - f//2) % 4 == 0 else C["orange"] if (i-f//2) % 4 == 1 else C["wood0"])
    sweep = f/N*2 % 1 * 9 - 1
    for i, ch in enumerate("ANTHONY"):
        x, y = 150+i*23+1, 28; dim = i == 4 and f in (40, 41, 44, 45, 46, 50)
        col, hi = (C["teal0"], C["teal1"]) if dim else (C["teal"], C["teal3"])
        if abs(sweep-i) < .6: col, hi = C["teal3"], C["white"]
        if not dim:
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)): text(d, ch, x+ox, y+oy, C["teal0"], 4)
        text(d, ch, x, y, col, 4)
        for j, r in enumerate(FONT[ch].split()):
            for q, b in enumerate(r):
                if b == "1" and (j == 0 or FONT[ch].split()[j-1][q] == "0"): d.line((x+q*4, y+j*4, x+q*4+3, y+j*4), fill=hi)


def outside_front(d, f):
    # dish
    a = wave(f, 1); d.line((344, 85, 344, 74), fill=C["hull2"], width=2)
    d.polygon([(338+2*a, 66), (352+2*a, 73), (344, 78)], fill=C["hull3"], outline=C["ink"]); d.line((345, 71, 351-1*a, 65), fill=C["hull4"]); d.point((352-a, 64), fill=C["red"] if f//6 % 2 else C["cream"])
    for k in range(2):
        p = (f/N*4+k*.5) % 1; r = 3+p*9; d.arc((352-r, 64-r, 352+r, 64+r), 290, 350, fill=C["teal3"] if p < .5 else C["teal1"])
    d.line((126, 77, 126, 58), fill=C["hull2"]); d.rectangle((125, 56, 127, 58), fill=C["red"] if f//10 % 2 else C["wood0"])
    # spacewalker welding the belly
    bx, by = 262+3*wave(f, 1), 203+3*wave(f, 2, .2)
    px = None
    for i in range(19):
        u = i/18; p = (314+(bx+13-314)*u, 188+(by+6-188)*u + 10*math.sin(math.pi*u)+2*math.sin(math.pi*u*2+TAU*f/N))
        if px: d.line((*px, *p), fill=C["cream"])
        px = p
    crew(d, int(bx), int(by), 3, look=-1, arm=2, suit=(C["hull2"], C["hull4"], C["white"]))
    d.rectangle((bx+15, by+4, bx+17, by+11), fill=C["orange"], outline=C["ink"])
    d.line((bx-1, by+8, bx-7, by-4), fill=C["hull3"])
    if f % 24 < 17:
        r = random.Random(f); d.rectangle((bx-9, by-7, bx-7, by-5), fill=C["white"])
        for _ in range(9): q = r.uniform(0, TAU); l = r.uniform(2, 9); d.point((bx-8+l*math.cos(q), by-5+abs(l*math.sin(q))), fill=r.choice([C["cream"], C["amber"], C["orange"]]))
    # delivery drone circling the nose
    t = TAU*f/N; x, y = 392+18*math.cos(t), 186+12*math.sin(t)
    d.rectangle((x-6, y-2, x+6, y+3), fill=C["amber"], outline=C["ink"]); d.rectangle((x-2, y-1, x+2, y+1), fill=C["teal3"]); w = 4 if f % 2 else 2
    for s in (-7, 7): d.line((x+s, y-4, x+s, y-1), fill=C["hull2"]); d.line((x+s-w, y-5, x+s+w, y-5), fill=C["hull4"])
    crate(d, int(x-3), int(y+5), C["wood1"], 6)
    # nose light
    d.rectangle((394, CY-3, 397, CY+3), fill=C["cream"] if f//8 % 2 else C["orange"])


def frame(f):
    im = space(f); layer = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(layer)
    outside_back(d, f); sign(d, f); layer.alpha_composite(BASE)
    inside = layer.copy(); di = ImageDraw.Draw(inside)
    for room in (bunk, study, bridge, engine, cargo, garden): room(di, f)
    di.rectangle((250, 82, 254, 126), fill=C["hull2"], outline=C["ink"]); di.rectangle((251, LO, 255, LOB), fill=C["hull1"], outline=C["ink"])
    layer.paste(inside, (0, 0), CLIP)
    outside_front(ImageDraw.Draw(layer), f)
    im.paste(layer, (0, round(1.6*wave(f, 1))), layer)
    return im


if __name__ == "__main__":
    save([frame(f) for f in range(N)], str(Path(__file__).parent / "assets/ship"), 80)
