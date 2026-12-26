"""The bosses drawn with shapes; each takes the frame, 0 to 2."""
import math

class Pic:
    def __init__(s, w=48, h=48): s.w, s.h = w, h; s.c = [[" "] * w for _ in range(h)]
    def put(s, x, y, ch):
        x, y = round(x), round(y)
        if 0 <= x < s.w and 0 <= y < s.h: s.c[y][x] = ch
    def ell(s, cx, cy, rx, ry, ch="#", edge=None):
        for y in range(s.h):
            for x in range(s.w):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 1: s.c[y][x] = ch if not edge or ((x - cx) / (rx - 1.3)) ** 2 + ((y - cy) / (ry - 1.3)) ** 2 > 1 else edge
    def line(s, x0, y0, x1, y1, w=1, ch="#"):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) or 1
        for i in range(n + 1):
            for a in range(w):
                for b in range(w): s.put(x0 + (x1 - x0) * i / n + a - (w - 1) / 2, y0 + (y1 - y0) * i / n + b - (w - 1) / 2, ch)
    def tri(s, p, ch="#"):
        (ax, ay), (bx, by), (cx, cy) = p
        for y in range(s.h):
            for x in range(s.w):
                d = [(bx - ax) * (y - ay) - (by - ay) * (x - ax), (cx - bx) * (y - by) - (cy - by) * (x - bx), (ax - cx) * (y - cy) - (ay - cy) * (x - cx)]
                if all(v >= 0 for v in d) or all(v <= 0 for v in d): s.c[y][x] = ch
    def mir(s):
        for r in s.c:
            for x in range(s.w // 2): r[s.w - 1 - x] = r[x]
        return s
    def rows(s): return ["".join(r) for r in s.c]

def starkadr(f=0):
    p = Pic()
    for k, (y0, x1, y1) in enumerate(((20, 4, 8), (22, 1, 19), (25, 2, 31), (28, 7, 41))):
        y1 += (0, 3, -3)[f] * (1 if k % 2 else -1)
        p.line(18, y0, (18 + x1) / 2, (y0 + y1) / 2 + 2, 3); p.line((18 + x1) / 2, (y0 + y1) / 2 + 2, x1 + 3, y1, 2); p.line(x1 + 3, y1 + 2, x1 + 1, y1 - 8, 1)
        p.line(x1, y1 - 1, x1 + 5, y1 - 1)
    p.tri([(14, 17), (24, 17), (24, 38)]); p.tri([(14, 17), (24, 38), (18, 38)]); p.line(17, 30, 24, 30, 1, "o"); p.line(17, 32, 24, 32, 1, "o")
    for y in (20, 23, 26): p.line(20, y, 24, y + 1, 1, "o")
    p.line(20, 38, 18, 46, 4); p.line(20, 41, 24, 41, 1, "o")
    p.ell(24, 11, 7, 7); p.tri([(17, 7), (11, 0), (20, 5)]); p.line(18, 9, 24, 9, 1, "o"); p.put(21, 11, "o"); p.put(20, 11, "o"); p.line(21, 15, 24, 15, 1, "o"); p.tri([(18, 14), (24, 14), (24, 23)])
    p.line(21, 16, 23, 20, 1, "o"); p.line(20, 11, 21, 11, 1, "o")
    return p.mir().rows()
def gullveig(f=0):
    p = Pic()
    for i, x in enumerate((3, 7, 11, 15)):
        for y in range(46 - i * 2, 10 + (i % 2) * 8, -1): p.put(x + 2 * math.sin(y / 3 + i + f * 2.1), y, "#"); p.put(x + 1 + 2 * math.sin(y / 3 + i + f * 2.1), y, "#" if y % 5 else " ")
    p.tri([(24, 18), (24, 47), (12, 47)]); p.line(24, 20, 16, 47, 1, "o"); p.line(22, 30, 21, 47, 1, "o")
    p.line(20, 23, 12, 16, 3); p.line(12, 16, 10, 6, 2); p.ell(10, 4, 3, 3, "#", "o")
    p.ell(24, 13, 7, 8); p.ell(24, 14, 4.5, 5.5, "o"); p.line(21, 13, 22, 13, 1); p.line(23, 17, 24, 17); p.tri([(17, 12), (24, 0), (24, 7)])
    for y in (24, 27, 30): p.put(23, y, "o")
    return p.mir().rows()
def serpent(f=0):
    p = Pic(64, 48)
    for t in range(0, 420):
        a = t / 420 * math.pi * 4.6 + f * .7; x = 6 + t / 420 * 52; y = 34 + 9 * math.sin(a)
        r = 5.5 - 3.5 * abs(t / 420 - .35)
        p.ell(x, y, r, r)
    for t in range(0, 420, 14):
        a = t / 420 * math.pi * 4.6 + f * .7; x = 6 + t / 420 * 52; y = 34 + 9 * math.sin(a); p.line(x - 1, y - 3, x + 1, y + 2, 1, "o")
    p.line(32, 34, 30, 24, 7); p.line(30, 24, 32, 14, 7)
    for y in (24, 27, 30): p.line(28, y, 34, y + 1, 1, "o")
    p.tri([(21, 6), (43, 6), (32, 25)]); p.ell(32, 7, 11, 6)          # long wedge head
    for d in (-1, 1):
        p.tri([(32 + d * 8, 4), (32 + d * 12, 7), (32 + d * 19, 0)]); p.tri([(32 + d * 10, 8), (32 + d * 9, 12), (32 + d * 17, 11)])
        p.line(32 + d * 4, 10, 32 + d * 8, 7, 2, "o"); p.put(32 + d * 6, 8, "#"); p.line(32 + d * 2, 17, 32 + d * 2, 18, 1, "o")
        p.line(32 + d * 3, 19, 32 + d * 3, 25); p.line(32, 26, 32 + d * 3, 31, 1, "#")
    p.line(32, 3, 32, 13, 1, "o")
    return p.rows()
def volundr(f=0):
    p = Pic(64, 48)
    for x in (10, 30, 52): p.ell(x, 39, 8, 8, "#", "o"); p.ell(x, 39, 2, 2); [p.line(x, 39, x + 7 * math.cos(a), 39 + 7 * math.sin(a)) for a in (k * 1.047 + f * .35 for k in range(6))]
    for y in (26, 27, 33, 34): p.line(4, y, 58, y)
    for x in range(4, 60, 9): p.line(x, 26, x, 34, 2)
    p.line(50, 26, 60, 4, 3); p.ell(58, 5, 5, 4); p.line(8, 26, 3, 16, 2); p.line(3, 16, 1, 10)
    p.tri([(22, 26), (42, 26), (32, 8)]); p.ell(32, 9, 6, 7); p.line(28, 8, 30, 8, 1, "o"); p.line(34, 8, 36, 8, 1, "o"); p.tri([(27, 12), (37, 12), (32, 22)]); p.line(32, 14, 32, 20, 1, "o"); p.line(29, 13, 35, 13, 1, "o")
    p.line(25, 20, 15, 12, 3); h = (0, 4, 8)[f]; p.line(15, 14, 15, 1 + h, 2); p.line(10, 2 + h, 20, 2 + h, 5); p.line(39, 20, 47, 23, 3)
    return p.rows()
def emperor(f=0):
    p = Pic()
    p.tri([(24, 14), (24, 34), (12, 31)]); p.line(16, 30, 24, 30, 1, "o"); p.line(24, 18, 17, 22, 1, "o"); p.line(17, 22, 9, 25, 3)
    p.ell(24, 11, 6, 7); p.line(21, 11, 22, 11, 1, "o"); p.line(22, 15, 24, 15, 1, "o")
    p.line(18, 5, 24, 5, 2)
    for x, h in ((18, 0), (21, 2), (24, 0)): p.line(x, 5, x, h)
    p.ell(17, 36, 6, 7); p.line(14, 40, 13, (47, 44, 47)[f], 3); p.ell(24, 34, 6, 8); p.ell(24, 42, 4, 5); p.line(21, 32, 22, 32, 1, "o"); p.put(22, 44, "o"); p.line(19, 28, 20, 23, 2); p.line(24, 28, 24, 36, 1, "o")
    p.line(12, 31, 24, 31, 1, "o"); p.line(17, 29, 13, 42, 1, "o"); p.line(20, 32, 19, 41, 1, "o"); p.line(19, 41, 21, 47, 1, "o"); p.line(21, 24, 19, 29, 1, "o"); p.line(23, 40, 24, 40, 1, "o"); p.line(20, 36, 21, 36, 2, "o")
    p.mir(); s = (0, 3, 1)[f]; p.line(42, s, 42, 40 + s); p.tri([(39, 5 + s), (45, 5 + s), (42, s)]); p.line(40, 24, 36, 24, 2)
    return p.rows()
