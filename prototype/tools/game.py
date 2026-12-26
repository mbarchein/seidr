"""game.py OUT: everything the assembler includes: graphics by bank, the packed stages and bosses, tables, texts."""
import math, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import art as A, bosses as BS, stages as ST
out = sys.argv[1]; put = lambda n, d: open(f"{out}/{n}", "wb").write(d); txt = lambda n, s: open(f"{out}/{n}", "w").write(s)
FRONT_ROOM = 3700
# --- graphics ready to draw, by bank; the boss of each stage is made in bank 6 as it begins
old = A.base(out, 32, 22, "crowd"); S = A.SPRITES
S["catapult"] = [[d[0], d[1], d[1]] for d in S["catapult"]]; S["boss"] = None
banks = {b: bytearray() for b in (0, 1, 3, 4, 6, 7)}; ftab, types = [], []; banks[6] += bytes(9 * 2 * 48 * 12)
for name in A.ORDER:
    if name == "boss": ftab.append("ftab_boss: ds 48"); types.append("type_boss: ds 16"); continue
    fr = S[name]; w, h = len(fr[0][0][0]), len(fr[0][0]); seen = {}; ptr = []; b = A.BANK[name]
    shifts = {"dragon": (0,), "catapult": (0, 4)}.get(name, (0, 2, 4, 6))              # one never moves sideways, the other so slowly that it does not show
    widths = [(w + 2 + s + 7) // 8 for s in shifts]; offs = [sum(widths[:i]) * h * 2 for i in range(len(shifts))]
    for d in range(8):
        for f in range(3):
            key = tuple(fr[d][f])
            if key not in seen:
                seen[key] = 0xC000 + A.BASE.get(b, 0) + len(banks[b])
                for s, W in zip(shifts, widths): banks[b] += A.pack(fr[d][f], s, W)
            ptr.append(seen[key])
    n = 4 // len(shifts); widths, offs = [v for v in widths for _ in range(n)], [v for v in offs for _ in range(n)]
    ftab.append(" dw " + ",".join(map(str, ptr))); types.append(f" db {b},{h}\n dw ftab+{48 * A.ORDER.index(name)}\n db {','.join(map(str, widths))}\n dw {','.join(map(str, offs))}")
txt("sprites.inc", "ftab:\n" + "\n".join(ftab) + "\n"); txt("types.inc", "\n".join(types) + "\n")
# --- what each stage unpacks
R = old; shapes = dict(STARKADR=BS.starkadr, GULLVEIG=BS.gullveig, JORMUNGANDR=BS.serpent, VOLUNDR=BS.volundr); shapes["THE EMPEROR"] = BS.emperor
drawn = dict(GARMR=("boss", "wolf"), JULEBUKK=("goat", "goat"), BALDR=("child", "child")); word = lambda v: v.to_bytes(2, "little")
raw = {}
for k, (name, boss, _, _, mix, _, roam, light, wait, hard, dmg, _) in enumerate(ST.STAGES):
    fr = [shapes[boss](f) for f in range(3)] if boss in shapes else A.boss_frames(drawn[boss][0], R[drawn[boss][1]]()); w = len(fr[0][0]); W = (w + 9) // 8; assert len(fr[0]) == 48
    m, posts = ST.level(k); assert len(mix) == 8
    raw[f"stage{k}"] = m + posts + bytes(mix) + bytes([roam, light, wait, hard & 255]) + word(dmg) + bytes([(w + 15) // 8, A.BOSSCOL[k], 200 if w == 48 else 184]) + ST.colours(k) + ST.tiles(k)
    raw[f"boss{k}"] = b"".join(bytes(A.pack(p, 0, W)) for p in fr); assert len(raw[f"boss{k}"]) == 288 * W
subprocess.run([sys.executable, "tools/loading.py", out + "/loading.scr"], check=True); scr = open(out + "/loading.scr", "rb").read(); raw["logo"] = scr[:4096] + scr[6144:6656]
def pack(n):
    put(n, raw[n]); subprocess.run(["zx0", "-f"] + (["-q"] if "--quick" in sys.argv else []) + [f"{out}/{n}", f"{out}/{n}.zx0"], check=True, stdout=subprocess.DEVNULL); return open(f"{out}/{n}.zx0", "rb").read()
with ThreadPoolExecutor(4) as pool: packed = dict(zip(raw, pool.map(pack, raw)))
front = 0xC000 + len(banks[4]); banks[4] += bytes(FRONT_ROOM); at = {}
for n in sorted(packed, key=lambda n: -len(packed[n])):                                  # each where it leaves the least room
    room = {b: 16384 - A.BASE.get(b, 0) - len(d) - len(packed[n]) for b, d in banks.items()}; b = min((b for b in room if room[b] >= 0), key=room.get, default=None); assert b is not None, (n, len(packed[n]), room)
    at[n] = b, 0xC000 + A.BASE.get(b, 0) + len(banks[b]); banks[b] += packed[n]
for b, d in banks.items(): put(f"bank{b}.bin", bytes(d))
txt("blobs.inc", f"blobs:\n" + "".join(f" db {at[n][0]}\n dw {at[n][1]}\n" for n in [f"stage{k}" for k in range(8)] + [f"boss{k}" for k in range(8)] + ["logo"])); txt("front.inc", f"FRONT equ {front}\nFRONT_END equ {front + FRONT_ROOM}\n")
print("packed", sum(map(len, packed.values())), "free by bank", {b: 16384 - A.BASE.get(b, 0) - len(d) for b, d in banks.items()})
# --- tiles and colours every stage has
t = bytearray(256)
for i, e in enumerate(A.EXTRA, 13): t[i], t[32 + i], t[64 + i] = e[3], 64 | e[2], e[4]
put("tilecol.bin", t); put("tilefix.bin", ST.fixed())
# --- tables and texts
vec = [(round(256 * math.sin(a * math.pi / 8)), round(-256 * math.cos(a * math.pi / 8))) for a in range(16)]
txt("tables.inc", "vec16:\n" + "\n".join(f" dw {x},{y}" for x, y in vec) + "\narc: db " + ",".join(str(k * (32 - k) // 6) for k in range(33)) + "\ndfont: db " + ",".join(str(v << 1) for d in "0123456789" for v in A.FONT[d]) + "\n")
CH = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .-,'!"; F = dict(A.FONT); F[" "] = [0] * 5; F.setdefault(".", [0, 0, 0, 0, 2]); F.setdefault("-", [0, 0, 7, 0, 0]); F.setdefault(",", [0, 0, 0, 2, 4]); F.setdefault("'", [2, 2, 0, 0, 0]); F.setdefault("!", [2, 2, 2, 0, 2])
L = ["font: db " + ",".join(str(v << 1) for c in CH for v in F[c])]
def line(row, col, attr, s, big=0): return f" db {row | big << 7},{col},{attr}," + ",".join(str(CH.index(c)) for c in s) + ",255\n"
mid = lambda s: 16 - (len(s) + 1) // 4; big = lambda s: 16 - len(s) // 2; RED, GRN, CYA, YEL, WHI, MAG = 66, 68, 69, 70, 71, 67
def page(label, *lines): L.append(f"{label}:\n" + "".join(line(r, big(s) if g else mid(s), c, s, g) for r, c, s, g in lines) + " db 255\n")
page("x_title", (17, WHI, "PRESS SPACE", 1), (20, CYA, "Q A O P  WALK     SPACE  FIRE     1 TO 6  POWERS", 0), (21, RED, "GATHER SOULS TO KEEP YOUR LIGHT ALIVE", 0))
page("x_over", (8, RED, "THE LIGHT IS GONE", 1), (12, CYA, "THE EMPEROR HAS YOUR NAME", 0))
page("x_end", (3, YEL, "THE EMPEROR FALLS", 1), (7, WHI, "THE CROWN ROLLS DOWN THE STEPS AND NOBODY PICKS IT UP.", 0), (9, WHI, "NORWAY WILL SAY THERE NEVER WAS A MAGE.", 0), (11, WHI, "BUT IN EVERY HEARTH THE FIRE NOW BURNS BLUE,", 0), (12, WHI, "AND THE SOULS YOU CARRIED HAVE GONE HOME.", 0), (16, MAG, "SEIDR", 1), (19, CYA, "THE END", 0))
LORE = ["THEY CHAINED YOU FOR READING WHAT ODIN FORGOT.", "THEY BURN THEIR OWN SO THAT NOBODY HIDES YOU.", "YOUR SISTERS SOLD YOUR TRAIL FOR ONE MORE WINTER.", "THE BELLS RING ALONE WHEN YOU COME NEAR.",
        "UNDER THE ICE SOMETHING TURNS IN ITS SLEEP.", "EVERY ENGINE OF THE NORTH IS AIMED AT ONE MAN.", "A CHILD WAITS IN THE LIGHT. IT DOES NOT BLINK.", "THE THRONE IS AT THE END OF THE CARPET."]
short = lambda s: s
for k, (n, boss, *_) in enumerate(ST.STAGES):
    page(f"x_stage{k}", (6, YEL, f"STAGE {k + 1}", 1), (9, WHI, n, 1), (13, CYA, LORE[k], 0), (16, MAG, "GUARDED BY " + boss, 0))
    L.append(f"x_name{k}:\n" + line(22, 14, YEL, f"STAGE {k + 1}") + line(22, 18, CYA, n) + " db 255\n"); L.append(f"x_boss{k}:\n" + line(22, 18, MAG, boss) + " db 255\n")
for n, l in (("stage", "stages"), ("name", "names"), ("boss", "bosses")): L.append(f"x_{l}: dw " + ",".join(f"x_{n}{k}" for k in range(8)))
txt("texts.inc", "\n".join(L) + "\n")
bm, at = A.hud(22); p = bytearray(6912)
for y in range(192):
    for c in range(32): p[((y & 0xC0) << 5) | ((y & 7) << 8) | ((y & 0x38) << 2) | c] = sum(bm[y][c * 8 + b] << (7 - b) for b in range(8))
for y in range(22, 24):
    for x in range(32): p[6144 + y * 32 + x] = at[y][x]
put("panel.scr", p)
