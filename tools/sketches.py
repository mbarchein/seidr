#!/usr/bin/env python3
"""Sheets for the gallery, from the graphics of the game: sketches of the stages, sprites, poses, shots, tiles, bosses and
the measured grid. Run it after any change of the graphics, and then gallery.py.
"""
import math, os, random, runpy, struct, sys, zlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "gallery", "files")
sys.argv = ["scenery.py", os.path.join(ROOT, "prototype", "build", "sk"), "24", "20", "crowd", "none", "0"]
A = runpy.run_path(os.path.join(ROOT, "prototype", "tools", "scenery.py"))
sys.path.insert(0, os.path.join(ROOT, "prototype", "tools")); sys.dont_write_bytecode = True
import art as N12, stages as ST
SP = dict(A["SPRITES"]); half, from_ascii, tile = A["half"], A["from_ascii"], A["tile"]
BLK, BLU, RED, MAG, GRN, CYA, YEL, WHI = range(8); BR = 8
PAL = [(0, 0, 0), (0, 0, 205), (205, 0, 0), (205, 0, 205), (0, 205, 0), (0, 205, 205), (205, 205, 0), (205, 205, 205),
       (0, 0, 0), (0, 0, 255), (255, 0, 0), (255, 0, 255), (0, 255, 0), (0, 255, 255), (255, 255, 0), (255, 255, 255)]

def png(path, px, scale):
    h, w = len(px), len(px[0]); raw = bytearray()
    for r in px:
        line = b"".join(bytes(c) * scale for c in r); raw += (b"\0" + line) * scale
    ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w * scale, h * scale, 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(bytes(raw), 9)) + ch(b"IEND", b""))

def apng(path, frames, scale, delay):
    """Animated PNG from RGB pixel rows."""
    ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    h, w = len(frames[0]) * scale, len(frames[0][0]) * scale; seq = 0
    out = b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + ch(b"acTL", struct.pack(">II", len(frames), 0))
    for n, px in enumerate(frames):
        raw = b"".join((b"\0" + b"".join(bytes(c) * scale for c in r)) * scale for r in px); d = zlib.compress(raw, 9)
        out += ch(b"fcTL", struct.pack(">IIIIIHHBB", seq, w, h, 0, 0, delay, 1000, 0, 0)); seq += 1
        if n: out += ch(b"fdAT", struct.pack(">I", seq) + d); seq += 1
        else: out += ch(b"IDAT", d)
    open(path, "wb").write(out + ch(b"IEND", b""))

# --- bosses drawn with shapes ----------------------------------------------------
from bosses import starkadr, gullveig, serpent, volundr, emperor
three = lambda fn: [fn(f) for f in range(3)]
BOSS3 = {"garmr": (N12.boss_frames("boss", A["wolf"]()), WHI), "starkadr": (three(starkadr), RED), "julebukk": (N12.boss_frames("goat", A["goat"]()), RED), "gullveig": (three(gullveig), YEL),
         "jormungandr": (three(serpent), GRN), "volundr": (three(volundr), YEL), "baldr": (N12.boss_frames("child", A["child"]()), YEL), "emperor": (three(emperor), MAG)}
BOSS = {k: (v[0], c) for k, (v, c) in BOSS3.items()}

# --- more tiles --------------------------------------------------------------------
BARS = tile(lambda x, y: y in (0, 1, 14, 15) or x % 4 == 1)
FIRE = half("""

       #
      #
      ##
     ##
    ## #
    #  #
   ## #
   ## ##
   #  #
   ## #
    ###
  ######
 ##  ##
##  ##""")
TENT = half("""

       #
       #
      ##
      # 
     ## 
     #  
    ##  
    #  #
   ##  #
   #  ##
  ##  ##
  #  ###
 ##  ###
########""")
PILLAR = half("""
 #######
 #
  ######
   #  #
   #  #
   #  #
   #  #
   #  #
   #  #
   #  #
   #  #
   #  #
  ######
 #
 #######""")
STAKE = tile(lambda x, y: (x % 8 in (1, 6) and y > 3) or (y == 4 - min(x % 8 - 1, 6 - x % 8) and 1 <= x % 8 <= 6) or (y in (9, 12)))
BANNER = half("""
 #######
 #
 #    ##
 #   ##
 #  # ##
 #    #
 #    ##
 #   # #
 #  #  #
 #     #
 ##
  ##
    ##
     ##
      ##
       #""")
