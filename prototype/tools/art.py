#!/usr/bin/env python3
"""Artwork: 12 x 16 figures in eight directions with
three frames (stand, left step, right step), HUD in a 3 x 5 font.
art.py OUT ROWS SCENE HUD   (OUT/*.bin, *.inc).
Directions: 0 north, clockwise. 5-7 are 3-1 mirrored.
"""
import math, os, random, runpy, sys
HERE = os.path.dirname(os.path.abspath(__file__))

FONT = {k: [int(c) for c in v] for k, v in dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", (
 "25755 65656 34443 65556 74647 74644 34553 55755 72227 11152 55655 44447 57755 65555 25552 65644 25563 65655 34216 72222 "
 "55557 55552 55775 55255 55222 71247 75557 26227 71747 71717 55711 74717 74757 71122 75757 75717").split())).items()}
FONT.update({" ": [0] * 5, "-": [0, 0, 7, 0, 0], ".": [0, 0, 0, 0, 2], "/": [1, 1, 2, 4, 4], "x": [0, 5, 2, 5, 0], ":": [0, 2, 0, 2, 0], "+": [0, 2, 7, 2, 0]})

class Pic:
    def __init__(s, w, h): s.w, s.h, s.c = w, h, [[" "] * w for _ in range(h)]
    def put(s, x, y, ch="#"):
        x, y = math.floor(x + .5), math.floor(y + .5)
        if 0 <= x < s.w and 0 <= y < s.h: s.c[y][x] = ch
    def line(s, x0, y0, x1, y1, ch="#", w=1):
        n = max(1, math.ceil(max(abs(x1 - x0), abs(y1 - y0))))
        for i in range(n + 1):
            for a in range(w): s.put(x0 + (x1 - x0) * i / n + a, y0 + (y1 - y0) * i / n, ch)
    def ell(s, cx, cy, rx, ry, ch="#", a=0.0):
        for y in range(s.h):
            for x in range(s.w):
                dx, dy = x - cx, y - cy; u, v = dx * math.cos(a) + dy * math.sin(a), dy * math.cos(a) - dx * math.sin(a)
                if (u / rx) ** 2 + (v / ry) ** 2 <= 1: s.c[y][x] = ch
    def ascii(s, x, y, rows):
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch != " ": s.put(x + i, y + j, " " if ch == "." else ch)
    def rows(s): return ["".join(r) for r in s.c]
def flip(p): return [r[::-1] for r in p]
def T(s): return [r for r in s.split("|")]

# heads: 6 rows, 8 columns, views 0 N, 1 NE, 2 E, 3 SE, 4 S
HOOD = [T("   ##|  ####| ######| ##o###| ###o##|  ####"), T("  ##|  ####| ######| #####o| ######|  ####"), T("  ##|  #####| ######| ###ooo| ###o#o|  ##ooo"),
        T("   ##|  ####| ######| ##oooo| ##o#o#|  ##oo"), T("   ##|  ####| ######| #oooo#| #o##o#|  #oo#")]
HELM = [T("|  ####| ######| ######| oooooo|  ####"), T("|  ####| ######| #####o| ooooo#|  ####"), T("|  ####| ######| #ooooo|  o###o|  ####"),
        T("|  ####| ######| oooooo| o##o#o|  ####"), T("|  ####| ######| oooooo| #o##o#|  ####")]
COWL = [T("|  ####| ######| ######| ######|  o##o"), T("|  ####| ######| #####o| ####oo|  o##o"), T("|  ####| #####| ###ooo| ##oo#o|  o#oo"),
        T("|  ####| ######| ##oooo| #oo#o#|  o##o"), T("|  ####| ######| #oooo#| #o##o#|  o##o")]
HORN = [T("#  ##  #|## ## ##| ######|  ####|  ####|  o##o"), T("#  ##  #|## ## ##| ######|  ###o|  ###o|  o##o"), T(" # ##  #| ##### #|  ######|  ##ooo|  ##o#o|  o##o"),
        T("#  ##  #|## ## ##| ######|  #oooo|  #o#o#|  o##o"), T("#  ##  #|## ## ##| ######| #oooo#| #o##o#|  o##o")]
