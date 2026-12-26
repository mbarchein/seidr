#!/usr/bin/env python3
"""Artwork of the second engine test: 12 x 16 figures in eight directions with
three frames (stand, left step, right step), HUD in a 3 x 5 font.
art12.py OUT ROWS SCENE HUD   (OUT/*.bin, *.inc); also imported by sketches12.
Directions: 0 north, clockwise. 5-7 are 3-1 mirrored.
"""
import math, os, random, runpy, sys
HERE = os.path.dirname(os.path.abspath(__file__))

FONT = {k: [int(c) for c in v] for k, v in dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", (
 "25755 65656 34443 65556 74647 74644 34553 55755 72227 11152 55655 44447 57755 65555 25552 65644 25563 65655 34216 72222 "
 "55557 55552 55775 55255 55222 71247 75557 26227 71747 71717 55711 74717 74757 71122 75757 75717").split())).items()}
FONT.update({" ": [0] * 5, "-": [0, 0, 7, 0, 0], ".": [0, 0, 0, 0, 2], "/": [1, 1, 2, 4, 4], "x": [0, 5, 2, 5, 0], ":": [0, 2, 0, 2, 0]})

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
def cloud(f):
    p = Pic(12, 16)
    for k, (x, y, rr) in enumerate(((3.5, 5, 3.4), (8, 4.5, 3.4), (5.5, 9, 4.4), (8.5, 11, 3), (3, 11.5, 2.8))):
        a = f * 2.1 + k; p.ell(x + math.cos(a) * .9, y + math.sin(a) * .9, rr, rr)
    for y in range(16):
        for x in range(12):
            if p.c[y][x] == "#" and ((x * 3 + y * 5 + f * 4) % 7 < 2 or (x + y + f) % 4 == 0): p.c[y][x] = "o"
    return p.rows()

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
        elif kind == "marker": p.ascii(0, 0, [T("##    ##|#      #||   ##|   ##||#      #|##    ##"), T("| ##  ##| #    #|   ##|   ##| #    #| ##  ##"), T("| ##  ##| #    #|   ##|   ##| #    #| ##  ##")][f])
        else:
            p = Pic(12, 16); a = (3, 5, 6)[f]
            for k in range(8):
                u, v = math.cos(k * .785 + f * .3), math.sin(k * .785 + f * .3); p.line(5.5 + u * a * .4, 7.5 + v * a * .4, 5.5 + u * a, 7.5 + v * a * 1.2)
            if f < 2: p.ell(5.5, 7.5, 2.6, 2.6); p.ell(5.5, 7.5, 1.2, 1.2, "o")
        return p.rows()
    v = [[pic(d, f) for f in range(3)] for d in range(8)]
    return v

SHOTS = ["arrow", "spear", "axe", "orb", "boulder", "flame", "venom", "star", "hammer", "puff", "marker"]
SPRITES = {k: eight(lambda v, f, k=k: human(k, v, f)) for k in ("wizard", "infantry", "archer", "mage")}
SPRITES["horse"] = eight(horse); SPRITES["catapult"] = eight(catapult); SPRITES["bolt"] = eight(bolt)
SPRITES.update({k: shot(k) for k in SHOTS})
SPRITES["cloud"] = [[cloud(f) for f in range(3)]] * 8; SPRITES["dragon"] = [[dragon(f) for f in range(3)]] * 8
ORDER = ["wizard", "infantry", "archer", "mage", "horse", "catapult", "bolt", "boss"] + SHOTS + ["cloud", "dragon"]
BANK = dict(wizard=0, infantry=0, archer=1, mage=1, horse=3, catapult=4, bolt=7, boss=6, dragon=6, cloud=7,
            axe=0, orb=0, venom=1, star=1, arrow=3, spear=3, boulder=7, flame=7, hammer=7, puff=7, marker=7)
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
def hud(kind, boss, top, phase=3):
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
    text(0, 0, "SCORE", RED); text(3, 0, " 013750", WHI); text(7, 0, "HIGH", RED); text(10, 0, " 050000", WHI); text(14, 0, f"STAGE {phase}", YEL)
    text(0, 1, "LIFE", RED); bar(2, 1, 5, 27, RED)
    text(8, 1, dict(A="GLOW", B="HUNT", C="PAGE").get(kind), YEL if kind == "A" else GRN); bar(10, 1, 5, 21, YEL if kind == "A" else GRN); text(16, 1, "SOULS 24", CYA)
    for i, (k, pic) in enumerate(PICON.items()):
        cx = 20 + i * 2
        for y in range(8):
            for b in range(8):
                if pic[y].ljust(8)[b] == "#": put(cx * 8 + b, (top + 1) * 8 + y)
        at[top + 1][cx] = 64 | PCOL[k]; text(cx + 1, 1, "1", WHI)
    if boss: text(18, 0, boss, MAG); n = 18 + (len(boss) + 2) // 2; bar(n, 0, 32 - n, (32 - n) * 5, MAG)
    else: text(18, 0, "THE FROZEN PASS", CYA)
    return bm, at

