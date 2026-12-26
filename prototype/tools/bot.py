"""bot.py STAGE PART (0 the foot, 1 the middle, 2 the top, 3 the boss), 40 seconds: a player that looks at the memory: safest way up, always firing, stepping out of the way of shots.
It tells how a stage treats him: it is there to balance the difficulty, not to prove anything."""
import sys, time
from collections import deque
from zx import Spectrum, symbols
import stages as S
k, part = int(sys.argv[1]), int(sys.argv[2]); START = (1872, 1250, 640, 6)[part]; s = symbols("build/game/engine.sym"); zx = Spectrum("build/game/engine.sna", 10600 + 4 * k + part); m, _ = S.level(k); pr = S.props(k); trap = {S.TID[n] for n in ("spikes", "plate", "snare")}
bad = lambda x, y: any(pr[m[b // 16 * 16 + a // 16]] & 1 or m[b // 16 * 16 + a // 16] in trap for a in (x, x + 7) for b in (y, y + 5))
W, H = 124, 1024; free = [[not bad(x * 2 + 2, y * 2) if x < 120 and y < H - 3 else False for x in range(W)] for y in range(H)]; far = [[9999] * W for _ in range(H)]; q = deque((x, 38) for x in range(W) if free[38][x])
for x, y in q: far[y][x] = 0
D8 = [(0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1)]
while q:
    x, y = q.popleft()
    for dx, dy in D8[::2]:
        a, b = x + dx, y + dy
        if 0 <= a < W and 0 <= b < H and free[b][a] and far[b][a] == 9999: far[b][a] = far[y][x] + 1; q.append((a, b))
KEYS = [(0xFB, 1), None, (0xDF, 1), None, (0xFD, 1), None, (0xDF, 2), None]
def press(d):
    r = {0x7F: 1}
    if d is not None:
        for i in ([d] if d % 2 == 0 else [d - 1, (d + 1) % 8]): a, b = KEYS[i]; r[a] = r.get(a, 0) | b
    zx.keys(r)
hurts = lost = 0; why = {}; NAMES = "wizard lancer archer mage rider catapult bolt boss arrow spear axe orb boulder flame venom star hammer".split()
def cause(o, sh, cam):
    """What is nearest to him as he is hurt: a tile, somebody or a shot."""
    x, y = o[1], o[2]; near = [(0 if m[((cam + y - 19) // 16 % 128) * 16 + (x + 6) // 16] in trap else 99, "trap")]
    near += [(max(abs(o[i + 1] + (18 if o[i] == 7 else 0) - x), abs(o[i + 2] + (16 if o[i] == 7 else 0) - y)) - (18 if o[i] == 7 else 4), NAMES[o[i]] + " touched") for i in range(16, 112, 16) if o[i] < 8]
    near += [(max(abs(sh[i + 1] - x - 2), abs(sh[i + 2] - y - 4)) - 4, NAMES[sh[i]]) for i in range(0, len(sh), 16) if 8 <= sh[i] <= 16] + [(max(abs(sh[i + 1] - x), abs(sh[i + 2] - y)), "burst of a shot") for i in range(0, len(sh), 16) if sh[i] == 17]
    return min(near)[1]
try:
    time.sleep(1.2); zx.poke(s["stage"], [k]); zx.poke(s["warp"], list(((START + 184) % 2048).to_bytes(2, "little"))); zx.poke(s["event"], [3]); time.sleep(2.3); zx.poke(s["cam"], zx.peek(s["cam"], 2)); zx.poke(s["lives"], [9]); t0 = time.time(); life, arena, t1 = 37, 0, 0; lowest = 38; out = "ran out of time"; last = 9
    while time.time() - t0 < 40:
        o = zx.peek(s["objs"], 112); cam = zx.peek_word(s["cam"]); sh = zx.peek(s["shots"], 16 * s["NSHOT"]); l, n = zx.peek(s["life"])[0], zx.peek(s["lives"])[0]; glow = zx.peek(s["glow"])[0]; lowest = min(lowest, glow)
        if l < life - 1: hurts += 1; w = cause(o, sh, cam); why[w] = why.get(w, 0) + 1                  # (a single point is the dark)
        life = l
        if n < last: lost += last - n
        last = n
        if n <= 1: out = "all his lives lost"; break
        if zx.peek(s["arena"])[0] and not arena: arena = 1; t1 = time.time()
        if arena and zx.peek(s["finev"])[0] == 1: out = "stage cleared"; break
        x, y = o[1], o[2] - 32; danger = []
        for i in range(0, len(sh), 16):
            kind = sh[i]
            if kind == 255 or kind == 6 or sh[i + 12] in (4, 5, 6): continue
            vx, vy = ((v - 65536 if v > 32767 else v) / 256 for v in (sh[i + 8] + 256 * sh[i + 9], sh[i + 10] + 256 * sh[i + 11])); danger.append((sh[i + 1], sh[i + 2] - 32, vx, vy, 5))
        for i in range(16, 112, 16):
            if o[i] != 255 and o[i + 9] != 4: big = o[i] == 7; danger.append((o[i + 1] + (18 if big else 0), o[i + 2] - 32 + (16 if big else 0), 0, 1, 26 if big else 9))
        best, score = None, 1e9; wy = (cam + y + 10) // 2; wx = (x + 0) // 2; boss = arena and o[16] == 7
        for d in [None] + list(range(8)):
            dx, dy = D8[d] if d is not None else (0, 0); c = 0
            for st in (3, 6, 9):
                X, Y = wx + dx * st, wy + dy * st
                if not (0 <= X < W and 0 <= Y < H and free[Y][X]): c += 60 if st > 3 else 400; break
            X, Y = min(max(wx + dx * 6, 0), W - 1), min(max(wy + dy * 6, 0), H - 1)
            if boss: c += abs((x + dx * 12) - (o[17] + 18)) * .6 + abs((y + dy * 12) - 135) * .3 + (0 if d in (0, 1, 7) else 6)
            else: c += far[Y][X] if far[Y][X] < 9999 else 3000
            if not 6 <= y + dy * 12 <= 158: c += 100
            for a, b, vx, vy, r in danger:
                for st in (2, 5, 8, 11, 14):
                    if abs(a + vx * st - (x + dx * 2 * st)) < r + 6 and abs(b + vy * st - (y + 4 + dy * 2 * st)) < r + 8: c += 90 / st ** .5; break
            if c < score: best, score = d, c
        press(best)
    t = time.time() - t0; up = START - cam; hp = 61 - zx.peek(s["bosshp"])[0] if arena else 0
    print(f"stage {k + 1} part {part}: {round(t)} s, {up} pixels up, hits {hurts}, lives lost {lost}, least light {lowest}, boss hurt {hp}/61, score {zx.peek(s['score'], 3).hex()}, {out if part == 3 else ''} {dict(sorted(why.items(), key=lambda v: -v[1]))}", flush=True)
finally: zx.close()