# bodies: rows 6-10
BODY = [T("  ########|  #o####o#|  #o####o#|   #oooo#|   ######"), T("  #######|  #o####o#|  #o####o#|   #oooo#|   ######"), T("   ######|   ##oo##|   ##oo##|   #oooo#|   #####"),
        T("   #######|  #o####o#|  #o####o#|   #oooo#|   ######"), T("  ########|  #o####o#|  #o####o#|   #oooo#|   ######")]
SLIM = [T("   ######|   ######|   #oo###|    oooo|    ####"), T("   ######|   ######|   #oo###|    oooo|    ####"), T("    ###|    ####|    ####|    ooo|    ###"),
        T("   ######|   ######|   ###oo#|    oooo|    ####"), T("   ######|   ######|   ##oo##|    oooo|    ####")]
# legs: rows 11-15, [view group][frame]; N and S march, sides stride
LV = [T("   ##  ##|   ##  ##|   ##  ##|   ##  ##|   ##  ##"), T("   ##  ##|   ##  ##|   ##  oo|   ##|   ##"), T("   ##  ##|   ##  ##|   oo  ##|       ##|       ##")]
LE = [T("    ####|    ####|    ####|    ###|    ####"), T("    ####|   ### ##|  ##   ##|  #     ##|  ##    ##"), T("    ####|    ####|    #o##|    #o ##|   ## ")]
LD = [T("    ## ##|    ## ##|    ## ##|    ## ##|    ## ###"), T("    #####|   ##  ##|  ##    ##|  ##    ###|   #"), T("    #####|    ## ##|    ## ##|    ###|     ###")]
RV = [T("   ######|   ##o###|  ###o####|  ########|   ##  ##"), T("   ######|  ##o####|  ##o#####|  #######|   ##"), T("   ######|   ####o##|  #####o##|   #######|       ##")]
RE = [T("   #####|   ##o##|   ##o###|  #######|    ## ##"), T("   #####|   ##o###|  ##o#####|  #########|  ##    ##"), T("   #####|   ###o#|   ###o##|   ######|     ###")]
V = [(0, -1), (.7, -.7), (1, 0), (.7, .7), (0, 1)]

def human(kind, view, f):
    p = Pic(12, 16); robe = kind in ("wizard", "mage"); bob = 1 if f and not robe else 0; sw = (0, 1, -1)[f]
    dx, dy = V[view]; behind = view in (0, 1)
    def layer(draw):
        """Draw apart, then lay it over with a black gap around it."""
        q = Pic(12, 16); draw(q)
        for y in range(16):
            for x in range(12):
                if q.c[y][x] != " ":
                    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        if 0 <= x + a < 12 and 0 <= y + b < 16 and q.c[y + b][x + a] == " " and p.c[y + b][x + a] == "#": p.c[y + b][x + a] = "o"
        for y in range(16):
            for x in range(12):
                if q.c[y][x] != " ": p.c[y][x] = q.c[y][x]
    def weapon(q):
        if robe:
            x = (1, 10, 10, 10, 10)[view]
            q.line(x, 3 + sw, x, 14 + min(0, sw)); q.ascii(x - 1, sw + 1, T(" #|#o#| #") if kind == "wizard" else T("# #|###| #"))
        elif kind == "infantry":                                # a spear along the heading
            if view == 0: q.line(10, 1 + sw, 10, 12 + sw); q.ascii(9, 2 + sw, T("###"))
            elif view == 4: q.line(10, 5 + sw, 10, 15); q.ascii(9, 13 + min(0, sw), T("###"))
            elif view == 2: q.line(2 + sw, 9, 11, 9); q.ascii(9, 8, T(" #|  |# ")); q.put(9, 8); q.put(9, 10)
            elif view == 1: q.line(6, 11, 11, 4 + sw); q.ascii(9, 4 + sw, T("###|  #|  #"))
            else: q.line(6, 6, 11, 13 + sw); q.ascii(9, 12 + sw, T("  #|  #|###"))
        else:                                                   # a bow across the heading
            if view == 0: q.ascii(1, 5 + sw, T("  ######| ##    ##| #      #")); q.line(5, 3 + sw, 5, 8 + sw)
            elif view == 4: q.ascii(1, 9 + sw, T(" #      #| ##    ##|  ######")); q.line(5, 9 + sw, 5, 13 + sw)
            elif view == 2: q.ascii(8, 3 + sw, T("#| ##|  #|  #|  #|  #|  #|  #| ##|#")); q.line(6, 7 + sw, 11, 7 + sw)
            elif view == 1: q.ascii(6, 3 + sw, T(" ####|    ##|     #|     #|     #")); q.line(6, 9 + sw, 11, 4 + sw)
            else: q.ascii(6, 8 + sw, T("     #|     #|     #|    ##| ####")); q.line(6, 7 + sw, 10, 11 + sw)
    if behind and robe: layer(weapon)
    legs = (RV if robe else LV) if view in (0, 4) else RE if robe else LE if view == 2 else LD
    p.ascii(0, 11, legs[f]); p.ascii(0, 6, (BODY if robe else SLIM)[view])
    p.ascii(2, bob, {"wizard": HOOD, "infantry": HELM, "archer": COWL, "mage": HORN}[kind][view])
    if kind == "infantry":
        s = [(0, T("##|#o|#o|##")), (0, T("##|#o|#o|##")), (4, T(" ##|#oo#|#oo#| ##")), (0, T(" ##|#oo#|#oo#| ##")), (0, T(" ##|#oo#|#oo#| ##"))][view]
        if view == 2: layer(weapon); layer(lambda q: q.ascii(s[0], 7, s[1]))
        else: layer(lambda q: q.ascii(s[0], 7, s[1])); layer(weapon)
    elif kind == "archer": layer(weapon)
    if kind == "mage":
        for y in (7, 9, 12): p.put(5 + (view == 2), y, "o"); p.put(6, y + 1, "o")
    if robe and not behind: layer(weapon)
    return p.rows()

