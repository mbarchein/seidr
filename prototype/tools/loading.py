#!/usr/bin/env python3
"""Loading screen: the wizard before a red moon, a braid of roots round it and the letters of the logo in an arc.
loading.py OUT.scr [OUT.ppm]"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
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

CX, CY, R, RING = 127.5, 87.5, 33, 46                            # the moon, on the grid of colours so that no cell has both moon and ring; the title of the game shows the first 128 lines
def poly(g, pts, v=1):
    for y in range(H):
        xs = sorted((x1 + (y + .5 - y1) * (x2 - x1) / (y2 - y1)) for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]) if (y1 <= y + .5) != (y2 <= y + .5))
        for a, b in zip(xs[::2], xs[1::2]):
            for x in range(max(0, round(a)), min(W, round(b))): g[y][x] = v
def scene():
    """The moon with its stains, two dead trees, a hill and the wizard."""
    sil = [[0] * W for _ in range(H)]; foot = CY + 27
    for x, h, w, a in ((101, 44, 4, -1.45), (155, 46, 4, -1.7), (109, 24, 2.4, -1.7), (147, 26, 2.4, -1.4)): root(x, foot + 6, a, w, h, .1, 0, .24, sil)
    for x in range(W):
        for y in range(int(foot - 1 + 1.6 * math.sin(x * .16) + 1.1 * math.sin(x * .37 + 1)), H): sil[y][x] = 1
    c = 125
    for x in range(c - 18, c + 24):                              # a clear sky round him
        for y in range(int(foot) - 47, int(foot) - 2):
            if ((x - c - 2) / 17) ** 2 + ((y - foot + 23) / 25) ** 2 < 1: sil[y][x] = 0
    poly(sil, [(c - 1, foot - 43), (c + 4, foot - 38), (c + 6, foot - 31), (c + 5, foot - 28), (c + 11, foot - 22), (c + 13, foot - 15), (c + 8, foot - 14), (c + 8, foot - 8), (c + 12, foot + 3), (c - 13, foot + 3), (c - 8, foot - 10), (c - 9, foot - 14), (c - 13, foot - 13), (c - 10, foot - 24), (c - 5, foot - 28), (c - 6, foot - 32), (c - 4, foot - 38)])
    for y in range(int(foot) - 39, int(foot) + 2): sil[y][c + 14] = sil[y][c + 15] = 1
    for a in range(24): disc(c + 14.5 + 4.5 * math.cos(a * .262), foot - 42 + 4.5 * math.sin(a * .262), .8, 1, sil)
    disc(c + 14.5, foot - 42, 1.6, 1, sil)
    for y in range(H):
        for x in range(W):
            d = math.hypot(x - CX, y - CY)
            if d < R: stain = math.sin(x * .23 + 1) + math.sin(y * .29) + math.sin((x + y) * .15) > 1.2; bm[y][x] = int(not sil[y][x] and not (stain and (x + y) % 2) and not (d > R - 5 and (x + y) % 2 and (x * 3 + y) % 4 == 0))
    for x, y in ((c - 3, foot - 31), (c + 2, foot - 31)): bm[int(y)][int(x)] = 1                                     # eyes
def braid():
    """Three roots plaited round the moon, thorns outwards."""
    n = 900; k = 11
    at = lambda s, i: (2 * math.pi * i / n, RING + 3.6 * math.sin(k * 2 * math.pi * i / n + s * 2 * math.pi / 3))
    for a, b in ((R, RING + 6),):
        for y in range(H):
            for x in range(W):
                if a <= math.hypot(x - CX, y - CY) < b: bm[y][x] = 0
    for i in range(0, n, 25):
        a = 2 * math.pi * i / n
        if i % 50: root(CX + (RING + 3.5) * math.cos(a), CY + (RING + 3.5) * math.sin(a), a + .5, 2, 6, .05, 0, 0)
    for part in range(3 * k * 2):                                # over and under: a piece of each strand at a time
        s = part % 3; lo, hi = part * n // (6 * k), (part + 3) * n // (6 * k)
        for w, v in ((2.6, 0), (1.35, 1)):
            for i in range(lo, hi + 1): a, q = at(s, i % n); disc(CX + q * math.cos(a), CY + q * math.sin(a), w, v)
def ornament():
    """Roots at both sides, mirrored as such logos are."""
    half = [[0] * W for _ in range(H)]
    for x, y, a, w, n, pull in ((44, 118, 2.3, 6, 60, .04), (30, 112, 2.7, 5, 50, .06), (20, 80, 3.3, 5, 34, -.04), (24, 66, 3.9, 4, 44, -.03), (50, 124, 1.8, 5, 70, .02), (64, 122, 1.5, 4, 66, 0),
                                (84, 128, 1.9, 5, 66, .03), (98, 132, 1.7, 4, 58, .02), (112, 136, 1.65, 4, 54, 0), (74, 116, 2.0, 4, 70, .02), (122, 137, 1.6, 4, 52, 0), (104, 134, 2.4, 3, 60, .05),
                                (48, 24, -2.2, 4, 34, 0), (60, 18, -1.9, 3.4, 22, 0), (78, 18, -1.4, 3.4, 22, 0), (92, 22, -1.2, 3, 24, 0), (40, 40, -2.6, 4, 46, 0), (36, 52, -2.9, 3.4, 40, 0), (104, 34, -1.5, 3, 32, 0), (112, 44, -1.9, 3, 30, 0),
                                (14, 60, -2.2, 3.4, 44, 0), (12, 96, 2.6, 3.4, 40, .04), (40, 126, 1.2, 3.4, 60, .02), (90, 126, 1.2, 3, 50, .02), (86, 82, 3.2, 3.4, 34, 0), (88, 104, 2.8, 3.4, 36, .02), (90, 112, 2.5, 3, 40, .02), (92, 66, 3.7, 3, 26, 0), (56, 134, 2.6, 3, 50, .03), (76, 138, 2.3, 3, 46, .03), (96, 140, 2.0, 3, 44, .02), (116, 142, 2.2, 3, 44, .03)):
        one = [[0] * W for _ in range(H)]; root(x, y, a, w * .82, n, .2, pull, .15, one)
        for y in range(H):                                       # each one passes over those before, with a black edge
            for x in range(W):
                if one[y][x]:
                    for a, b in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= a < W and 0 <= b < H and not one[b][a]: half[b][a] = 0
        for y in range(H):
            for x in range(W): half[y][x] |= one[y][x]
    for y in range(H):
        for x in range(128):
            if half[y][x]: bm[y][x] = bm[y][255 - x] = 1
    for x in range(-1, 2): root(CX + x * 3, CY + R + 10, math.pi / 2 - x * .15, 4, 52, .1, 0, .14)

LETTERS = dict(                                                  # strokes round (0, 0), 66 high: points, width, ends
    S=[([(15, -26), (7, -33), (-6, -31), (-13, -19), (-7, -7), (5, 0), (13, 11), (8, 26), (-5, 33), (-17, 26), (-23, 16)], 12, .3, .1)],
    E=[([(-12, -36), (-14, -18), (-11, -1), (-14, 17), (-11, 37)], 12, .5, .5), ([(-13, -30), (0, -33), (15, -39)], 10, .9, .05), ([(-12, -1), (-2, -3), (10, 0)], 9, .9, .05), ([(-12, 29), (1, 32), (17, 39)], 10, .9, .05)],
    I=[([(0, -46), (1.5, -24), (-1.5, -2), (1.5, 20), (0, 46)], 14, .1, .05), ([(-13, -30), (0, -33), (13, -30)], 8, .1, .1), ([(-13, 28), (0, 31), (13, 28)], 8, .1, .1)],
    D=[([(-11, -36), (-13, -18), (-10, -1), (-13, 17), (-11, 36)], 12, .5, .5), ([(-15, -30), (1, -30), (15, -17), (16, 3), (8, 21), (-14, 32)], 11, .7, .5), ([(-22, 0), (-10, -2), (3, 0)], 7, .1, .1)],
    R=[([(-17, -36), (-19, -19), (-16, -2), (-19, 18), (-16, 37)], 12, .5, .3), ([(-20, -30), (-6, -35), (6, -29), (7, -15), (-2, -5), (-17, -2)], 11, .7, .5), ([(-10, -4), (-1, 10), (8, 24), (21, 33)], 11, .7, .05)])
def logo():
    done = []
    for n, x, y, z, turn in (("S", 29, 95, .95, -.16), ("E", 65, 43, .9, -.2), ("I", 127.5, 24, .5, 0), ("D", 190, 43, .9, .2), ("R", 228, 95, .95, .16)):
        c, s = math.cos(turn) * z, math.sin(turn) * z
        for pts, w, *k in LETTERS[n]: done.append(stroke([(x + a * c - b * s, y + a * s + b * c) for a, b in pts], w * z, *k))
    for d in done: ink(*d)
    for d in done: grain(*d)
    for p, prof in done:                                         # rootlets on the letters
        for i in range(4, len(p) - 4):
            if r.random() < .2:
                dx, dy = p[i + 1][0] - p[i - 1][0], p[i + 1][1] - p[i - 1][1]; s_ = r.choice((-1, 1)); a = math.atan2(dy, dx) + s_ * r.uniform(.8, 1.5)
                root(p[i][0] + math.cos(a) * prof[i], p[i][1] + math.sin(a) * prof[i], a, 2.2, r.uniform(4, 9), .2, .04, .04, None, 2)

def main():
    ornament(); scene(); braid(); logo()
    at = [[71] * 32 for _ in range(24)]; moon = [[math.hypot(x - CX, y - CY) < R for x in range(W)] for y in range(H)]; red = {(y // 8, x // 8) for y in range(H) for x in range(W) if moon[y][x]}
    shared = sum(bm[y][x] and not moon[y][x] and (y // 8, x // 8) in red for y in range(H) for x in range(W)); assert shared == 0, f"{shared} white pixels in red cells"
    for y in range(24):
        for x in range(32):
            d = math.hypot(x * 8 + 4 - CX, y * 8 + 4 - CY)
            if (y, x) in red: at[y][x] = 66
            elif y >= 16 and d > 84: at[y][x] = 1 if d > 99 and y > 17 else 5             # the roots sink into the cold
            elif y >= 16 and d > 66: at[y][x] = 7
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
