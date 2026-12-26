#!/usr/bin/env python3
"""Artwork of the engine test: tiles, sprites, panels -> build/gen/*.bin, *.inc.

Sprites are ASCII: '#' ink, 'o' black inside, ' ' transparent; a black outline
is added. A picture whose rows are half as wide as declared is mirrored.
"""
import os, random, sys

OUT = sys.argv[1]; COLS = int(sys.argv[2])
os.makedirs(OUT, exist_ok=True)

def mirror(rows): return [r.ljust(8)[:8] + r.ljust(8)[:8][::-1] for r in rows]

def over(rows, extra):
    """Paint the strings of extra {row: (column, text)} over the rows."""
    rows = [list(r) for r in rows]
    for y, items in extra.items():
        for x, s in (items if isinstance(items, list) else [items]):
            for i, ch in enumerate(s):
                if ch != " ": rows[y][x + i] = " " if ch == "." else ch
    return ["".join(r) for r in rows]

# 16 x 16: the renegade, hood and cloak, staff in the right hand
WIZARD = mirror("""
       #
      ##
     ###
     #oo
     #o#
     #oo
    ##oo
   ###o#
   # ###
   # ooo
     ###
    ##o#
    ##o#
    #o##
   ##o##
   ## ##""".split("\n")[1:])
WIZARD = over(WIZARD, {0: (12, " # "), 1: (12, "###"), 2: (12, " # "), **{y: (12, " # ") for y in range(3, 16)}, 8: (12, "## ")})

# infantry: helmet, round shield on the left, spear on the right
INFANTRY = mirror("""

      ##
     ###
     ###
     #oo
     ##o
      ##
    ## #
    ###o
    # ##
      oo
     ###
     ## 
     ## 
     #o 
    ### """.split("\n")[1:])
INFANTRY = over(INFANTRY, {0: (13, "#"), 1: (12, "###"), **{y: (13, "#") for y in range(2, 14)}, 8: (12, "##"),
    7: (1, " ### "), 9: (1, "#o#o#"), 10: (1, "#ooo#"), 11: (1, " ### ")})
INFANTRY = over(INFANTRY, {8: (1, "#ooo#")})

# archer: hood, longbow on the left with the arrow nocked
ARCHER = mirror("""

       #
      ##
     ###
     #oo
     ##o
      ##
     ###
     ###
     # #
      oo
     ###
     # #
      ##
      #o
     ###""".split("\n")[1:])
ARCHER = over(ARCHER, {2: (2, "##"), 3: (1, "#"), 4: (1, "#"), 5: (0, "#"), 6: (0, "#"), 7: (0, "######"), 8: (0, "#"), 9: (0, "#"), 10: (1, "#"), 11: (1, "#"), 12: (2, "##")})
ARCHER = over(ARCHER, {6: (11, "# #"), 7: (11, "###"), 8: (11, "##")})

# rival mage: antlers, long robe with a rune
MAGE = mirror("""
   #  #
   ## #
    ###
     ##
     ###
     #oo
     ##o
    ###o
   ###oo
  ## #o#
  #  #oo
     ##o
    ##o#
    ##oo
    ##o#
   #####""".split("\n")[1:])

# 16 x 24: rider and horse seen from the front, lance on the right
HORSE = mirror("""

      ##
     ###
     ###
     #oo
     ##o
      ##
    ## #
    ###o
    # ##
     ###
   # ooo
  ##o###
  ###o##
  ##o#o#
  ##o###
  ###o##
   ##oo#
   ## ##
   ##  #
   #   
   #   
   o   
  ##   """.split("\n")[1:])
HORSE = over(HORSE, {0: (13, "#"), 1: (12, "###"), **{y: (13, "#") for y in range(2, 12)}, 8: (12, "##")})