RUBBLE = tile(lambda x, y: (x * 5 + y * 11) % 29 == 0 and y > 4 or (y in (11, 14) and x % 5 < 3))
EX = {e[0]: (e[1], e[2]) for e in N12.EXTRA}
S1, S2 = A["sparse"](3, 1), A["sparse"](6, 2)
T = {".": (S1, GRN), ",": (S2, GRN), "F": (A["FIR"], GRN), "G": (A["GRAVE"], WHI), "R": (A["RUNE"], CYA), "K": (A["SKULL"], WHI),
     "W": (A["WALL"], MAG), "f": (A["FLOOR"], MAG), "~": (A["WATER"], BLU), "H": (A["ROOF"], RED), "c": (A["CANDLE"], YEL), "i": (A["ICE"], CYA),
     "B": (BARS, WHI), "*": (FIRE, YEL), "T": (TENT, YEL), "P": (PILLAR, WHI), "S": (STAKE, YEL), "b": (BANNER, RED), "r": (RUBBLE, RED),
     "w": (A["WALL"], BLU), "g": (A["FLOOR"], BLU), "p": (A["FLOOR"], YEL), "q": (A["WALL"], YEL), "e": (S1, YEL), "x": (S1, RED), "o": (A["FLOOR"], RED), "O": (A["WALL"], RED),
     **dict(zip("123456789!$%&", EX.values()))}
# obstacles, traps and finds of each stage: tile, column, row; the digit row 1 is a parapet with its guard
LAID = [[("1", 4, 5), ("3", 10, 7), ("5", 5, 8), ("7", 12, 2)], [("1", 9, 5), ("2", 4, 7), ("3", 11, 8), ("8", 3, 2)], [("1", 2, 4), ("2", 11, 6), ("5", 10, 9), ("$", 13, 2)], [("1", 10, 7), ("4", 9, 9), ("3", 5, 8), ("9", 3, 6)],
        [("1", 3, 5), ("3", 9, 9), ("4", 11, 7), ("!", 13, 4)], [("1", 6, 6), ("2", 11, 4), ("3", 5, 9), ("6", 2, 8)], [("1", 9, 6), ("5", 5, 9), ("4", 10, 8), ("%", 3, 4)], [("1", 5, 6), ("2", 11, 6), ("3", 9, 9), ("&", 12, 3)]]
def lay(rows, n):
    g = [list(x) for x in rows]
    for k, x, y in LAID[n]:
        for a in range(3 if k in "12" else 1): g[y][x + a] = k
    return ["".join(x) for x in g], (LAID[n][0][1] * 16 + 18, LAID[n][0][2] * 16 - 12)

def widen(rows):
    """12 x 10 tile sketches to the 16 x 11 window: more floor in the middle."""
    out = []
    for r_ in rows:
        mid = r_[4:8]; mid = "".join(c if c not in "KRGPcib*HT" else mid[(k + 1) % 4] if mid[(k + 1) % 4] not in "KRGPc*HT" else r_[5] for k, c in enumerate(mid))
        out.append(r_[:6] + mid + r_[6:])
    return out + [out[-3]]
def facing(x, y, wx, wy):
    return round(math.degrees(math.atan2(wx - x, y - wy)) / 45) % 8
