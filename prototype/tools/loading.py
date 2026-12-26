#!/usr/bin/env python3
"""Loading screen: a black metal logo whose letters are the roots of a dead tree.
loading.py OUT.scr [OUT.ppm]"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import art12 as N
W, H = 256, 192
r = random.Random(1349)
bm = [[0] * W for _ in range(H)]

def disc(x, y, rad, v=1, to=None):
    g = to or bm
    for b in range(int(y - rad), int(y + rad) + 2):
        for a in range(int(x - rad), int(x + rad) + 2):
            if 0 <= a < W and 0 <= b < H and (a - x) ** 2 + (b - y) ** 2 <= max(.3, rad * rad): g[b][a] = v
def root(x, y, ang, wid, length, sway=.16, pull=0.0, fork=.09, to=None, depth=0):
    """A root that wanders, thins and forks; PULL turns it down (or up when negative)."""
    n = int(length); drift = r.uniform(-sway, sway) * .4
    for i in range(n):
        w = wid * (1 - i / n) ** .8 / 2; disc(x, y, w, 1, to)
        drift = drift * .9 + r.uniform(-sway, sway) * .35; ang += drift + pull * math.cos(ang)
        x += math.cos(ang); y += math.sin(ang)
        if depth < 3 and i > 3 and r.random() < fork * (1.5 if wid < 2.5 else 1):
            s = r.choice((-1, 1)); root(x, y, ang + s * r.uniform(.45, 1.0), max(1, w * 1.5), (n - i) * r.uniform(.35, .75), sway * 1.2, pull, fork, to, depth + 1)
def spline(p, k=14):
    q = [p[0]] + p + [p[-1]]; o = []
    for i in range(len(p) - 1):
        a, b, c, d = q[i:i + 4]
        for t in range(k):
            t /= k; o.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return o + [p[-1]]
def stroke(points, wid, a=.35, b=.15):
    """Part of a letter: a thick root, black around it, with the grain of the bark."""
    p = spline(points); n = len(p); ph = r.uniform(0, 6)
    prof = [wid / 2 * min(1, a + (1 - a) * min(1, i / n * 4), b + (1 - b) * min(1, (n - 1 - i) / n * 4)) * (1 + .16 * math.sin(i * .55 + ph)) for i in range(n)]
    p = [(x + math.sin(i * .37 + ph) * .7, y + math.cos(i * .31 + ph) * .7) for i, (x, y) in enumerate(p)]
    for (x, y), w in zip(p, prof): disc(x, y, w + 1.8, 0)
    return p, prof
def ink(p, prof):
    for (x, y), w in zip(p, prof): disc(x, y, w)
def grain(p, prof):
    for i in range(3, len(p) - 3):
        if prof[i] < 2.4: continue
        dx, dy = p[i + 1][0] - p[i - 1][0], p[i + 1][1] - p[i - 1][1]; m = math.hypot(dx, dy) or 1
        for k, f in ((0, .55), (2.1, .55), (4.2, .4)):
            if (i + int(k * 5)) % 13 < 9:
                o = math.sin(i * .16 + k) * prof[i] * f; x, y = round(p[i][0] - dy / m * o), round(p[i][1] + dx / m * o)
                if 0 <= x < W and 0 <= y < H: bm[y][x] = 0

def scene():
    """A red moon, dead trees and the wizard with his staff."""
    cx, cy, R = 127.5, 150, 33
    for y in range(110, 184):
        for x in range(80, 176):
            d = math.hypot(x - cx, y - cy)
            if d < R: bm[y][x] = 0 if (math.sin(x * .21 + 1) + math.sin(y * .27) + math.sin((x + y) * .13) > 1.25) and (x + y) % 2 else 1
    sil = [[0] * W for _ in range(H)]
    for x in range(W):
        top = 176 + 2.4 * math.sin(x * .09) + 1.5 * math.sin(x * .23 + 1)
        for y in range(int(top), 184): sil[y][x] = 1
    f = ["     ##       ", "    ####      ", "   ######    #", "   ######   ###", "  ########  ###", "  ########   #", "   ######    #", "  ########   #", " ##########  #", " ########### #", "###############", "###############", " ########### #", " ##########  #", " ##########  #", " ##########  #", "  #########  #", " ##########  #", " ##########  #", " ########### #", "############ #", "############ #", "############ #", "############ #", "############ #", "############# #", "############# #", "############# #"]
    for j, row in enumerate(f):
        for i, c in enumerate(row):
            if c == "#": sil[150 + j][120 + i] = 1
    for x, h, w in ((103, 58, 5), (154, 62, 5), (92, 40, 3), (165, 44, 3)): root(x, 178, -math.pi / 2, w, h, .09, 0, .22, sil)
    for y in range(110, 184):
        for x in range(W):
            if sil[y][x]: bm[y][x] = 0
    for x in range(W):                                           # the edge of the hill, frost on it
        for y in range(160, 184):
            if sil[y][x] and not sil[y - 1][x] and y > 170: bm[y][x] = (x * 7 % 5) > 1 or 90 < x < 165
def ornament():
    """Roots at both sides, mirrored as such logos are."""
    half = [[0] * W for _ in range(H)]
    for x, y, a, w, n, pull in ((34, 60, 3.3, 6, 40, .02), (40, 88, 2.4, 6, 62, .05), (30, 40, 3.9, 5, 44, -.05), (50, 96, 1.9, 5, 78, .03), (74, 98, 1.75, 4, 60, .02), (100, 96, 1.7, 3.4, 26, 0),
                                (52, 32, -1.9, 4, 34, 0), (80, 29, -1.75, 4, 30, 0), (106, 27, -1.6, 3.4, 27, 0), (66, 30, -1.3, 3, 26, 0), (94, 28, -1.9, 3, 25, 0), (40, 34, -2.4, 4, 40, 0),
                                (116, 24, -1.8, 3, 22, 0), (86, 98, 1.5, 4.4, 44, 0), (110, 100, 1.5, 3, 20, 0), (70, 62, .1, 3, 14, .02), (108, 62, .2, 3, 16, .02), (36, 96, 2.5, 5, 60, .06), (28, 50, 3.0, 4, 30, .02),
                                (68, 90, .8, 3.4, 20, .02), (112, 88, .5, 3, 12, .02), (22, 84, 2.2, 3.4, 60, .04), (24, 72, 2.8, 5, 60, .05), (62, 98, 2.1, 4, 88, .02)):
        root(x, y, a, w, n, .15, pull, .1, half)
    for y in range(H):
        for x in range(128):
            if half[y][x]: bm[y][x] = bm[y][255 - x] = 1
    for y, n, w in ((97, 14, 4),): root(127.5, y, math.pi / 2, w, n, .05, 0, .05)
    for x in range(-1, 2): root(127.5 + x * 2, 27, -math.pi / 2 + x * .22, 3.4, 25, .08, 0, .12)

def logo():
    T, B, M = 30, 96, 62; L = []
    s = lambda pts, w, *k: L.append((pts, w, *k))
    s([(63, 36), (55, 29), (42, 31), (35, 43), (41, 55), (53, 62), (61, 73), (56, 88), (43, 95), (31, 88), (25, 78)], 11, .3, .1)          # S
    s([(81, 28), (79, 45), (82, 62), (79, 80), (82, 99)], 11, .5, .5); s([(80, 33), (93, 30), (107, 24)], 9, .9, .05); s([(81, 62), (91, 60), (102, 63)], 8, .9, .05); s([(81, 92), (94, 95), (109, 102)], 9, .9, .05)  # E
    s([(127, 18), (129, 40), (126, 62), (129, 84), (127, 110)], 12, .1, .05); s([(117, 34), (127, 31), (138, 34)], 6, .1, .1); s([(117, 92), (127, 95), (138, 92)], 6, .1, .1)  # I
    s([(151, 27), (149, 45), (152, 62), (149, 80), (151, 99)], 11, .5, .5); s([(147, 33), (163, 33), (177, 46), (178, 66), (170, 84), (148, 95)], 10, .7, .5); s([(141, 63), (152, 61), (164, 63)], 6, .1, .1)  # Eth
    s([(196, 28), (194, 45), (197, 62), (194, 82), (197, 101)], 11, .5, .3); s([(193, 34), (207, 29), (219, 35), (220, 49), (211, 59), (196, 62)], 10, .7, .5); s([(203, 60), (212, 74), (221, 88), (234, 97)], 10, .7, .05)  # R
    done = []
    for pts, w, *k in L: done.append(stroke(pts, w, *k))
    for d in done: ink(*d)
    for d in done: grain(*d)
    for p, prof in done:                                         # rootlets on the letters
        for i in range(4, len(p) - 4):
            if r.random() < .16:
                dx, dy = p[i + 1][0] - p[i - 1][0], p[i + 1][1] - p[i - 1][1]; s_ = r.choice((-1, 1)); a = math.atan2(dy, dx) + s_ * r.uniform(.8, 1.5)
                root(p[i][0] + math.cos(a) * prof[i], p[i][1] + math.sin(a) * prof[i], a, 2.2, r.uniform(4, 9), .2, .04, .04, None, 2)

def main():
    scene(); ornament(); logo()
    at = [[71] * 32 for _ in range(24)]
    for y in range(24):
        for x in range(32):
            d = math.hypot(x * 8 + 4 - 127.5, y * 8 + 4 - 150)
            if y >= 14 and d < 38: at[y][x] = 66
            elif y >= 21: at[y][x] = 5
            elif y >= 18: at[y][x] = 5
            elif y >= 15 or y < 2: at[y][x] = 7
    t = "THE RENEGADE OF NORWAY"; put = lambda x, y: bm[y].__setitem__(x, 1)
    for y in range(184, 192): bm[y] = [0] * W
    N.small(put, 128 - len(t) * 2, 186, t)
    for x in range(32): at[23][x] = 66
    scr = bytearray(6912)
    for y in range(192):
        for c in range(32): scr[((y & 0xC0) << 5) | ((y & 7) << 8) | ((y & 0x38) << 2) | c] = sum(bm[y][c * 8 + b] << (7 - b) for b in range(8))
    for y in range(24):
        for x in range(32): scr[6144 + y * 32 + x] = at[y][x]
    open(sys.argv[1], "wb").write(scr)
    if len(sys.argv) > 2:
        out = bytearray()
        for y in range(192):
            for x in range(256): a = at[y // 8][x // 8]; v = (255 if a & 64 else 205) if bm[y][x] else 0; out += bytes(v if a >> k & 1 else 0 for k in (1, 2, 0))
        open(sys.argv[2], "wb").write(b"P6 256 192 255\n" + out)
if __name__ == "__main__": main()