PICON = {k: T(v) for k, v in dict(
    fire="   #    |   ##   | # ##   | ####  #| ##.## #|###..###|##...## | ##### ", death=" ###### |########|#  ##  #|#  ##  #|### ####| ###### | # ## # | # ## # ",
    dragon="#      #|##    ##|### ####|########|# #### #|  ####  |   ##   |   #  # ", frost="#  ##  #| # ## # |  ####  |########|########|  ####  | # ## # |#  ##  #",
    cloud="  ###   | #####  |####### |########| ###### |  # # # | # # #  |  # #   ", twin=" #    # |###  ###|###  ###| #    # |###  ###|###  ###|# #  # #|# #  # #").items()}
PCOL = dict(fire=RED, death=WHI, dragon=GRN, frost=CYA, cloud=YEL, twin=MAG)
SOLID, TALL, SPECIAL = 1, 2, 4
def picture(s): 
    r = [x.ljust(16)[:16] for x in s.split("|")]; return [[c == "#" for c in x] for x in (r + [" " * 16] * 16)[:16]]
def runestone(icon):
    g = [[False] * 16 for _ in range(16)]
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 7.5, y - 7.5); g[y][x] = 7 < d < 8.1 and (x + y) % 2 == 0
    for y, row in enumerate(PICON[icon]):
        for x, c in enumerate(row): g[y + 4][x + 4] = c == "#"
    return g
PARAPET = picture("####  ####  ####|#  #  #  #  #  #|#  ####  ####  #|#              #|################|#       #       |#       #       |#       #       |################|   #       #    |   #       #    |   #       #    |################| # # # # # # # #")
STAKES = picture("  #    #    #|  #    #    #| ###  ###  ###| # #  # #  # #| ###  ###  ###| # #  # #  # #|################|# # # ## # ## # #|################| # #  # #  # #| ###  ###  ###| # #  # #  # #| ###  ###  ###| # #  # #  # #")
SPIKES = picture("||  #       #|  #       #| ###     ###| # #     # #|      #       #|      #       #|     ###     ###|     # #     # #|  #       #|  #       #| ###     ###| # #     # #")
PLATE = picture("||  ## ## ## ##|  #          #|      #  #|  #    ##    #|  #   #  #   #|     #    #|  #   #  #   #|  #    ##    #|      #  #|  #          #|  ## ## ## ##")
SNARE = picture("||    # #  # #|   ##########|  ##  #  #  ##| ## #      # ##| #  #  ##  #  #|#### # ## # ####|#### # ## # ####| #  #  ##  #  #| ## #      # ##|  ##  #  #  ##|   ##########|    # #  # #")
HORN = picture("|             ##|            # #|           #  #|          ## ##|  ####   ## ##| #    ### ###| # ##  ## ##| ##  #### ##|  ###  ####| #   ###| #  ## #|    #   #|   #    ##")
APPLE = picture("||        ##|       ## ##|       # ####|   ### ####|  ####.#####| ## ########| #  #########| # ##########| ############| ############|  ##########|   ########|    ### ##")
# name, picture, colour, dim colour, properties; after the thirteen tiles of art.py
EXTRA = [("parapet", PARAPET, WHI, CYA, SOLID), ("stakes", STAKES, YEL, GRN, SOLID), ("spikes", SPIKES, RED, MAG, SPECIAL), ("plate", PLATE, CYA, BLU, SPECIAL), ("snare", SNARE, WHI, CYA, SPECIAL),
         ("horn", HORN, YEL, 64 | YEL, SPECIAL), ("apple", APPLE, RED, 64 | RED, SPECIAL)] + [(k, runestone(k), PCOL[k], 64 | PCOL[k], SPECIAL) for k in PICON]