def scene(rows, objs, light=(4.6, 7.8), circle=None, fire=(), guard=None):
    w, h = len(rows[0]) * 16, len(rows) * 16
    bit = [[0] * w for _ in range(h)]; at = [[0] * (w // 8) for _ in range(h // 8)]
    for j, r in enumerate(rows):
        assert len(r) * 16 == w, r
        for i, k in enumerate(r):
            t, c = T[k]
            for y in range(16):
                for x in range(16): bit[j * 16 + y][i * 16 + x] = int(t[y][x])
            for a in (0, 1):
                for b in (0, 1): at[j * 2 + a][i * 2 + b] = c
    if circle:
        cx, cy, r = circle
        pts = [(cx + r * .86 * math.cos(math.radians(90 + 144 * k)), cy + r * .86 * math.sin(math.radians(90 + 144 * k))) for k in range(6)]
        def dot(x, y):
            x, y = round(x), round(y)
            if 0 <= x < w and 0 <= y < h: bit[y][x] = 1; at[y // 8][x // 8] = RED
        for d in range(720): dot(cx + r * math.cos(d / 114.6), cy + r * math.sin(d / 114.6)); dot(cx + r * .88 * math.cos(d / 114.6), cy + r * .88 * math.sin(d / 114.6))
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            for k in range(200): dot(x0 + (x1 - x0) * k / 199, y0 + (y1 - y0) * k / 199)
    rows = rows; objs = [(n, x + 32 if n in BOSS else x * 4 // 3, y) for n, x, y in objs[:-1] + [("infantry", 30, 124), ("wizard", 90, 136)]]
    if guard: objs.insert(0, ("guard", *guard))
    wiz = [o for o in objs if o[0] == "wizard"][0]
    for k, (name, x, y) in enumerate(objs):
        d = 0 if name == "wizard" else 4 if name == "guard" else facing(x, y, wiz[1], wiz[2]) if name != "bolt" else (facing(wiz[1], wiz[2], x, y))
        pic = BOSS[name][0] if name in BOSS else N12.SPRITES["archer" if name == "guard" else name][d][k % 3]
        ph, pw = 12 if name == "guard" else len(pic), len(pic[0])
        px = lambda i, j: 0 <= j < ph and 0 <= i < pw and pic[j][i] != " "
        for j in range(-1, ph + 1):
            for i in range(-1, pw + 1):
                if 0 <= y + j < h and 0 <= x + i < w and any(px(i + a, j + b) for a in (-1, 0, 1) for b in (-1, 0, 1)):
                    bit[y + j][x + i] = int(px(i, j) and pic[j][i] == "#")
    lights = [(wiz[1] / 8 + 1, wiz[2] / 8 + 1, 1)] + [(a / 8, b / 8, .55) for a, b in ((a * 4 / 3 if 48 < a < 144 else a + (64 if a >= 144 else 0), b) for a, b in fire)]
    for j in range(h // 8):
        for i in range(w // 8):
            d = min(math.hypot(i + .5 - a, j + .5 - b) / k for a, b, k in lights); c = at[j][i]
            if light: at[j][i] = c + BR if d < light[0] else c if d < light[1] else {GRN: GRN, WHI: CYA, YEL: GRN, MAG: BLU, RED: MAG}.get(c, c)
            else: at[j][i] = c + BR
    for name, x, y in objs:
        if name in BOSS:
            for j in range(y // 8, (y + len(BOSS[name][0]) + 7) // 8):
                for i in range(x // 8, (x + len(BOSS[name][0][0]) + 7) // 8):
                    if 0 <= j < h // 8 and 0 <= i < w // 8: at[j][i] = BOSS[name][1] + BR
        if name == "bolt":
            for j in range(y // 8, (y + 15) // 8):
                for i in range(x // 8, (x + 15) // 8): at[j][i] = YEL + BR
    return [[PAL[at[y // 8][x // 8] if bit[y][x] else 0] for x in range(w)] for y in range(h)]

PH = [
 ("Stage 1: the fortress dungeons", "Cells, candles and walls. Boss: Garmr.",
  ["WWWWWWWWWWWW", "WfffffffffffW"[:11] + "W", "BffffffffffB", "WcffffffffcW", "BffffffffffB", "WWWffKfffWWW", "BffffffffffB", "WcffffRfffcW", "BffKfffffffB", "WffffffffffW"],
  [("garmr", 72, 8), ("infantry", 32, 64), ("infantry", 136, 72), ("archer", 144, 104), ("bolt", 92, 80), ("wizard", 88, 120)], None, [(24, 56), (168, 56), (24, 120), (168, 120)]),
 ("Stage 2: the burning village", "Houses in flames and rubble. Boss: Starkaðr.",
  ["HH*eeeeee*HH", "HHreeeeeerHH", "e*eeeeeeeee*", "reeeeeeeeere", "HHeeeeeeeeHH", "H*eeeeeeee*H", "eeeeeeKeeeer", "ereeeeeeeeee", "HHeeeeeeeeHH", "H*eeeeeeeeH*"],
  [("starkadr", 72, 8), ("infantry", 40, 56), ("horse", 128, 64), ("infantry", 48, 104), ("archer", 144, 112), ("bolt", 88, 72), ("wizard", 88, 128)], None, [(40, 8), (152, 8), (24, 40), (184, 40), (24, 88), (168, 88), (24, 152), (184, 152)]),
 ("Stage 3: the coven woods", "A ritual clearing with a circle drawn on the ground. Boss: Julebukk, the he-goat.",
  ["FF,.,..,.,FF", "F,...,..,.,F", "FF.,.....,FF", "F.c......c.F", "F,........,F", "FF........FF", "F.c......c.F", "F,..,...,..F", "FF.,.,...,FF", "FFF,....,FFF"],
  [("julebukk", 72, 0), ("mage", 32, 56), ("mage", 144, 56), ("infantry", 56, 104), ("bolt", 92, 64), ("wizard", 88, 128)], (96, 84, 40), [(40, 56), (152, 56), (40, 104), (152, 104)]),
 ("Stage 4: the stave church and its graveyard", "Graves, planks and candlesticks. Boss: Gullveig.",
  ["qqqpppppp" + "qqq", "qcppppppppcq", "qqppppppppqq", "qqqqppppqqqq", "eGeGeeeeGeGe", "eeeeeeeeeeee", "GeGeeeeeeGeG", "eeeKeeeeeeee", "eGeGeeeeGeGe", "eeeeeeeReeee"],
  [("gullveig", 72, 0), ("mage", 40, 72), ("infantry", 136, 72), ("archer", 152, 104), ("infantry", 24, 112), ("bolt", 92, 72), ("wizard", 88, 128)], None, [(24, 24), (168, 24)]),
 ("Stage 5: the frozen fjord", "Brittle ice between stretches of water. Boss: Jörmungandr.",
  ["~~~~~~~~~~~~", "~~~~~~~~~~~~", "~~~~~~~~~~~~", "~iiiiiiiiii~", "~iiii~iiiii~", "~~iiiiiiii~~", "~iiiRiiiiii~", "~iiiiii~iii~", "~~iiiiiiiii~", "~iiiiiiiii~~"],
  [("jormungandr", 64, 0), ("archer", 24, 64), ("infantry", 136, 72), ("horse", 144, 104), ("infantry", 48, 96), ("bolt", 92, 72), ("wizard", 88, 128)], None, []),
 ("Stage 6: the siege camp", "Tents, palisades and war machines. Boss: Völundr.",
  ["SSSeeeeeeSSS", "eeeeeeeeeeee", "TeeeeeeeeeeT", "eeeeeeeeeeee", "T*eeeeeeee*T", "eeeeeeeeeeee", "TeeeereeeeeT", "SSSeeeeeeSSS", "eeeeeeeeeeee", "Te*eeeeeeeeT"],
  [("volundr", 64, 0), ("catapult", 24, 40), ("catapult", 144, 40), ("infantry", 48, 80), ("horse", 128, 76), ("archer", 32, 112), ("bolt", 92, 72), ("wizard", 88, 128)], None, [(24, 72), (168, 72), (40, 152)]),
 ("Stage 7: the sanctuary of light", "White columns and candles. Boss: Baldr, the child.",
  ["PppppppppppP", "PpppppppppcP"[:10] + "pP", "PppppppppppP", "pcppppppppcp", "PppppppppppP", "pppppppppppp", "PcppppppppcP", "pppppRpppppp", "PppppppppppP", "pppppppppppp"],
  [("baldr", 72, 0), ("mage", 32, 64), ("mage", 144, 64), ("infantry", 48, 104), ("bolt", 60, 60), ("bolt", 124, 60), ("wizard", 88, 128)], None, [(96, 24), (24, 56), (168, 56), (24, 104), (168, 104)]),
 ("Stage 8: the imperial citadel", "Banners, red walls and mounted guards. Boss: the emperor.",
  ["OObOoooObOOO"[:12], "OooooooooooO", "bccooooooccb", "OooooooooooO", "OOooooooooOO", "booooooooooo"[:11] + "b", "OcoooooooocO", "OoooKooooooO", "OOooooooooOO", "OooooooooooO"],
  [("emperor", 72, 8), ("horse", 32, 56), ("horse", 136, 56), ("mage", 40, 104), ("infantry", 136, 104), ("bolt", 92, 72), ("wizard", 88, 128)], None, [(32, 40), (160, 40), (24, 104), (168, 104)]),
]
FONT = A["FONT"]
for _k, _v in {"6": "0E10101E11110E", "9": "0E11110F01010E", "Q": "0E11111115120D", "W": "11111115151B11"}.items():
    FONT[_k] = [int(_v[i:i + 2], 16) for i in range(0, 14, 2)]
def label(px, x, y, s, col, k=1):
    for i, ch in enumerate(s):
        if ch == "x": g = [0, 0, 17, 10, 4, 10, 17]
        else: g = FONT.get(ch, [0] * 7)
        for j, v in enumerate(g):
            for b in range(5):
                if v >> (4 - b) & 1:
                    for a in range(k):
                        for c in range(k):
                            yy, xx = y + j * k + a, x + (i * 6 + b) * k + c
                            if 0 <= yy < len(px) and 0 <= xx < len(px[0]): px[yy][xx] = col

def main():
    items = []
    def out(name, px, scale, **kw): png(os.path.join(OUT, name), px, scale); items.append(dict(file="files/" + name, w=len(px[0]), h=len(px), **kw))
    HUDN = ["GARMR", "STARKADR", "JULEBUKK", "GULLVEIG", "JORMUNGANDR", "VOLUNDR", "BALDR", "EMPEROR"]
    for n, (title, desc, rows, objs, circle, fire) in enumerate(PH):
            cir = circle and (128, 84, 44)
            g, guard = lay(widen(rows), n); px = scene(g, objs, circle=cir, fire=fire, guard=guard)
            bm, at = N12.hud(22)
            px += [[PAL[(at[y // 8][x // 8] & 7) + (8 if at[y // 8][x // 8] & 64 else 0)] if bm[y][x] else (0, 0, 0) for x in range(256)] for y in range(176, 192)]
            out(f"stage{n + 1}.png", px, 3, tab="stages", title=title, desc=desc)
    DARK, CELLC = (24, 18, 30), (38, 30, 46)
    def blit(px, pic, x0, y0, col, box=True):
        for y, r_ in enumerate(pic):
            for x, c in enumerate(r_):
                if c == "#": px[y0 + y][x0 + x] = PAL[col]
                elif c == "o": px[y0 + y][x0 + x] = (0, 0, 0)
                elif box: px[y0 + y][x0 + x] = CELLC
    def words(px, x, y, s, col=(235, 235, 235), k=1):
        def put(a, b):
            if 0 <= b < len(px) and 0 <= a < len(px[0]): px[b][a] = col
        N12.small(put, x, y, s, k)
    NAMES = dict(wizard="WIZARD", infantry="LANCER", archer="ARCHER", mage="RIVAL MAGE", horse="RIDER", catapult="CATAPULT", bolt="FIRE")
    COL = dict(wizard=14, infantry=12, archer=14, mage=11, horse=15, catapult=14, bolt=10)
    # every frame: directions across, types down
    W = 38 + 8 * 68; px = [[DARK] * W for _ in range(14 + sum(len(N12.SPRITES[k][0][0]) + 5 for k in NAMES))]
    for d, s in enumerate(("N", "NE", "E", "SE", "S", "SW", "W", "NW")): words(px, 62 + d * 68, 4, s, (79, 222, 222))
    y = 14
    for k in NAMES:
        words(px, 2, y + 3, NAMES[k].split()[-1] if k != "mage" else "MAGE")
        for d in range(8):
            for f in range(3): blit(px, N12.SPRITES[k][d][f], 38 + d * 68 + f * 21, y, COL[k])
        y += len(N12.SPRITES[k][0][0]) + 5
    out("troops.png", px, 3, tab="sprites", title="Every frame", desc="Eight directions of three frames: standing, left step, right step. Wizard and troops: 12×16 px. Rider: 16×24. Catapult: 20×20. Shot: 8×8.")
    def bossframe(f):
        px = [[DARK] * (76 * 4) for _ in range(62 * 2)]
        for k, (n, (p3, c)) in enumerate(BOSS3.items()):
            x, y = 6 + k % 4 * 76, 4 + k // 4 * 62; blit(px, p3[f], x, y, c + 8, False); words(px, x, y + 51, HUDN[k])
        return px
    fr = [bossframe(f) for f in (0, 1, 0, 2)]; apng(os.path.join(OUT, "bosses.png"), fr, 4, 220)
    items.append(dict(file="files/bosses.png", w=304, h=124, tab="sprites", title="The eight bosses", desc="Three frames each. 48×48 px, but for Jörmungandr and Völundr (64×48). They move in eight directions and always face the player."))
    S = 4; M = 16; px = [[(17, 13, 21)] * (256 * S + M * 2 + 8) for _ in range(192 * S + M * 2)]
    def rect(x0, y0, x1, y1, col, fill=None, t=2):
        for y in range(int(y0 * S), int(y1 * S)):
            for x in range(int(x0 * S), int(x1 * S)):
                if min(x - x0 * S, y - y0 * S, x1 * S - 1 - x, y1 * S - 1 - y) < t: px[M + y][M * 2 + x] = col
                elif fill: px[M + y][M * 2 + x] = fill
    rect(0, 0, 256, 192, (90, 80, 100), (30, 23, 38)); rect(0, 0, 256, 176, (232, 91, 232), (5, 4, 6), 3)
    for y in range(192 * S):
        for x in range(256 * S):
            if (x % (8 * S) == 0 or y % (8 * S) == 0) and px[M + y][M * 2 + x] in ((30, 23, 38), (5, 4, 6)):
                px[M + y][M * 2 + x] = (80, 66, 96) if (x % (16 * S) == 0 or y % (16 * S) == 0) else (40, 32, 50)
    for i in range(0, 32, 2): words(px, M * 2 + i * 8 * S + 3, 3, str(i), (180, 170, 190), 2)
    for j in range(0, 24, 2): words(px, 6, M + j * 8 * S + 3, str(j), (180, 170, 190), 2)
    bm, _ = N12.hud(22)
    for y in range(176 * S, 192 * S):
        for x in range(256 * S):
            if bm[y // S][x // S]: px[M + y][M * 2 + x] = (150, 140, 160)
    def item(pic, x, y, s, col, hit=None):
        for j, r_ in enumerate(pic):
            for i, c in enumerate(r_):
                if c == "#":
                    for a in range(S * S): px[M + (y + j) * S + a // S][M * 2 + (x + i) * S + a % S] = (170, 160, 180)
        w, h = len(pic[0]), len(pic); rect(x, y, x + w, y + h, col)
        if hit: a, b = hit; rect(x + (w - a) / 2, y + h - b - 3, x + (w + a) / 2, y + h - 3, (255, 60, 60), (110, 10, 20))
        words(px, M * 2 + x * S, M + (y + h) * S + 5, s, col, 3)
    Y, C, G = (233, 224, 74), (79, 222, 222), (90, 255, 90)
    item(BOSS["julebukk"][0], 104, 8, "BOSS 48x48", Y); item(N12.SPRITES["horse"][2][1], 32, 24, "RIDER 16x24", C); item(N12.SPRITES["infantry"][5][1], 184, 32, "LANCER 12x16", C)
    item(N12.SPRITES["catapult"][3][0], 32, 96, "CATAPULT 20x20", C); item(N12.SPRITES["archer"][7][2], 200, 104, "ARCHER 12x16", C); item(N12.SPRITES["wizard"][0][0], 122, 128, "WIZARD 12x16", G, (6, 8)); item(N12.SPRITES["bolt"][0][0], 124, 92, "8x8", Y)
    out("grid.png", px, 1, tab="grid", title="The game screen, measured", desc="Playfield of 256×176 px (32×22 cells, 16×11 tiles) and two rows of HUD in a 3×5 font. Bright line: 16×16 tile. Faint line: 8×8 colour cell. Red: the 6×8 px where the wizard can be hit.")
    # roses: every figure walks away from the middle in its eight directions
    def rose(n):
        px = [[(8, 6, 11)] * (4 * 96) for _ in range(2 * 104)]
        for k, name in enumerate(NAMES):
            x0, y0 = k % 4 * 96, k // 4 * 104; pic = N12.SPRITES[name][0][0]; w, h = len(pic[0]), len(pic)
            words(px, x0 + 48 - len(NAMES[name]) * 2, y0 + 97, NAMES[name])
            for d in range(8):
                a = math.radians(d * 45); g = 20 + n * 1.2
                blit(px, N12.SPRITES[name][d][(0, 1, 0, 2)[n // 2 % 4]], round(x0 + 48 + math.sin(a) * g - w / 2), round(y0 + 46 - math.cos(a) * g - h / 2), COL[name], False)
        return px
    apng(os.path.join(OUT, "roses.png"), [rose(n) for n in range(16)], 3, 100)
    items.append(dict(file="files/roses.png", w=384, h=208, tab="sprites", title="Walking in eight directions", desc="Every figure walks from the middle up, down, left, right and along the four diagonals."))
    # tiles that act, with their names
    names = dict(parapet="PARAPET", stakes="STAKES", spikes="SPIKES", plate="DART PLATE", snare="SNARE", bread="BREAD +8", apple="APPLE +16", fire="FIRE RING", death="SUDDEN DEATH", dragon="DRAGON", frost="FROST", cloud="POISON", twin="DOUBLE")
    names.update(fog0="CLOUD 1", fog1="CLOUD 2"); px = [[DARK] * (8 * 56) for _ in range(2 * 34)]
    cells = lambda pic: [["#" if v else "." for v in row] for row in pic]
    for k, e in enumerate(N12.EXTRA): x, y = k % 8 * 56, k // 8 * 34; blit(px, cells(e[1]), x + 20, y + 5, e[2] + 8, False); words(px, x + 28 - len(names[e[0]]) * 2, y + 24, names[e[0]])
    out("tiles.png", px, 3, tab="sprites", title="Obstacles, traps, food and powers", desc="The wizard cannot cross parapets or stakes. Spikes wound, the plate shoots two darts, the snare holds him. Bread and apple restore life. The six runes add one charge of their power. The two clouds are those of the poison.")
    # what each stage is made of
    px = [[DARK] * (92 + 13 * 20) for _ in range(8 * 21 + 3)]
    for k, s in enumerate(ST.STAGES):
        words(px, 3, 9 + k * 21, s[0])
        for i, (pic, col, _) in enumerate(s[2]): blit(px, cells(pic), 90 + i * 20, 3 + k * 21, col + 8, False)
    out("scenery.png", px, 3, tab="sprites", title="The thirteen tiles of each stage", desc="16×16 px, one ink each. The first one is bare ground.")
    # poses that are not of the walk, shots, and a house put together
    px = [[DARK] * 300 for _ in range(112)]
    def row(y, title, pics, step, x=4):
        words(px, x, y, title, (79, 222, 222))
        for i, (pic, col, name) in enumerate(pics): blit(px, pic, x + i * step, y + 9, col, False); words(px, x + i * step, y + 28, name)
    row(4, "TRIUMPH", [(p, 15, "") for p in N12.POSES], 20); row(4, "DEATH", [(p, 15, "") for p in N12.FALL], 20, 80)
    row(4, "PANEL: LIVES AND SOULS", [(N12.HEART, 10, ""), (N12.GHOST, 15, "")], 14, 184)
    col = dict(arrow=15, spear=15, axe=13, orb=11, boulder=14, flame=10, venom=12, star=14, hammer=15, puff=14, marker=10, soul=15)
    row(36, "SHOTS AND EFFECTS", [(N12.SPRITES[k][2][0], col[k], "BURST" if k == "puff" else k.upper()) for k in N12.SHOTS[:6]], 34); row(74, "", [(N12.SPRITES[k][2][0], col[k], "BURST" if k == "puff" else k.upper()) for k in N12.SHOTS[6:]], 34)
    words(px, 236, 40, "BURNING HOUSE", (79, 222, 222)); v = ST.STAGES[1][2]
    for j, line in enumerate(((7, 7, 7), (9, 9, 9), (6, 1, 6))):
        for i, k in enumerate(line): blit(px, cells(v[k][0]), 238 + i * 16, 50 + j * 16, v[k][1] + 8, False)
    out("poses.png", px, 3, tab="sprites", title="Triumph, death, shots and a house", desc="The wizard raises his staff when a boss falls, and falls himself in four poses. A house is made of four different tiles.")
    return items
if __name__ == "__main__":
    import json
    os.makedirs(OUT, exist_ok=True)
    json.dump(main(), open(os.path.join(ROOT, "gallery", "sketches.json"), "w"), ensure_ascii=False, indent=1)
