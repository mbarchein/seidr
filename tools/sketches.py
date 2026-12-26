#!/usr/bin/env python3
"""Sheets for the gallery, from the graphics of the game: sprites, poses, shots, tiles, bosses and
the measured grid. Run it after any change of the graphics, and then gallery.py.
"""
import math, os, random, runpy, struct, sys, zlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "gallery", "files")
sys.argv = ["scenery.py", os.path.join(ROOT, "prototype", "build", "sk"), "24", "20", "crowd", "none", "0"]
A = runpy.run_path(os.path.join(ROOT, "prototype", "tools", "scenery.py"))
sys.path.insert(0, os.path.join(ROOT, "prototype", "tools")); sys.dont_write_bytecode = True
import art as N12, stages as ST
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

def main():
    items = []
    def out(name, px, scale, **kw): png(os.path.join(OUT, name), px, scale); items.append(dict(file="files/" + name, w=len(px[0]), h=len(px), **kw))
    HUDN = ["GARMR", "STARKADR", "JULEBUKK", "GULLVEIG", "JORMUNGANDR", "VOLUNDR", "BALDR", "EMPEROR"]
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