def horse(view, f):
    p = Pic(16, 24); dx, dy = V[view]; g = (0, 1, -1)[f]; cx, cy = 7.5, 14.5
    lx, ly = dx * 4.5, dy * 3                              # half length of the body on screen
    for i, (s, q) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        ox, oy = cx + s * lx - q * dy * 2.6, cy + s * ly + q * dx * .8
        st = g * (1 if (i in (0, 3)) else -1) * 2.4
        p.line(ox, oy, ox + dx * st, 22 + s * dy * 1.2 + (dy * st if dx == 0 else 0) - (1 if st > 0 else 0), "#", 2 if view in (0, 4) else 1)
    p.ell(cx, cy, 5.6 if dx else 3.4, 3.2 if dx else 5, "#")
    if view in (2, 3):
        p.line(cx + 4, 12 + dy, 13, 7 + dy * 5, "#", 2); p.ascii(12, round(6 + dy * 5), T("##|#o##|####"))
        p.line(1, 13, 0, 18 + g); p.line(5, 17, 10, 17, "o")
    if view == 4: p.ascii(3, 11 + (f == 1), T(" o#oo#o| o####o| o#oo#o|o#o##o#o|o######o| o####o| o#oo#o|  o##o")); p.line(2, 14, 2, 19); p.line(13, 14, 13, 19)
    if view == 1: p.line(cx + 3, 11, 12, 5, "#", 2); p.ascii(11, 4, T("##| ###")); p.line(2, 16, 1, 21 + g)
    if view == 0: p.line(7, 16, 7 + g, 22, "#", 2); p.line(5, 13, 5, 18, "o"); p.line(10, 13, 10, 18, "o")
    y0 = 1 + (1 if f else 0)
    p.ascii(3, y0 + 5, T(" ######| #o##o#| #o##o#|  oooo|  ####"))
    p.ascii(4, y0 - 1, HELM[view][:6])
    hx, hy = 10, y0 + 8
    if view == 0: hx = 13
    if view == 4: hx = 13
    p.line(hx - dx * 6, hy - dy * 4, hx + dx * 5, hy + dy * 8 if view != 0 else 0)
    return p.rows()