# 48 x 48: the goat; 32 x 40: the radiant child (halo, folded hands)
def goat():
    h = """
    ####
  ###oo##
 ##ooooo##
 #ooo##oo##
##oo####oo#
#oo##  #oo##
#oo#   ##oo#
#oo#    #oo#
#oo##   #ooo#
##oo#   ##oo#
 #oo##   #oo##
 ##oo##  #ooo#
  #ooo#  ##oo##
  ##oo##  #ooo#
   ##oo## #ooo##
    ##oo###oooo####
     ##oo##ooo#####
      ##o##oo######
  ###  ###########o
 #######o########o#
##ooo####o######o##
 ##oooo##ooo####o##
  ###oo##oooo###o##
    ####o#oo#o##o##
      ##o##ooo#####
       #oo#oo#o####
       ##o#######o#
        #oo#####oo#
        ##o####oo##
         #o####o###
         ##o###o###
          #o###o###
          ##o##o###
           #o##o##o
           #o##o#oo
           ##o###oo
            #o####o
            ##o###o
             #oo###
             ##oo#o
              ##ooo
              ####o
               ####
               #o##
               ##o#
                ###
                 ##
                  #""".split("\n")[1:]
    out = []
    for i, r in enumerate(h):
        r = (" " * 5 + r).ljust(24)[:24]; out.append(r + r[::-1])
    return out

def child():
    import math
    c = [[" "] * 48 for _ in range(48)]
    cx, cy = 23.5, 15.5
    for y in range(48):
        for x in range(48):
            d = math.hypot(x - cx, y - cy); a = math.degrees(math.atan2(y - cy, x - cx)) % 30
            if 12.4 < d < 14.2: c[y][x] = "#"
            elif d <= 12.4: c[y][x] = "o"
            elif 15.5 < d < (22 if a < 30 else 0) and (a < 5 or a > 25) and y < 30: c[y][x] = "#"
    body = """
        #######
      ###oo#o##
     ##oo#oo#oo
     #oo#oo#o##
     #o#oo#####
     #oo#######
     #o##ooo###
     #o#oo#oo##
     #o##ooo###
     #o########
     #oo#######
      #o#######
      #oo###oo#
       #oo####o
        ##oo###
          #oooo
       #####o##
      ########o
     #####o####
     ####oo##oo
    #####o##o##
    ####oo#o###
    ####o##o#o#
    ####o##o#o#
    #####o#o#o#
     #####o##o#
     ######o###
     ###o#####o
     ###o####o#
     ###o##o###
    ####o##o###
    ###oo##o###
    ###o###o###
    ###o##oo###
   ####o##o####
   ########o###
     oo#o##oo##
        ##  ###
       ###  ###""".split("\n")[1:]
    for i, r in enumerate(body):
        r = r.ljust(15)[:15]; r = r[:0] + r
        full = r + r[::-1]
        for x, ch in enumerate(full):
            if ch != " " and 6 + i < 48: c[6 + i][9 + x] = ch
    return ["".join(r) for r in c]

def blank(w, h): return [[" "] * w for _ in range(h)]
def rows(c): return ["".join(r) for r in c]

def catapult():
    """16 x 16, side view: bucket, arm, frame and two wheels."""
    return [r.ljust(16)[:16] for r in """
 ###
 #o##
 ####
    ##     ##
     ##   ##
      ## ##
       ###
      #####
     ## # ##
 ##############
 #oooooooooooo#
 ##############
  ####    ####
  #oo#    #oo#
  #oo#    #oo#
  ####    ####""".split("\n")[1:]]

def wolf():
    """Boss: head of the hound Garmr, 48 x 40."""
    half = """
   ##
   ###
   ####
   #o###
   #oo###
   #ooo###
   #ooo####
   #oooo####
   ##oooo#####
    #oooo#######
    ##ooo########
     #oo####o####
    #######ooo###
   #####o#########o#####
  ####o##########oo#####
   #######oooo####o#####
  ####o###o###o###oo####
 #######o##oo##o##oo####
  ########o####o###oo###
 ####o#####oooo####oo###
  #################oo###
   ####o###########oo###
  ####o######o####oo####
   ##########oo###oo###o
    ####o#####o###oo##oo
   ####o###########o#ooo
    ########o#######oooo
     ####o###oo#####oooo
      #######ooo#####ooo
     ####o###o#o######oo
      ######oo##oooo####
       #####oo##oo##oooo
        ####oo#ooo##oo##
        ####oooooo#ooo##
         ###oo#ooooooo#o
         ####o##oooooooo
          ###oo##oo#oo##
           #########o###
            ############
              #######o##""".split("\n")[1:]
    half = [r.ljust(24)[:24] for r in half]
    return [r + r[::-1] for r in half]

SPRITES = [("wizard", WIZARD), ("infantry", INFANTRY), ("archer", ARCHER), ("mage", MAGE),
           ("horse", HORSE), ("catapult", catapult()), ("boss", {"goat": goat, "child": child}.get(sys.argv[4], wolf)()),
           ("bolt", ["   ##   ", "  ####  ", " ##oo## ", " ##oo## ", "  ####  ", "   ##   ", "   ##   ", "   #    "])]