TID = {e[0]: 13 + i for i, e in enumerate(EXTRA)}
PROPS = [0, 0, SOLID | TALL, SOLID, 0, 0, SOLID | TALL, 0, SOLID, SOLID | TALL, SOLID, 0, 0] + [e[4] for e in EXTRA]
def feature(m):
    """Lay parapets with their guards, obstacles, traps and finds over the map M (64 x 16).
    Returns the guards: a byte a row, 16 * column + type (1 lancer, 2 archer, 3 mage) or 255."""
    r = random.Random(11); posts = [255] * 64; T_ = TID; found = ["horn", "frost", "fire", "apple", "twin", "cloud", "death", "horn", "dragon"]
    floor = lambda y: 7 if y < 16 else 0
    for k, y in enumerate(range(60, 2, -5)):
        lo, hi = 3, 12; c = r.randrange(lo, hi - 2)
        for yy in range(y - 1, y + 2):
            for x in range(lo - 1, hi + 2): m[yy * 16 + x] = floor(yy)
        for x in range(c, c + 3): m[y * 16 + x] = T_["parapet"]
        posts[y] = (c + 1) * 16 + (2, 1, 2, 3)[k % 4]
        side = [x for x in range(lo - 1, hi + 2) if x < c - 2 or x > c + 4]             # two free tiles beside it
        for x in side[:3] if k % 2 else side[-3:]: m[y * 16 + x] = T_["stakes"]
        free = [x for x in range(lo, hi + 1) if m[y * 16 + x] in (0, 7)]
        m[(y + 1) * 16 + r.choice(free)] = T_["spikes"]; m[(y + 1) * 16 + c + 1] = T_["plate" if k % 2 else "snare"]
        m[(y - 1) * 16 + (c - 1 if k % 2 else c + 3)] = T_[found[k % len(found)]]
        yy = y - 2; x = r.randrange(lo, hi)
        if m[yy * 16 + x] in (0, 1, 7, 11, 12): m[yy * 16 + x] = T_["spikes" if k % 3 else "snare"]
    for y in range(64):                                                                  # one way through, always
        for x in (7, 8):
            if PROPS[m[y * 16 + x]] & SOLID and m[y * 16 + x] not in (T_["parapet"], T_["stakes"]): m[y * 16 + x] = floor(y)
    reach = walk(m); assert reach, "the map has no safe way up"
    return posts