def catapult(view, f):
    p = Pic(20, 20); dx, dy = V[view]; n = (-dy, dx); c = 9.5
    pt = lambda u, v: (c + dx * u + n[0] * v, c + dy * u + n[1] * v)
    for v in (-4.2, 4.2): p.line(*pt(-6.5, v), *pt(6.5, v)); p.line(*pt(-6.5, v * .8), *pt(6.5, v * .8))
    for u in (-5.5, 0, 6): p.line(*pt(u, -4.2), *pt(u, 4.2))
    for u in (-5, 5):                                          # wheels: a tread that turns
        for v in (-6.8, 6.8):
            for k in range(-3, 4):
                p.put(*pt(u + k, v), "o" if (k + f) % 3 == 0 else "#"); p.put(*pt(u + k, v * 1.16), "#"); p.put(*pt(u + k, v * 1.3), "#" if abs(k) < 3 else " ")
    arm = (6.5, 4, 1.5)[f]
    for w in (-.6, .4): p.line(*pt(-4.5, w), *pt(arm, w))
    q = pt(arm, 0); p.ell(*q, 3.2, 3.2); p.ell(*q, 1.9, 1.9, "o"); p.ell(*q, .9, .9)
    return p.rows()

def dragon(f):
    """Seen from above, 48 x 32, flying north; the wings beat."""
    p = Pic(48, 32); tip, drop = ((2, 10), (6, 17), (4, 4))[f]
    def tri(a, b, c, ch="#"):
        for y in range(32):
            for x in range(48):
                d = [(b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]), (c[0] - b[0]) * (y - b[1]) - (c[1] - b[1]) * (x - b[0]), (a[0] - c[0]) * (y - c[1]) - (a[1] - c[1]) * (x - c[0])]
                if all(v >= 0 for v in d) or all(v <= 0 for v in d): p.c[y][x] = ch
    el = (13, drop - 3)
    for a, b in ((tip, 8 + drop), (10, 11 + drop), (17, 24)): tri((22, 11), el, (a, min(29, b if a != tip else drop + 4)))
    tri(el, (tip, drop + 4), (10, min(28, 11 + drop))); tri(el, (10, min(28, 11 + drop)), (17, 23)); tri(el, (17, 23), (22, 11))
    for q in ((tip, drop + 4), (10, min(28, 11 + drop)), (17, 23)): p.line(*el, *q, "o")
    p.line(22, 11, *el, "#", 2)
    for y in range(8, 24): 
        w = 3 - abs(y - 14) / 5
        for x in range(24): 
            if 23.5 - x <= w: p.c[y][x] = "#"
    for y in range(22, 32): p.c[y][23] = "#"; p.c[y][22] = "#" if y < 27 else " "
    p.line(20, 31, 23, 28)
    for y, w in ((0, 1), (1, 2), (2, 3), (3, 3), (4, 3), (5, 2), (6, 2), (7, 2)):
        for x in range(24 - w, 24): p.c[y][x] = "#"
    p.line(20, 3, 18, 7); p.line(21, 4, 19, 8); p.c[3][21] = "o"
    for y in range(9, 23, 3): p.c[y][23] = "o"
    for row in p.c:
        for x in range(24): row[47 - x] = row[x]
    return p.rows()
def fog(f):
    """A tile of the poison cloud: smoke, a broken edge and half of the points inside."""
    puffs = [(x + math.cos(f * math.pi + k * 1.7) * .6, y + math.sin(f * math.pi + k * 1.7) * .6, r) for k, (x, y, r) in enumerate(((3.8, 6, 3.2), (8.6, 4.4, 3.4), (12.2, 7.2, 3), (3.8, 9, 2.7), (8.6, 8.6, 3.6)))]
    deep = lambda x, y: min(math.hypot(x - a, y - b) - r for a, b, r in puffs)
    return [[bool((x + 2 * y + f) % 5 if -1 < deep(x, y) <= 0 else deep(x, y) <= -1 and (x + y + f) % 2 == 0) for x in range(16)] for y in range(16)]

