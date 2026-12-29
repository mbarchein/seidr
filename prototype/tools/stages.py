"""The eight stages: tiles, map, guards, enemies and difficulty of each one.
A map is 128 rows of 16 tiles; row 0 is the top. The top 11 rows are the arena of the boss."""
import math, random
from art import (BLU, RED, MAG, GRN, CYA, YEL, WHI, EXTRA, TID, picture)
import scenery_tiles as S
SOLID, TALL, SPECIAL = 1, 2, 4; ROWS, ARENA = 128, 11
def tile(f): return [[bool(f(x, y)) for x in range(16)] for y in range(16)]
def mir(s): return [r[:8] + r[:8][::-1] for r in picture(s)]
P = picture
BLANK = tile(lambda x, y: 0)
def dots(*p): return tile(lambda x, y: (x, y) in p)
SLAB = tile(lambda x, y: (y == 0 and x % 2 == 0) or (x == 0 and y % 2 == 0) or (x, y) in ((5, 9), (11, 4)))
CRACK = P("|||     #|      #|      ##|        #|       # #|      #   #|           #|          #")
DUST = dots((3, 4), (12, 9), (7, 13)); TUFT = P("||||   # #|   ###|    #||||          # #|          ###|           #")
BRICK = tile(lambda x, y: y % 8 == 0 or (x + (8 if y // 8 else 0)) % 16 == 0 or (x * 7 + y * 5) % 23 == 0)
BLOCK = tile(lambda x, y: x in (0, 15) or y in (0, 15) or (x == 1 and y > 1) or (y == 14 and x > 1) or (x + y) % 7 == 0 and 4 < x < 12 and 3 < y < 12)
BARS = tile(lambda x, y: y in (0, 1, 14, 15) or y == 7 or x % 4 in (1, 2) and y % 7 != 0)
CHAIN = P("      ##|     #  #|     #  #|      ##|      ##|     #  #|     #  #|      ##|      ##|     #  #|     #  #|      ##|      ##|    ######|   #  ##  #|    ##  ##")
TORCH = mir("       #|      ##|     ###|     # #|    ## #|     # #|     ###|    ####|     ###|      ##|      ##|      ##|      ##|     ###|    ####|   #####")
PILLAR = mir("  ######| #      | ## # # |  ######|   # # #|   # # #|   # # #|   # # #|   # # #|   # # #|   # # #|   # # #|  ######| ## # # | #      | #######")
BONES = P("|   #####|  #######| #########  ##| ######### ###| #  ##  ##  ###| #  #   #     ##| ## ## ##|  ######  ##|  # # #  #  #|         #  # #|###    #    #  #| #####  #  #   #|   ####  ##   #||")             # a skull turned aside, its bones strewn about; within twelve lines, as the colours move by halves of a tile
HOUSE = tile(lambda x, y: y in (0, 15) or x in (0, 15) or x == y or x == 15 - y or x in (7, 8))
ROOF = tile(lambda x, y: (x + (4 if (y // 4) % 2 else 0)) % 8 == 0 or y % 4 == 3)
BLAZE = P("       #|       ##|   #   ##    #|   #  ####   #|  ##  # ##  ##|  ### # ### ###| ## ### ##### #| #  ## # ### ##| ##  # #  #  ##|  ##   ##   ##|  ### #### ###|   ##########|##    ####    ##|#####      #####|  #### ## ####|     ######")
# the houses of the village: ridge on fire, straw, wall with fire in the window, door
RIDGE = P("    #      #|    ##     #| #   ##   ##  #| ##  ### ###  #| ### # # ### ##|## ### ## #### #|##  ##  #  ## ##|### #  ### #  ##| ### ##### # ###|###### ####### #|# #### ## #####|### ## ## ## ###| ## #### ### ###|###  ###  ## ##| ### # ## ##  ##|  #  #  #  #  #")
STRAW = P("################|### ######## ###|### #### ### ###|###### # #######|# #### ##### ###|# ## ####### ##| ### ## # ### ##| #   #  #  #  #|################|##### ##### ####|## ## ##### ## #|## ######## ## #|##### ## #######| #### ## ### ##| # ##  # ##  ##|    #     #   #")
WINDOW = P("################|##            ##|### ######## ###|# ###      ### #|#  ##  #   ##  #|#   #  ##  #   #|#   # ###  #   #|#   # # ## #   #|#   ### ## #   #|#   ########   #|#  ##########  #|# ##        ## #|###          ###|################|# ### ### ### ##|################")
DOOR = P("################|#              #|#   ########   #|#  ##########  #|#  ## # ## ##  #|#  ## # ## ##  #|#  ## # ## ##  #|#  ## # ## ##  #|#  ## # #  ##  #|#  ## # #  ##  #|#  ## # ## ##  #|#  ## # ## ##  #|#  ## # ## ##  #|#  ## # ## ##  #|#  ##########  #|################")
WELL = mir("     ###|   ##   |  #  ###| #  #   | # #   #| # # ###| # # ####| # # ####|  #  ###|  ##    |  # ####|  #  #  |  # ####|  ##  # |   #####|     ###")
FENCE = P("||  #   #   #   #| ### ### ### ##| # # # # # # # #|################|# # # # # # # #|# # # # # # # #|# # # # # # # #|################|# # # # # # # #|# # # # # # # #|# # # # # # # #|### ### ### ###")
STUMP = P("     #    #|  #  ##  ##|  ## # ##|   ###  # ##|     ## ###|      ###|      ##|      ##|     ###|     # #|     # ##|     #  #|    ##  #|    #   ##|   ## #  ##|  ##  ##  ###")
EMBER = dots((2, 3), (3, 3), (10, 6), (6, 11), (7, 11), (13, 13))
MENHIR = P("     ####|    #    ##|   #  #  ##|   # ##   #|   #  #   ##|   #  ##  ##|  #   #   ##|  #  #    ##|  #  ###  ##|  #    #   #|  #   #    ##|  #        ##| #   #     ##| #        ####| ############|# # ## # ## # #")
CIRCLE = tile(lambda x, y: 6.4 < math.hypot(x - 7.5, y - 7.5) < 7.6 or abs(x - 7.5) == abs(y - 7.5) and math.hypot(x - 7.5, y - 7.5) < 6 or (y == 7 and 2 < x < 13))
MUSH = P("|||   ###|  #####| ## # ##| #######|   # #|   # #     ##|   ###    ####|          ######|            ##|            ##")
POLE = mir("    ####|   #    |   # ## |   # ## |   #   #|    #   |    # # |     ###|      ##|      ##|     ###|      ##|      ##|      ##|      ##|    ####")
PEW = P("|################|#              #|################| #            #| #            #|||################|#              #|################| #            #| #            #")
GLASS = tile(lambda x, y: x in (0, 15) or y in (0, 15) or (math.hypot(x - 7.5, y - 7.5) < 6.6 and (x + y) % 5 == 0) or 5.8 < math.hypot(x - 7.5, y - 7.5) < 6.8 or x in (7, 8) and 2 < y < 13)
SHINGLE = tile(lambda x, y: math.hypot((x + (4 if (y // 5) % 2 else 0)) % 8 - 3.5, y % 5) > 4.2 or y % 5 == 4 and x % 2 == 0)
MJOLNIR = mir("      ##|     #  |     #  |      ##|      ##|      # |      ##|      # | #######|##      |# ## ###|#  ## # |# ##  ##|##    # | ###### |      ##")  # the hammer of Thor on the graves
WATER = tile(lambda x, y: (y % 8 == 2 and (x + y) % 16 < 5) or (y % 8 == 3 and 5 <= (x + y - 1) % 16 < 8))
ICE = tile(lambda x, y: (x + 2 * y) % 32 == 3 or (x - y) % 16 == 9 and y > 7)
FLOE = tile(lambda x, y: y == 0 and x % 3 != 0 or y == 15 and x % 3 == 1 or (x + y) % 16 == 5 and y < 8)
SPIRE = P("       #|       #|      ###|      # #|  #   # #|  #  ## ##|  ## #  # #  #| # # #  # ## #| # ###   #### ##| #  ##   ## ## #|#   #    #  #  #|#   #  # #  #  #|#   # ##    #  #|#  ## #   # ## #|## #    # #  # #| ##############")
SHIP = mir("       #|      ##|     # #|    #  #|   #   #|   # ###|  #    #|  # ####|  #    #|  # ####|  #    #|  # ####|   #   #|   # ###|    #  #|     ###")
TENT = mir("       #|      ##|      ##|     # #|     # #|    #  #|    #  #|   #  ##|   #  ##|  #   # |  #   # | #   #  | #   #  |#   ##  |#   #   |########")
STOCKADE = tile(lambda x, y: x % 4 == 0 and y > 1 or x % 4 in (1, 3) and y == 1 or x % 4 == 2 and y == 0 or y in (6, 7, 12) or x % 4 == 2 and y % 5 == 3)
BARREL = mir("|    ####|   #    |  ##  # | ########| #  #  #| #  #  #| #  #  #| #  #  #| #  #  #| #  #  #| ########|  ##  # |   #    |    ####")
BANNER = P("      #|   #########|   #       #|   #   #   #|   #  ###  #|   # # # # #|   #   #   #|   #  # #  #|   # #   # #|   #       #|   # ## ## #|   ##  #  ##|   #   #   #|       #|       #|     #####")
RUT = P("  #         #|  #         #|   #         #|   #         #|  #         #|  #         #||  #         #|   #         #|   #         #|  #         #|  #         #|  #|   #         #|   #         #|  #         #")
COLUMN = tile(lambda x, y: 6 < math.hypot(x - 7.5, y - 7.5) < 7.8 or 3 < math.hypot(x - 7.5, y - 7.5) < 4.2 or x == y and 4 < abs(x - 7.5) < 6)
STAR = mir("       #|       #|       #|      ##|      # |  #   # |   ### #|       #|########|       #|   ### #|  #   # |      # |      ##|       #|       #")
VEIL = tile(lambda x, y: (x + round(2 * math.sin(y * math.pi / 8))) % 8 == 0)
ALTAR = P("  ############|  #          #|  # ######## #|  #          #| ##############| #            #| #  ##    ##  #| # #  #  #  # #| # #  #  #  # #| #  ##    ##  #| #    ####    #| #   #    #   #| #    ####    #| #            #|################|################")
CARPET = tile(lambda x, y: x in (0, 15) or (x in (2, 13) and y % 2) or abs(x - 7.5) + abs(y - 7.5) in (4, 5))
STATUE = P("      ###|     # # #|     #####|      ###|   ########  #|  # ##### # #|  # #####  ##|  # #####   #|    #####   #|    ## ##|    ## ##|   ### ###|  ############|  #          #|  # # ## # # #|  ############")
S1, ST, SO = SOLID, SOLID | TALL, SOLID
# 13 tiles a stage: picture, colour, properties. 0 plain floor, 1 and 7 floors with a little drawn, 2 edge, 3 and 10 obstacles, 4 5 11 12 decoration, 6 wall, 8 water, fire..., 9 second edge
def t(*rows): assert len(rows) == 13; return rows
def grove(m, r, y, w=1):
    e = 1 + (y // 3 % 2) + (r.random() < .3)
    for x in range(16): m[y][x] = 2 if min(x, 15 - x) < e else 1 if r.random() < .14 else 0
def rect(m, x0, y0, x1, y1, k):
    for y in range(y0, y1):
        for x in range(x0, x1): m[y][x] = k
def dungeon(m, r, y0):                                    # cells with bars to both sides of a corridor
    for y in range(y0, y0 + 8):
        for x in range(16): m[y][x] = 6 if x in (0, 15) else 7 if (x + y) % 3 == 0 else 0
    side = r.randrange(3)
    for k, x0 in enumerate((1, 12)):
        if side == 2 - k: continue
        rect(m, x0, y0 + 1, x0 + 3, y0 + 2, 6); m[y0 + 2][x0 if k else x0 + 2] = 2; m[y0 + 3][x0 if k else x0 + 2] = 2; m[y0 + 4][x0 + 1] = 5
        rect(m, x0, y0 + 5, x0 + 3, y0 + 6, 6); m[y0 + 3][x0 + 1] = 11
    m[y0 + 7][3] = m[y0 + 7][12] = 10
    if r.random() < .5: m[y0 + 6][6] = m[y0 + 6][9] = 3
def house(m, x0, y0): rect(m, x0, y0 + 1, x0 + 3, y0 + 2, 7); rect(m, x0, y0 + 2, x0 + 3, y0 + 3, 9); rect(m, x0, y0 + 3, x0 + 3, y0 + 4, 6); m[y0 + 3][x0 + 1] = 1
def ruins(m):
    """No halves of houses: what a parapet or the arena has cut is taken away."""
    for y0 in range(0, ROWS, 8):
        for side in (range(1, 5), range(11, 15)):
            cells = [(y, x) for y in range(y0 + 1, y0 + 4) for x in side if m[y][x] in (1, 6, 7, 9)]
            if len(cells) < 9:
                for y, x in cells: m[y][x] = 0
def village(m, r, y0):
    for y in range(y0, y0 + 8):
        for x in range(16): m[y][x] = 2 if x in (0, 15) and y % 3 else 12 if r.random() < .12 else 0
    for x0 in ((1, 11), (1, 12), (2, 12))[r.randrange(3)]:
        r.randrange(3); house(m, x0, y0); m[y0 + 4][x0 + 1] = 5
    m[y0 + 6][r.randrange(3, 13)] = (3, 10, 8)[r.randrange(3)]
    if r.random() < .5: rect(m, 1, y0 + 7, 5, y0 + 8, 11)
def woods(m, r, y0):
    for y in range(y0, y0 + 8): grove(m, r, y)
    c = r.randrange(5, 11); m[y0 + 3][c] = 4
    for dx, dy in ((-2, 0), (2, 0), (-1, 2), (1, 2)): m[y0 + 3 + dy][c + dx] = 3 if dy == 0 else 12
    m[y0 + 6][3] = m[y0 + 6][12] = 10; m[y0 + 1][r.randrange(3, 13)] = 2; m[y0 + 5][r.randrange(3, 13)] = 5
def church(m, r, y0):
    inside = y0 < 80
    for y in range(y0, y0 + 8):
        for x in range(16): m[y][x] = (9 if x in (0, 15) else 7 if inside else 1 if r.random() < .14 else 0) if x not in (1, 14) or not inside else 6
    if inside:
        m[y0 + 1][1] = m[y0 + 1][14] = m[y0 + 5][1] = m[y0 + 5][14] = 2
        for x in (3, 12): m[y0 + 3][x] = 3; m[y0 + 7][x] = 10
        for y in (y0 + 1, y0 + 5):
            for x in r.choice(((4, 5), (10, 11), (4, 5, 10, 11))): m[y][x] = 11
    else:
        for y in (y0 + 1, y0 + 4, y0 + 7):
            for x in range(2 + (y & 1), 14, 3):
                if r.random() < .6: m[y][x] = 12
        m[y0 + 3][r.randrange(3, 13)] = 5
def fjord(m, r, y0):
    a = 2 + r.randrange(2)
    for y in range(y0, y0 + 8):
        e = a + (y // 2 % 2)
        for x in range(16): m[y][x] = 8 if x < e - 1 or x > 16 - e else 11 if x in (e - 1, 16 - e) else 7 if r.random() < .22 else 0
    k = r.randrange(3)
    if k == 0: m[y0 + 2][r.randrange(5, 11)] = 2; m[y0 + 5][r.randrange(5, 11)] = 2
    if k == 1:
        x = r.randrange(5, 8); rect(m, x, y0 + 3, x + 3, y0 + 5, 8); m[y0 + 3][x + 1] = 9
    if k == 2: m[y0 + 4][5] = m[y0 + 4][10] = 3
    m[y0 + 6][r.randrange(4, 12)] = 5; m[y0 + 1][r.choice((0, 15))] = 9
def camp(m, r, y0):
    for y in range(y0, y0 + 8):
        for x in range(16): m[y][x] = 6 if x in (0, 15) else 4 if x in (7,) else 1 if r.random() < .12 else 0
    for x0 in (1, 2, 12, 13):
        if r.random() < .7: m[y0 + 1 + r.randrange(2) * 4][x0] = 2
    m[y0 + 3][r.randrange(3, 13)] = 8; m[y0 + 6][r.choice((3, 12))] = 9
    x = r.randrange(3, 11); m[y0 + 4][x] = 3; m[y0 + 4][x + 1] = 3; m[y0 + 7][r.randrange(3, 13)] = 5
    if r.random() < .4: rect(m, 1, y0 + 7, 6, y0 + 8, 6)
def sanctuary(m, r, y0):
    for y in range(y0, y0 + 8):
        for x in range(16): m[y][x] = 8 if x in (0, 15) else 9 if x in (1, 14) and y % 4 == 0 else 7 if (x + y) % 4 == 0 else 0
    for y in (y0 + 2, y0 + 6): m[y][4] = m[y][11] = 2
    k = r.randrange(3)
    if k == 0: m[y0 + 4][7] = 4; m[y0 + 4][8] = 4
    if k == 1: m[y0 + 4][r.choice((6, 9))] = 3
    if k == 2: rect(m, 6, y0 + 3, 7, y0 + 5, 8); rect(m, 9, y0 + 3, 10, y0 + 5, 8)
    m[y0 + 7][r.randrange(4, 12)] = 12
def citadel(m, r, y0):
    for y in range(y0, y0 + 8):
        for x in range(16): m[y][x] = 6 if x in (0, 15) else 9 if x in (1, 14) and y % 8 == 3 else 4 if x in (7, 8) else 7 if (x + y) % 2 == 0 and x in (2, 13) else 0
    for x in (4, 11): m[y0 + 2][x] = 3; m[y0 + 6][x] = 2
    if r.random() < .5: rect(m, 1, y0 + 4, 4, y0 + 5, 6); rect(m, 12, y0 + 4, 15, y0 + 5, 6)
    m[y0 + 5][r.choice((3, 12))] = 10
# name, boss, tiles, sections, roaming enemies (8), guards, how many roam, frames of light, wait of attacks, harder blows, armour of the boss (of 256), seed
STAGES = [
 ("THE DUNGEONS", "GARMR", t((BLANK, CYA, 0), (DUST, CYA, 0), (BARS, CYA, ST), (PILLAR, WHI, ST), (CIRCLE, RED, 0), (BONES, WHI, 0), (BRICK, MAG, ST), (SLAB, CYA, 0), (WATER, BLU, S1), (BLOCK, MAG, ST), (TORCH, YEL, S1), (CHAIN, CYA, 0), (CRACK, CYA, 0)),
  dungeon, [1, 1, 1, 2, 1, 1, 2, 1], (1, 2), 2, 18, 1, -1, 400, 1),
 ("THE BURNING VILLAGE", "STARKADR", t((BLANK, YEL, 0), (DOOR, YEL, ST), (STUMP, YEL, ST), (WELL, CYA, S1), (CIRCLE, RED, 0), (BONES, WHI, 0), (WINDOW, YEL, ST), (RIDGE, RED, ST), (BLAZE, RED, S1), (STRAW, YEL, ST), (BARREL, YEL, S1), (FENCE, YEL, S1), (EMBER, RED, 0)),
  village, [1, 1, 2, 4, 1, 2, 1, 4], (1, 2, 2), 3, 17, -1, -1, 440, 2),
 ("THE COVEN WOODS", "JULEBUKK", t((BLANK, GRN, 0), (TUFT, GRN, 0), (S.FIR, GRN, ST), (MENHIR, CYA, ST), (CIRCLE, RED, 0), (BONES, WHI, 0), (BRICK, MAG, ST), (DUST, GRN, 0), (WATER, BLU, S1), (S.RUNE, CYA, ST), (POLE, WHI, S1), (BONES, WHI, 0), (MUSH, MAG, 0)),
  woods, [3, 1, 2, 1, 3, 1, 2, 3], (3, 2, 1), 3, 16, -2, 0, 410, 3),
 ("THE STAVE CHURCH", "GULLVEIG", t((BLANK, GRN, 0), (TUFT, GRN, 0), (GLASS, CYA, ST), (PILLAR, YEL, ST), (CIRCLE, RED, 0), (BONES, WHI, 0), (HOUSE, RED, ST), (SLAB, MAG, 0), (WATER, BLU, S1), (SHINGLE, RED, ST), (S.CANDLE, YEL, S1), (PEW, YEL, S1), (MJOLNIR, WHI, S1)),
  church, [3, 2, 1, 2, 3, 1, 2, 3], (2, 3, 3), 4, 15, -3, 0, 440, 4),
 ("THE FROZEN FJORD", "JORMUNGANDR", t((BLANK, CYA, 0), (DUST, CYA, 0), (SPIRE, CYA, ST), (BARREL, YEL, S1), (CIRCLE, BLU, 0), (BONES, WHI, 0), (BRICK, CYA, ST), (ICE, CYA, 0), (WATER, BLU, S1), (SHIP, YEL, S1), (S.CANDLE, YEL, S1), (FLOE, WHI, 0), (CRACK, CYA, 0)),
  fjord, [4, 1, 2, 4, 1, 4, 2, 1], (2, 1, 3), 4, 14, -5, 1, 440, 5),
 ("THE SIEGE CAMP", "VOLUNDR", t((BLANK, YEL, 0), (DUST, YEL, 0), (TENT, WHI, ST), (BARREL, YEL, S1), (RUT, GRN, 0), (BONES, WHI, 0), (STOCKADE, YEL, ST), (TUFT, GRN, 0), (BLAZE, RED, S1), (BANNER, RED, 0), (S.CANDLE, YEL, S1), (FENCE, YEL, S1), (CRACK, YEL, 0)),
  camp, [5, 1, 4, 1, 2, 1, 1, 4], (1, 2, 2), 4, 13, -7, 1, 400, 6),
 ("THE SANCTUARY", "BALDR", t((BLANK, YEL, 0), (DUST, YEL, 0), (COLUMN, WHI, ST), (ALTAR, YEL, S1), (STAR, YEL, 0), (BONES, WHI, 0), (BRICK, YEL, ST), (SLAB, YEL, 0), (VEIL, CYA, S1), (S.CANDLE, YEL, S1), (STATUE, WHI, ST), (CRACK, YEL, 0), (EMBER, YEL, 0)),
  sanctuary, [3, 4, 3, 2, 1, 1, 3, 2], (3, 2, 3), 4, 12, -8, 2, 370, 7),
 ("THE CITADEL", "THE EMPEROR", t((BLANK, MAG, 0), (DUST, MAG, 0), (STATUE, WHI, ST), (COLUMN, CYA, ST), (CARPET, RED, 0), (BONES, WHI, 0), (BLOCK, MAG, ST), (SLAB, MAG, 0), (WATER, BLU, S1), (BANNER, RED, 0), (TORCH, YEL, S1), (CRACK, MAG, 0), (CHAIN, CYA, 0)),
  citadel, [4, 3, 1, 5, 2, 4, 1, 3], (3, 1, 2), 4, 11, -9, 1, 340, 8)]
# out of the light things lose their colour; the floor only its brightness: enemies must be seen
DIM = {GRN: GRN, WHI: CYA, YEL: GRN, MAG: BLU, RED: MAG, CYA: BLU, BLU: BLU}
FIXED = [e[4] for e in EXTRA]
def props(k): return [p for _, _, p in STAGES[k][2]] + FIXED
def feature(m, k):
    """Parapets with their guards, obstacles, traps and finds over the map. Returns the guards, a byte a row: 16 * column + type, or 255."""
    r = random.Random(100 + STAGES[k][-1]); posts = [255] * ROWS; T = TID; pr = props(k); guards = STAGES[k][5]
    found = [["bread", "frost", "fire", "apple", "twin"], ["bread", "death", "cloud", "fire", "apple"], ["frost", "dragon", "bread", "twin", "apple"], ["cloud", "bread", "death", "fire", "apple"]][k % 4]; n = 0
    step = 11 - k // 2                                                                 # closer together stage after stage
    for i, y in enumerate(range(ROWS - 13, ARENA + 5, -step)):
        lo, hi = 3, 12; c = r.randrange(lo, hi - 2)
        for yy in range(y - 1, y + 2):
            for x in range(lo - 1, hi + 2): m[yy][x] = 0
        for x in range(c, c + 3): m[y][x] = T["parapet"]
        posts[y] = (c + 1) * 16 + guards[i % len(guards)]
        side = [x for x in range(lo - 1, hi + 2) if x < c - 2 or x > c + 4]             # two free tiles beside it
        for x in side[:3] if i % 2 else side[-3:]: m[y][x] = T["stakes"]
        free = [x for x in range(lo, hi + 1) if m[y][x] == 0]
        if k or i % 2: m[y + 1][r.choice(free)] = T["spikes"]
        if k > 0 and i % 2: m[y + 1][c + 1] = T["plate" if i % 4 == 1 else "snare"]
        m[y - 1][c - 1 if i % 2 else c + 3] = T[found[n % len(found)]]; n += 1
        yy = y - step // 2; x = r.randrange(lo, hi)
        if k and pr[m[yy][x]] == 0: m[yy][x] = T[("spikes", "snare", "plate")[(i + k) % 3]]
    for y in range(ROWS):                                                               # one way through, always
        for x in (7, 8):
            if pr[m[y][x]] & SOLID and m[y][x] not in (T["parapet"], T["stakes"]): m[y][x] = 0
    return posts
def reach(m, k):
    """The wizard's feet (8 x 6) can go from the bottom to the arena without touching a trap."""
    pr = props(k); trap = (TID["spikes"], TID["plate"], TID["snare"]); bad = lambda x, y: any(pr[m[b // 16][a // 16]] & SOLID or m[b // 16][a // 16] in trap for a in (x, x + 7) for b in (y, y + 5))
    todo = [(122, ROWS * 16 - 32)]; seen = set(todo)
    while todo:
        x, y = todo.pop()
        if y <= 40: return True
        for p in ((x + 2, y), (x - 2, y), (x, y - 2), (x, y + 2)):
            if 0 <= p[0] <= 240 and p[1] <= ROWS * 16 - 8 and p not in seen and not bad(*p): seen.add(p); todo.append(p)
    return False
def level(k):
    """(map, guards) of stage K, as bytes."""
    r = random.Random(STAGES[k][-1]); m = [[0] * 16 for _ in range(ROWS)]
    for y0 in range(0, ROWS, 8): STAGES[k][3](m, r, y0)
    for y in range(ARENA):                                                              # nothing in the way of the boss
        for x in range(2, 14):
            if props(k)[m[y][x]] & SOLID: m[y][x] = 0
    for y in range(ROWS - 6, ROWS):
        for x in range(4, 12):
            if props(k)[m[y][x]] & SOLID: m[y][x] = 0
    m[4][7] = m[4][8] = 4
    posts = feature(m, k)
    if k == 1: ruins(m)
    assert reach(m, k), f"stage {k + 1} has no safe way up"
    return bytes(v for row in m for v in row), bytes(posts)
def bits(p): return bytes(sum(b << (7 - i) for i, b in enumerate(row[a:a + 8])) for row in p for a in (0, 8))
def tiles(k): return b"".join(bits(p) for p, _, _ in STAGES[k][2])
def fixed(): return b"".join(bits(e[1]) for e in EXTRA)
FIRE = (BLAZE, RIDGE, STRAW, WINDOW, DOOR)                        # what burns keeps its colour out of the light
def colours(k):
    """13 dim, 13 lit, 13 properties."""
    s = STAGES[k][2]; return bytes([c if not p or any(q is f for f in FIRE) else DIM[c] for q, c, p in s] + [64 | c for _, c, _ in s] + [p for _, _, p in s])
if __name__ == "__main__":
    import sys, zlib
    for k in range(8): m, g = level(k); print(k + 1, STAGES[k][0], "guards", sum(v != 255 for v in g), "packs to about", len(zlib.compress(m + g + tiles(k) + colours(k), 9)))