def shifted(pic, s):
    """(mask, data) byte pairs, one byte wider than the picture."""
    h, w = len(pic), len(pic[0]); W = w + 8; out = bytearray()
    for y in range(h):
        d = m = 0
        for x in range(W):
            px = lambda i, j: 0 <= j < h and 0 <= i < w and pic[j][i] != " "
            sx = x - s
            ink = 0 <= sx < w and pic[y][sx] == "#"
            cover = any(px(sx + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1))
            d = d * 2 + ink; m = m * 2 + (not cover)
        for b in range(W // 8 - 1, -1, -1):
            out += bytes(((m >> (b * 8)) & 255, (d >> (b * 8)) & 255))
    return bytes(out)

blob, inc = bytearray(), []
for name, pic in SPRITES:
    pic = [r.ljust(len(max(pic, key=len))) for r in pic]
    assert len({len(r) for r in pic}) == 1 and len(pic[0]) % 8 == 0, name
    inc.append(f"SPR_{name.upper()} EQU {len(blob)}")
    inc.append(f"SPR_{name.upper()}_W EQU {len(pic[0]) // 8 + 1}")
    inc.append(f"SPR_{name.upper()}_H EQU {len(pic)}")
    for s in (0, 2, 4, 6): blob += shifted(pic, s)
open(f"{OUT}/sprites.bin", "wb").write(blob)
open(f"{OUT}/sprites.inc", "w").write("\n".join(inc) + "\n")

# --- tiles 16x16 ---------------------------------------------------------
rnd = random.Random(13)
def tile(f): return [[1 if f(x, y) else 0 for x in range(16)] for y in range(16)]
def sparse(n, seed):
    r = random.Random(seed); pts = {(r.randrange(16), r.randrange(16)) for _ in range(n)}
    return tile(lambda x, y: (x, y) in pts)
def from_ascii(s): return [[c == "#" for c in r.ljust(16)[:16]] for r in (s.split("\n")[1:] + [""] * 16)[:16]]
def half(s): return [[c == "#" for c in r] for r in mirror((s.split("\n")[1:] + [""] * 16)[:16])]
FIR = half("""
       #
      ##
      #
     ##
    # ##
     ###
    ##
   ## ##
  #  ###
    ###
   ##  #
  ## ###
 #  ###
   ##  #
      ##
      ##""")
GRAVE = half("""

      ##
     #
    #  #
    # ##
    #  #
    #  #
    #
    #  #
    #
    # ##
    #
   #####
  # # #

""")
RUNE = from_ascii("""

    ########
   #        #
   #  #  #  #
   #  # ##  #
   #  ## #  #
   #  #  #  #
   #  #  #  #
   #  ####  #
   #  #  #  #
   #        #
   #        #
  ############
 # # # ## # # #
""")
SKULL = half("""


     ###
    #
   #  ##
   # ###
   #  ##
    #
     # #
     # #
      ##

  ##
    ##
  ##    """)
WALL = tile(lambda x, y: y % 8 == 0 or (x + (8 if y // 8 else 0)) % 16 == 0 or (x * 7 + y * 5) % 23 == 0)
FLOOR = tile(lambda x, y: (y == 0 and x % 2 == 0) or (x == 0 and y % 2 == 0) or (x, y) in ((5, 9), (11, 4)))
WATER = tile(lambda x, y: (y % 8 == 2 and (x + y) % 16 < 5) or (y % 8 == 3 and 5 <= (x + y - 1) % 16 < 8))
ROOF = tile(lambda x, y: (x + (4 if (y // 4) % 2 else 0)) % 8 in (0,) or y % 4 == 3)
CANDLE = half("""


      #
      ##
      ##
       #

     ###
     #
     # #
     # #
     #
     ###
    ####

""")
ICE = tile(lambda x, y: (x + 2 * y) % 32 == 3 or (x - y) % 16 == 9 and y > 7)
BLUE, RED, MAG, GRN, CYA, YEL, WHI = range(1, 8)
TILES = [(sparse(3, 1), GRN), (sparse(6, 2), GRN), (FIR, GRN), (GRAVE, WHI), (RUNE, CYA), (SKULL, WHI),
         (WALL, MAG), (FLOOR, MAG), (WATER, BLUE), (ROOF, RED), (CANDLE, YEL), (ICE, CYA), (sparse(4, 5), YEL)]
open(f"{OUT}/tiles.bin", "wb").write(b"".join(
    bytes(sum(b << (7 - i) for i, b in enumerate(map(int, r[k:k + 8])))
          for r in t for k in (0, 8)) for t, _ in TILES))
open(f"{OUT}/tilecol.bin", "wb").write(bytes(c for _, c in TILES))

# --- map: 64 tile rows, row 0 is the top (the end of the level) -------------
TW = COLS // 2; m = []
for r in range(64):
    zone = (63 - r) // 16           # 0 forest, 1 graveyard, 2 ice, 3 temple
    row = []
    for c in range(TW):
        edge = min(c, TW - 1 - c); x = rnd.random()
        wob = 1 + (r // 3 % 2)
        if zone == 0: t = 2 if edge < wob or (x < .08) else (1 if x < .4 else 0)
        elif zone == 1: t = 2 if edge < 1 else 3 if (r % 3 == 0 and c % 2 and edge < TW // 2 - 1) else 5 if x < .05 else 4 if x < .08 else 12 if x < .5 else 0
        elif zone == 2: t = 8 if edge < wob else 11 if x < .35 else 4 if x < .4 else 0
        else: t = 9 if edge < 1 else 6 if edge < 2 else 10 if (edge == 2 and r % 4 == 0) else 4 if x < .03 else 7
        row.append(t)
    m += row
open(f"{OUT}/map.bin", "wb").write(bytes(m))
open(f"{OUT}/tilecol_b.bin", "wb").write(bytes(c | 64 for _, c in TILES))
# --- objects of the scene: mixed crowd, one entry each -------------------------
WH = int(sys.argv[3]) * 8; scene = sys.argv[4]
IDX = {n: i for i, (n, _) in enumerate(SPRITES)}
crowd = ["infantry", "archer", "infantry", "horse", "bolt", "infantry", "mage", "infantry",
         "catapult", "bolt", "archer", "horse", "infantry", "bolt", "infantry", "archer"] * 2
if scene in ("boss", "goat", "child"): crowd = ["boss", "bolt", "bolt", "bolt", "mage", "mage"] + ["infantry"] * 26
if scene in IDX and scene != "boss": crowd = [scene] * 32
o = random.Random(5); lines = []; placed = []
for i, n in enumerate(crowd):
    pic = dict(SPRITES)[n]; w = len(pic[0]) + 8; h = len(pic)
    xl, yl = COLS * 8 - w, WH - h
    for _ in range(300):
        x = o.randrange(0, xl, 2); y = o.randrange(0, yl - 40, 2)
        if n == "boss": x, y = (xl // 16) * 8, 8
        if all(abs(x - a) > 20 or abs(y - b) > 22 for a, b in placed) and (n == "boss" or not (scene in ("boss", "goat", "child") and y < 62)): break
    placed.append((x, y))
    dx, dy = (0, 254 if False else 0) if n == "boss" else (0, 4) if n == "bolt" else (0, 4) if n == "horse" else (0, 2) if n == "catapult" else (o.choice((2, 254)), o.choice((0, 2)))
    lines.append(f" db {IDX[n]},{x},{y},{dx},{dy},{xl},{yl},0")
open(f"{OUT}/objs.inc", "w").write("\n".join(lines) + "\n")

# --- panel: the whole screen under and around the window --------------------------
PANEL = sys.argv[5]; XO = int(sys.argv[6]); WR = WH // 8
bm = [[0] * 256 for _ in range(192)]; at = [[7] * 32 for _ in range(24)]
FONT = {}
for k, v in {
 "A": "0E1111111F1111", "B": "1E11111E11111E", "C": "0E11101010110E", "D": "1E11111111111E", "E": "1F10101E10101F",
 "F": "1F10101E101010", "G": "0E11101711110F", "H": "1111111F111111", "I": "0E04040404040E", "J": "0702020202120C",
 "K": "11121418141211", "L": "1010101010101F", "M": "111B1515111111", "N": "11191513111111", "O": "0E11111111110E",
 "P": "1E11111E101010", "R": "1E11111E141211", "S": "0F10100E01011E", "T": "1F040404040404", "U": "1111111111110E",
 "V": "11111111110A04", "Y": "11110A04040404", "Z": "1F01020408101F", "0": "0E11131519110E", "1": "040C040404040E",
 "2": "0E11010204081F", "3": "1F02040201110E", "4": "02060A121F0202", "5": "1F101E0101110E", "7": "1F010204040404",
 "8": "0E11110E11110E", "X": "11110A040A1111", "/": "01010204081010", " ": "00000000000000"}.items():
    FONT[k] = [int(v[i:i + 2], 16) for i in range(0, 14, 2)]
def text(cx, cy, s, col):
    for i, ch in enumerate(s):
        for y, v in enumerate(FONT[ch]):
            for b in range(5): bm[cy * 8 + y][(cx + i) * 8 + 1 + b] = v >> (4 - b) & 1
        at[cy][cx + i] = 64 | col
RUNES = ["1010181C12141810", "0815221408142208", "1C2A490808080808", "4163554941414141", "0808492A1C080808"]  # five staves
def icon(cx, cy, n, col, on):
    for y in range(16):
        for x in range(16):
            v = y in (0, 15) or x in (0, 15)
            if 4 <= y < 12 and 4 <= x < 12: v = int(RUNES[n][(y - 4) * 2:(y - 4) * 2 + 2], 16) >> (11 - x) & 1
            bm[cy * 8 + y][cx * 8 + x] = int(v)
    for a in (0, 1):
        for b in (0, 1): at[cy + a][cx + b] = col | (64 if on else 0)
def bar(cx, cy, n, full, col):
    for x in range(n * 8):
        for y in range(1, 7): bm[cy * 8 + y][cx * 8 + x] = int(y in (1, 6) or x < full or x == n * 8 - 1)
    for i in range(n): at[cy][cx + i] = 64 | col
boss = {"boss": "GARMR", "goat": "JULEBUKK", "child": "BALDR"}.get(scene)
if PANEL == "A":                    # column on the right and a strip below
    text(25, 0, "SCORE", RED); text(25, 1, "013750", WHI); text(25, 3, "HI", RED); text(25, 4, "050000", WHI)
    for i in range(5): icon(25 + (i % 2) * 3, 6 + (i // 2) * 3, i, (YEL, CYA, WHI, GRN, MAG)[i], i == 0)
    text(25, 16, "SOULS", RED); bar(25, 17, 6, 31, CYA); text(25, 19, "STAGE 3", YEL)
    text(1, 21, "LUZ", YEL); bar(5, 21, 10, 57, YEL); text(17, 21, "LIFE", RED); bar(22, 21, 9, 50, RED)
    if boss: text(1, 23, boss, MAG); bar(10, 23, 21, 120, MAG)
if PANEL == "B":                    # strip below, 8 rows
    text(1, 17, "SCORE 013750", WHI); text(20, 17, "HI 050000", RED)
    for i in range(5): icon(1 + i * 3, 19, i, (YEL, CYA, WHI, GRN, MAG)[i], i == 1)
    text(17, 19, "LIFE", RED); bar(22, 19, 9, 50, RED)
    if boss: text(1, 22, boss, MAG); bar(10, 22, 21, 120, MAG)
    else: text(17, 20, "CAZA", GRN); bar(22, 20, 9, 24, GRN)
if PANEL == "C":                    # the book: runes on the right column
    text(23, 0, "SVARTEBOK", RED)
    for i in range(5): icon(23 + (i % 3) * 3, 2 + (i // 3) * 3, i, (YEL, CYA, WHI, GRN, MAG)[i], i in (0, 3))
    text(23, 9, "FUEGO", YEL); text(23, 10, "Y CUERVO", GRN); text(23, 12, "SCORE", RED); text(23, 13, "013750", WHI)
    text(23, 15, "LIFE", RED); bar(23, 16, 8, 44, RED); text(23, 18, "STAGE 7", YEL)
    if boss: text(2, 22, boss, MAG); bar(10, 22, 12, 70, MAG)
scr = bytearray(6912)
for y in range(192):
    for c in range(32):
        scr[((y & 0xC0) << 5) | ((y & 7) << 8) | ((y & 0x38) << 2) | c] = sum(bm[y][c * 8 + b] << (7 - b) for b in range(8))
for y in range(24):
    for x in range(32): scr[6144 + y * 32 + x] = at[y][x]
open(f"{OUT}/panel.scr", "wb").write(scr)