def bolt(view, f):
    p = Pic(8, 8); dx, dy = V[view]; c = 3.5
    p.ell(c + dx * 1.4, c + dy * 1.4, 2.2, 2.2); p.put(c + dx * 1.4, c + dy * 1.4, "o")
    for k in range(5): p.put(c - dx * (1 + k * .8) + dy * ((k + f) % 3 - 1) * .8, c - dy * (1 + k * .8) + dx * ((k + f) % 3 - 1) * .8)
    return p.rows()

def eight(fn): 
    v = [[fn(i, f) for f in range(3)] for i in range(5)]
    return v + [[flip(p) for p in v[i]] for i in (3, 2, 1)]

def boss_frames(name, base):
    """Three frames of a 48-pixel boss: jaw, chewing or rays."""
    h = 48; base = (base + [" " * 48] * h)[:h]; out = [base]
    for f in (1, 2):
        if name == "boss": out.append((base[:29] + [base[29]] * (2 * f) + base[29:])[:h])                 # jaw drops
        elif name == "goat": out.append(([" " * 48] * 1 + base[:27] + [r[f % 2 * 2:] + " " * (f % 2 * 2) if f == 1 else "  " + r[:-2] for r in base[28:]] + [" " * 48])[:h])
        else:
            rows = [list(r) for r in base]
            for y in range(48):
                for x in range(48):
                    d = math.hypot(x - 23.5, y - 15.5); a = (math.degrees(math.atan2(y - 15.5, x - 23.5)) + f * 10) % 30
                    if d > 14.6 and y < 30 and (y < 21 or abs(x - 23.5) > 11): rows[y][x] = "#" if 15.5 < d < 20 + f and (a < 5 or a > 25) else " "
            out.append(["".join(r) for r in rows])
    return out