def walk(m):
    """The wizard's feet (8 x 6) can go from the bottom to the top without touching a trap."""
    bad = lambda x, y: any(PROPS[m[(b % 1024) // 16 * 16 + a // 16]] & SOLID or m[(b % 1024) // 16 * 16 + a // 16] in (TID["spikes"], TID["plate"], TID["snare"]) for a in (x, x + 7) for b in (y, y + 5))
    todo = [(x, 1016) for x in range(0, 248, 2) if not bad(x, 1016)]; seen = set(todo)
    while todo:
        x, y = todo.pop()
        if y <= 0: return True
        for a, b in ((x + 2, y), (x - 2, y), (x, y - 2), (x, y + 2)):
            if 0 <= a <= 248 and b <= 1016 and (a, b) not in seen and not bad(a, b): seen.add((a, b)); todo.append((a, b))
    return False

def base(out, cols, rows, scene):
    argv = sys.argv; sys.argv = ["art.py", out, str(cols), str(rows), scene, "none", "0"]
    try: return runpy.run_path(os.path.join(HERE, "art.py"))
    finally: sys.argv = argv

def main():
    out, rows, scene, kind = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
    A = base(out, 32, rows, scene); boss = scene in BOSSES
    import bosses as BS
    shapes = dict(starkadr=BS.starkadr, gullveig=BS.gullveig, jormungandr=BS.serpent, volundr=BS.volundr, emperor=BS.emperor)
    old = dict(garmr=("boss", A["wolf"]), julebukk=("goat", A["goat"]), baldr=("child", A["child"]))
    bn = scene if boss else "garmr"
    SPRITES["boss"] = [[shapes[bn](f) for f in range(3)] if bn in shapes else boss_frames(old[bn][0], old[bn][1]())] * 8
    banks = {b: bytearray() for b in (0, 1, 3, 4, 6, 7)}; ftab, types = [], []
    for name in ORDER:
        fr = SPRITES[name]; w, h = len(fr[0][0][0]), len(fr[0][0]); seen = {}; ptr = []
        widths = [(w + 2 + s + 7) // 8 for s in (0, 2, 4, 6)]; offs = [sum(widths[:i]) * h * 2 for i in range(4)]
        for d in range(8):
            for f in range(3):
                key = tuple(fr[d][f])
                if key not in seen:
                    seen[key] = 0xC000 + BASE.get(BANK[name], 0) + len(banks[BANK[name]])
                    for s, W in zip((0, 2, 4, 6), widths): banks[BANK[name]] += pack(fr[d][f], s, W)
                ptr.append(seen[key])
        ftab.append(" dw " + ",".join(map(str, ptr)))
        types.append(f" db {BANK[name]},{h},0,0,{','.join(map(str, widths))}\n dw {','.join(map(str, offs))}")
    for b, d in banks.items():
        assert len(d) + BASE.get(b, 0) <= 16384, (b, len(d)); open(f"{out}/bank{b}.bin", "wb").write(d or b"\0")
    print("sprite bytes by bank:", {b: len(d) for b, d in banks.items()})
    open(f"{out}/sprites.inc", "w").write("ftab:\n" + "\n".join(ftab) + "\n"); open(f"{out}/types.inc", "w").write("\n".join(types) + "\n")
    # colours: dim (outside the halo) and lit
    col = [c for _, c in A["TILES"]]; dim = {GRN: GRN, WHI: CYA, YEL: GRN, MAG: BLU, RED: MAG, CYA: BLU, BLU: BLU}
    t = bytearray(256)                                          # dim, lit (+32), properties (+64)
    for i, c in enumerate(col): t[i], t[32 + i] = dim[c], 64 | c
    for i, e in enumerate(EXTRA, 13): t[i], t[32 + i] = e[3], 64 | e[2]
    for i, v in enumerate(PROPS): t[64 + i] = v
    m = bytearray(open(f"{out}/map.bin", "rb").read()); posts = feature(m); open(f"{out}/map.bin", "wb").write(m)
    open(f"{out}/tiles.bin", "ab").write(b"".join(bytes(sum(b << (7 - i) for i, b in enumerate(map(int, row[k:k + 8])))) for e in EXTRA for row in e[1] for k in (0, 8)))
    open(f"{out}/tilecol12.bin", "wb").write(t)
    bm, at = hud(kind, {"emperor": "EMPEROR"}.get(scene, scene.upper()) if boss else None, rows, BOSSES.index(scene) + 1 if boss else 3)
    scr = bytearray(6912)
    for y in range(192):
        for c in range(32): scr[((y & 0xC0) << 5) | ((y & 7) << 8) | ((y & 0x38) << 2) | c] = sum(bm[y][c * 8 + b] << (7 - b) for b in range(8))
    for y in range(24):
        for x in range(32): scr[6144 + y * 32 + x] = at[y][x]
    open(f"{out}/panel.scr", "wb").write(scr)
    r = random.Random(7); mix = ["infantry", "archer", "horse", "infantry", "mage", "catapult", "infantry", "archer"] * 2
    if scene in SPRITES: mix = [scene] * 16
    if boss: mix = ["boss"] + ["infantry", "archer"] * 8
    HP = dict(infantry=1, archer=1, mage=2, horse=2, catapult=3); bw = len(SPRITES["boss"][0][0][0])
    L = ["objs:", f" db 0,122,{32 + rows * 8 * 3 // 4 // 2 * 2},0,1,0,0,240,0,0,0,0,0,0,0,0"]
    if scene == "crowd": mix = ["post", "post"] + mix
    for i, n in enumerate(mix[:16]):
        if n == "post": L.append(" db 255" + ",0" * 15); continue
        slow = {"infantry": 1, "archer": 1, "mage": 1, "catapult": 3}.get(n, 0); lim = (200 if bw == 48 else 184) if n == "boss" else 228 if n == "catapult" else 236
        x, y = (104, 40) if n == "boss" else (r.randrange(16, 220, 2), 32 + r.randrange(0, rows * 8 - 70, 2))
        L.append(f" db {ORDER.index(n)},{x},{y},{r.randrange(8) if n != 'boss' else 2},{r.randrange(4, 20)},{r.randrange(8)},{slow},{lim},{r.randrange(6, 20)},0,0,{HP.get(n, 0)},0,0,0,0")
    name = {"emperor": "EMPEROR"}.get(scene, scene.upper()); b0 = 18 + (len(name) + 2) // 2
    k = BOSSES.index(scene) if boss else 0
    open(f"{out}/scene.inc", "w").write("".join(f"{a} equ {b}\n" for a, b in dict(BOSSID=k + 1 if boss else 0, BOSSCOL=BOSSCOL[k] if boss else 0, BOSSW=(bw + 15) // 8, BARX=b0, BARN=32 - b0).items()))
    vec = [(round(256 * math.sin(a * math.pi / 8)), round(-256 * math.cos(a * math.pi / 8))) for a in range(16)]
    L.append("vec16:\n" + "\n".join(f" dw {x},{y}" for x, y in vec)); L.append("arc: db " + ",".join(str(k * (32 - k) // 6) for k in range(33)))
    L.append("posts: db " + ",".join(map(str, posts)))
    L.append("dfont: db " + ",".join(str(v << 1) for d in "0123456789" for v in FONT[d]))
    open(f"{out}/objs.inc", "w").write("\n".join(L) + "\n")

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
if __name__ == "__main__": main()