def shot(kind):
    """What is thrown, 8 x 8 (the burst 12 x 16): [direction][frame]."""
    def pic(d, f):
        dx, dy = [(0, -1), (.7, -.7), (1, 0), (.7, .7), (0, 1), (-.7, .7), (-1, 0), (-.7, -.7)][d]; p = Pic(8, 8); c = 3.5
        L = lambda a, b, u, v, ch="#": p.line(c + dx * a - dy * b, c + dy * a + dx * b, c + dx * u - dy * v, c + dy * u + dx * v, ch)
        if kind == "arrow": L(-4, 0, 4, 0); L(3.6, 0, 1.6, 2); L(3.6, 0, 1.6, -2)
        elif kind == "spear": L(-4, 0, 4, 0); L(-4, 1, 1, 1); L(3.5, 0, .6, 2.4); L(.6, 2.4, .6, -2.4); L(.6, -2.4, 3.5, 0)
        elif kind == "axe":
            p.ascii(0, 0, [T("  ####|  ####|   ##|   ##|   ##|   ##|  ####|  ####"), T("    ##|   ####|   ####|  #####| #####|####|####| ##"),
                           T("|##    ##|##    ##|########|########|##    ##|##    ##"), T(" ##|####|####| #####|  #####|   ####|   ####|    ##")][d % 4])
        elif kind == "hammer":
            h = T(" ######| ######| ######|   ##|   ##|   ##|   ##|   ##")
            h = [x.ljust(8) for x in h]
            for _ in range(d // 2): h = ["".join(h[7 - y][x] for y in range(8)) for x in range(8)]
            return h
        elif kind == "orb": p.ell(c, c, 4, 4); p.ell(c, c, 2.6, 2.6, "o"); p.ell(c, c, 1 + (f == 1) * .7, 1 + (f == 1) * .7)
        elif kind == "boulder": p.ell(c, c, 4, 4); p.put(2 + f, 2, "o"); p.put(5, 4 + (f == 1), "o"); p.put(3, 5 - (f == 2), "o")
        elif kind == "flame": p.ascii(0, 0, [T("   #|  ##|  ### #| ######| ##o###|##oo###|##oo##| ####"), T("    #|   ##|# ###| #####| ###o##| ##oo###| ##oo##|  ####"), T("  #|  ##|  ####|  ####| ##o###| #ooo##| ##o##|  ###")][f])
        elif kind == "venom": p.ascii(0, 0, [T("   #|   ##|  ####| ##o###| #o####| ######|  ####"), T("|   ##|  ####| ######| #o####| ##o###|  ####|   ##"), T("   ##|  ####|  ####| ##o###| #o####|  ####|   #")][f])
        elif kind == "star": p.ascii(0, 0, [T("   ##|   ##|  ####|########|########|  ####|   ##|   ##"), T("##    ##|### ####| ######|  ####|  ####| ######|###  ###|##    ##"), T("   ##| # ## #|  ####|########|########|  ####| # ## #|   ##")][f])
        elif kind == "soul": p.ascii(0, 0, [T("   #|  ##|  ###| ##o##| #ooo#| ##o##|  ###|   #"), T("     #|   ##|  ###| ##o##| #ooo#| ##o##|  ###|  #"), T("  #|   ##|  ###| ##o##| #ooo#| ##o##|  ###|    #")][f])
        elif kind == "marker": p.ascii(0, 0, [T("##    ##|#      #||   ##|   ##||#      #|##    ##"), T("| ##  ##| #    #|   ##|   ##| #    #| ##  ##"), T("| ##  ##| #    #|   ##|   ##| #    #| ##  ##")][f])
        else:
            p = Pic(12, 16); a = (3, 5, 6)[f]
            for k in range(8):
                u, v = math.cos(k * .785 + f * .3), math.sin(k * .785 + f * .3); p.line(5.5 + u * a * .4, 7.5 + v * a * .4, 5.5 + u * a, 7.5 + v * a * 1.2)
            if f < 2: p.ell(5.5, 7.5, 2.6, 2.6); p.ell(5.5, 7.5, 1.2, 1.2, "o")
        return p.rows()
    v = [[pic(d, f) for f in range(3)] for d in range(8)]
    return v

SHOTS = ["arrow", "spear", "axe", "orb", "boulder", "flame", "venom", "star", "hammer", "puff", "marker", "soul"]
SPRITES = {k: eight(lambda v, f, k=k: human(k, v, f)) for k in ("wizard", "infantry", "archer", "mage")}
SPRITES["horse"] = eight(horse); SPRITES["catapult"] = eight(catapult); SPRITES["bolt"] = eight(bolt)
SPRITES.update({k: shot(k) for k in SHOTS})
SPRITES["dragon"] = [[dragon(f) for f in range(3)]] * 8
_v = [T(row) for row in ["     ##   # | #  #### ###| # ###### # | ###oooo### |  ##o##o### |  ###oo## # |   ###### # |    #oo#  # |    ####    |   #oooo#   |   ######   |   ######   |   ##o###   |  ###o####  |  ########  |   ##  ##   ",
    "############| #   ##   # | #  ####  # | # ###### # | ###oooo### |  ##o##o##  |   ##oo##   |   ######   |    #oo#    |   ######   |   #oooo#   |   ######   |   ##o###   |  ###o####  |  ########  |   ##  ##   "]]
POSES = [_v[0], _v[1], [r[::-1] for r in _v[0]]]                     # the wizard's triumph: staff on high, over his head, in the other hand
FALL = [T(row) for row in ["    ####    |   ######  #|  ###oooo ##|  ##o##o## #|  ###oooo#  | # ######  #|####oo#### #|## ######## |   #oooo#   |   ######   |   ######   |   ##o###   |   ##o###   |  ###o####  |  ########  |   ##  ##   ",
    "            |            |            |    ####    |   ######   |   #######  |  ###oooo#  |  ##o##o##  |  ###oooo# #|   ###### ##|  ########o#| ####oo#### | ## ######  |   ##o##### | ###o#######| ########## ",
    "            |            |            |            |            |            |            |   ####     |  ######    | ########## | ##oo#######| #o##o##oo##| ##oo###o###|  ##########|#  #########|############",
    "            |            |            |            |            |            |            |            |            |            |            |  ###   ### | #oo####### | ##o###o####|############|            "]]     # his death: struck, on his knees, bent, a heap of cloth
ORDER = ["wizard", "infantry", "archer", "mage", "horse", "catapult", "bolt", "boss"] + SHOTS + ["dragon"]
BANK = dict(wizard=0, infantry=0, archer=1, mage=1, horse=3, catapult=4, bolt=7, boss=6, dragon=6,
            axe=0, orb=4, venom=1, star=1, arrow=3, spear=3, boulder=7, flame=7, hammer=7, puff=7, marker=7, soul=7)
BASE = {7: 0x1B00}                                               # above the second screen
BOSSES = ["garmr", "starkadr", "julebukk", "gullveig", "jormungandr", "volundr", "baldr", "emperor"]
BOSSCOL = [71, 66, 66, 70, 68, 70, 70, 67]

# --- HUD: two rows of cells, 64 x 2 letters of 3 x 5 --------------------------------------
BLU, RED, MAG, GRN, CYA, YEL, WHI = range(1, 8)
def small(put, x, y, s, k=1):
    for i, ch in enumerate(s):
        for j, v in enumerate(FONT[ch]):
            for b in range(3):
                if v >> (2 - b) & 1:
                    for a in range(k * k): put(x + (i * 4 + b) * k + a % k, y + j * k + a // k)
RUNES = ["0C0A0C0808080808", "0814220814220808", "081C2A0808080808", "2236222A22222222", "08492A1C08080808"]
def hud(top, kind="A"):
    """(bitmap rows 192 x 256, attributes 24 x 32), the HUD at cell row TOP."""
    bm = [[0] * 256 for _ in range(192)]; at = [[7] * 32 for _ in range(24)]
    def put(x, y): bm[y][x] = 1
    def text(cx, r, s, col):
        small(put, cx * 8, (top + r) * 8 + 2, s)
        for i in range((len(s) + 1) // 2): at[top + r][cx + i] = 64 | col
    def bar(cx, r, n, full, col):
        for x in range(n * 8 - 2):
            for y in range(2, 7):
                if y in (2, 6) or x in (0, n * 8 - 3) or x < full: put(cx * 8 + x, (top + r) * 8 + y)
        for i in range(n): at[top + r][cx + i] = 64 | col
    text(0, 0, "SCORE", RED); text(3, 0, "000000", WHI); text(7, 0, " HIGH", RED); text(10, 0, "005000", WHI)     # a letter between word and number
    text(0, 1, "LIFE", RED); bar(2, 1, 5, 38, RED)
    text(7, 1, dict(A="GLOW", B="HUNT", C="PAGE").get(kind), YEL if kind == "A" else GRN); bar(9, 1, 5, 38, YEL if kind == "A" else GRN)
    for cx, k, pic in [(15, "life", HEART), (17, "soul", GHOST)] + [(20 + 2 * i, k, v) for i, (k, v) in enumerate(PICON.items())]:           # an icon and its number
        for y in range(8):
            for b in range(8):
                if pic[y].ljust(8)[b] == "#": put(cx * 8 + b, (top + 1) * 8 + y)
        at[top + 1][cx] = 64 | PCOL[k]; text(cx + 1, 1, " ", WHI)
    return bm, at

# seven wide: the number after them begins with the next cell
PICON = {k: T(v.replace(".", " ")) for k, v in dict(                    # in the order of the keys 1 to 6
    fire="...#...|..##...|..###..|.####.#|.######|###.###|##...##|.#####.", frost="...#...|##.#.##|..###..|.#.#.#.|..###..|##.#.##|...#...|.......",
    cloud="..###..|..#.#..|..#.#..|.#...#.|#..#..#|#######|#######|.#####.", dragon="#.....#|##...##|###.###|#######|#.###.#|..###..|...#...|..#.#..",
    twin=".#...#.|###.###|###.###|.#...#.|###.###|###.###|#.#.#.#|#.#.#.#", death=".#####.|#######|#..#..#|#..#..#|###.###|.#####.|.#.#.#.|.#.#.#.").items()}
FLAKE = T(".....#.....|....###....|##...#...##|.##..#..##.|..##.#.##..|....###....|..##.#.##..|.##..#..##.|##...#...##|....###....|.....#.....".replace(".", " "))         # the frost on its stone
HEART = T(".##.##.|#######|#..####|#.#####|.#####.|..###..|...#...|.......".replace(".", " "))
GHOST = T("   #    |  ###   | ## ##  | #   #  | # # #  | #   #  | ## ##  |  ###   ")
PCOL = dict(life=RED, soul=WHI, fire=RED, death=WHI, dragon=GRN, frost=CYA, cloud=YEL, twin=MAG)
SOLID, TALL, SPECIAL = 1, 2, 4
def picture(s): 
    r = [x.ljust(16)[:16] for x in s.split("|")]; return [[c == "#" for c in x] for x in (r + [" " * 16] * 16)[:16]]
def runestone(icon):
    g = [[False] * 16 for _ in range(16)]
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 7.5, y - 7.5); g[y][x] = 7 < d < 8.1 and (x + y) % 2 == 0
    pic, at = (FLAKE, 2) if icon == "frost" else (PICON[icon], 4)
    for y, row in enumerate(pic):
        for x, c in enumerate(row): g[y + at][x + at] = c == "#"
    return g
PARAPET = picture("####  ####  ####|#  #  #  #  #  #|#  ####  ####  #|#              #|################|#       #       |#       #       |#       #       |################|   #       #    |   #       #    |   #       #    |################| # # # # # # # #")
STAKES = picture("  #    #    #|  #    #    #| ###  ###  ###| # #  # #  # #| ###  ###  ###| # #  # #  # #|################|# # # ## # ## # #|################| # #  # #  # #| ###  ###  ###| # #  # #  # #| ###  ###  ###| # #  # #  # #")
SPIKES = picture("||  #       #|  #       #| ###     ###| # #     # #|      #       #|      #       #|     ###     ###|     # #     # #|  #       #|  #       #| ###     ###| # #     # #")
PLATE = picture("||  ## ## ## ##|  #          #|      #  #|  #    ##    #|  #   #  #   #|     #    #|  #   #  #   #|  #    ##    #|      #  #|  #          #|  ## ## ## ##")
SNARE = picture("||    # #  # #|   ##########|  ##  #  #  ##| ## #      # ##| #  #  ##  #  #|#### # ## # ####|#### # ## # ####| #  #  ##  #  #| ## #      # ##|  ##  #  #  ##|   ##########|    # #  # #")
BREAD = picture("|           ###|         ######|       ### ####|      #### ####|    ### ### ###|   #### ######|  ## ### ####| ### #######| #### #####| #########|  ######|   ###")
APPLE = picture("||        ##|       ## ##|       # ####|   ### ####|  ####.#####| ## ########| #  #########| # ##########| ############| ############|  ##########|   ########|    ### ##")
# name, picture, colour, dim colour, properties; after the thirteen tiles of scenery.py
EXTRA = [("parapet", PARAPET, WHI, CYA, SOLID), ("stakes", STAKES, YEL, GRN, SOLID), ("spikes", SPIKES, RED, MAG, SPECIAL), ("plate", PLATE, CYA, BLU, SPECIAL), ("snare", SNARE, WHI, CYA, SPECIAL),
         ("bread", BREAD, YEL, 64 | YEL, SPECIAL), ("apple", APPLE, RED, 64 | RED, SPECIAL)] + [(k, runestone(k), PCOL[k], 64 | PCOL[k], SPECIAL) for k in PICON] + [(f"fog{f}", fog(f), YEL, 64 | YEL, 0) for f in (0, 1)]
TID = {e[0]: 13 + i for i, e in enumerate(EXTRA)}
def base(out, cols, rows, scene):
    argv = sys.argv; sys.argv = ["scenery.py", out, str(cols), str(rows), scene, "none", "0"]
    try: return runpy.run_path(os.path.join(HERE, "scenery.py"))
    finally: sys.argv = argv

def pack(pic, s, W):
    h, w = len(pic), len(pic[0]); out = bytearray()
    ink = lambda x, y: 0 <= y < h and 0 <= x < w and pic[y][x] != " "
    for y in range(h):
        d = m = 0
        for x in range(W * 8):
            sx = x - s - 1
            d = d * 2 + (0 <= sx < w and pic[y][sx] == "#"); m = m * 2 + (not any(ink(sx + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1)))
        for b in range(W - 1, -1, -1): out += bytes(((m >> b * 8) & 255, (d >> b * 8) & 255))
    return out
