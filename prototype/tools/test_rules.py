"""test_rules.py powers|tiles|guards|walls|frost|again|best|rain|boulder|friends|mage|slay: the rules of the engine, one group a run."""
import sys, time
from zx import Spectrum, symbols
N = "build/game/"; s = symbols(N + "engine.sym"); zx = Spectrum(N + "engine.sna", 10000 + sum(map(ord, sys.argv[1]))); fails = 0; NS = s["NSHOT"]; NBOLT = s["NBOLT"]
g = lambda n, k=1: zx.peek(s[n], k); p = lambda n, v, o=0: zx.poke(s[n] + o, v if isinstance(v, list) else [v])
def check(what, good, info=""):
    global fails; fails += not good; print("ok  " if good else "FAIL", what, info)
def score(): return int(g("score", 3).hex())
def objs(): d = g("objs", 112); return [d[i * 16:i * 16 + 16] for i in range(7)]
def quiet():
    """Nobody but the wizard, still, at the start of the level."""
    p("nspr", 0); p("demo", 0); time.sleep(.4); p("shots", sum(([255] + [0] * 15 for _ in range(NS)), [])); p("inv", 0); p("life", 37); p("snared", 0); p("glow", 38); p("p_light", 250); p("gtick", 250); p("p_hard", 0); p("pcount", [1] * 6); p("lives", 9); zx.poke(s["map"] + 1408, [0] * 640)
def under():
    """Address in the map of the tile under the wizard's feet, and of its neighbours by (dx, dy)."""
    o = g("objs", 3); cam = zx.peek_word(s["cam"]); x, y = o[1] + 6, cam + o[2] + 13 - 32
    return lambda dx=0, dy=0: s["map"] + ((y % 2048) // 16 + dy) % 128 * 16 + x // 16 + dx
def enemy(i, kind, x, y, hp=1, state=0): zx.poke(s["objs"] + 16 * i, [kind, x, y, 4, 30, 0, 0, 236, 200, state, 0, hp, 0, 0, 0, 0])
def crowd():
    quiet(); p("objs", [122, 160], 1)
    for i, (k, x, y) in enumerate(((1, 40, 60), (2, 90, 70), (3, 150, 60), (4, 200, 100), (1, 60, 130), (2, 190, 150)), 1): enemy(i, k, x, y, 2)
    p("nspr", 6)
def powers():
    crowd(); p("cast", 1); time.sleep(.2); d = g("shots", 16 * NS); n = sum(d[i] == 13 and d[i + 12] == 5 for i in range(0, 16 * NS, 16))
    check("ring of fire throws flames all round", n >= 6, n); check("a power is spent", g("pcount")[0] == 0)
    crowd(); a = score(); p("cast", 6); time.sleep(.5); check("sudden death kills all six", score() - a >= 300, score() - a)
    crowd(); a = score(); p("cast", 4); time.sleep(1); y1 = g("drake", 3)[2]; time.sleep(3.2); check("the dragon crosses and goes", 0 < y1 < 206 and g("drake", 3)[2] == 0, y1); check("and burns the enemies", score() - a >= 250, score() - a)
    crowd(); p("cast", 2); time.sleep(.3); a = [o[1:3] for o in objs()]; time.sleep(1); check("frost holds the enemies", a == [o[1:3] for o in objs()]); time.sleep(5); check("and thaws", a != [o[1:3] for o in objs()])
    crowd(); p("nspr", 0); m0 = g("map", 2048); a = score(); p("cast", 3); time.sleep(2.2); m = g("map", 2048); at = [i for i in range(2048) if m[i] in (26, 27)]; cam = zx.peek_word(s["cam"])
    check("ten clouds, all in the window, on free ground", len(at) == 10 and all((i // 16 * 16 - cam) % 2048 < 176 or (i // 16 * 16 - cam) % 2048 > 2032 for i in at), [(i % 16, i // 16 - cam // 16) for i in at])
    c = next(i for i in at if 40 < (i // 16 * 16 - cam) % 2048 < 150); enemy(1, 1, c % 16 * 16 + 2, (c // 16 * 16 - cam) % 2048 + 32, 2); p("frozen", 40); p("nspr", 1); time.sleep(1); check("poison kills who touches a cloud", score() > a, score() - a)
    p("nspr", 0); time.sleep(4); check("they go and leave the ground as it was", g("cloudt")[0] == 0 and g("map", 2048) == m0)
    crowd(); p("nspr", 0); p("cast", 5); time.sleep(.3); a, b = g("objs", 3), g("twin", 3); zx.keys({0xDF: 2}); time.sleep(.5); zx.keys({}); c, d = g("objs", 3), g("twin", 3)
    check("the double mirrors the wizard", abs(a[1] + b[1] - c[1] - d[1]) <= 4 and d[1] > b[1] and c[1] < a[1], (a[1], b[1], c[1], d[1]))
    time.sleep(7); check("and fades", g("twint")[0] == 0)
    crowd(); p("pcount", 0); p("cast", 1); time.sleep(.3); check("nothing without a charge", not any(g("shots", 16 * NS)[i] == 13 for i in range(0, 16 * NS, 16)))
    names = ("firet", "frozen", "cloudt", "drake", "twint", "deatht"); got = []
    for k, key in enumerate(({0xF7: 1}, {0xF7: 2}, {0xF7: 4}, {0xF7: 8}, {0xF7: 16}, {0xEF: 16})):          # fire, frost, cloud, dragon, double, death
        crowd(); p("pcount", [1] * 6); [p(n, 0, 2 * (n == "drake")) for n in names]; zx.keys(key); t = time.time(); on = set()
        while time.time() - t < .3: on |= {n for n in names if g(n, 3)[2 * (n == "drake")]}
        zx.keys({}); got.append(on == {names[k]} and g("pcount", 6)[k] == 0)
    check("the keys 1 to 6 invoke each its power", all(got), got)
def tiles():
    quiet(); a = under()
    def step(t, life=37):
        p("objs", [122, 152], 1); time.sleep(.1); zx.poke(a(), [t])
        p("inv", 0); p("life", life); p("snared", 0); zx.keys({0xFD: 1}); time.sleep(.25); zx.keys({}); time.sleep(.1); r = g("life")[0], zx.peek(a())[0]
        zx.poke(a(), [0])
        return r
    p("objs", [122, 152], 1); time.sleep(.2); a = under()
    check("spikes hurt and stay", step(15) == (30, 15)); r = step(16); n = sum(g("shots", 16 * NS)[i] == 8 for i in range(0, 16 * NS, 16)); check("the plate shoots two darts", n == 2 and r[1] == 0, (n, r))
    time.sleep(1.5); r = step(17); y = g("objs", 3)[2]; check("the snare bites and holds", r[0] == 34 and g("snared")[0] > 0, r)
    p("snared", 0); check("the bread heals 8", step(18, 10)[0] == 18); check("the apple heals 16", step(19, 10)[0] == 26); check("never above the top", step(19, 30)[0] == 37)
    for i in range(6): p("pcount", 1, i)
    for i in range(6): step(20 + i)
    check("each rune adds its power", all(v == 2 for v in g("pcount", 6)), list(g("pcount", 6)))
    p("objs", [122, 150], 1); time.sleep(.2); a = under()
    for k, name in ((2, "tree"), (3, "grave"), (6, "wall"), (13, "parapet"), (14, "stakes")):
        for dx in range(-2, 3):
            for dy in (-1, 0, 1): zx.poke(a(dx, dy), [0 if (dx, dy) == (0, 0) else k])
        ok = True
        for ks in ({0xFB: 1}, {0xFD: 1}, {0xDF: 1}, {0xDF: 2}, {0xFB: 1, 0xDF: 1}):
            p("objs", [122, 150], 1); c0 = zx.peek_word(s["cam"]); zx.keys(ks); time.sleep(.8); zx.keys({}); time.sleep(.1); o = g("objs", 3); ok &= abs(o[1] - 122) <= 14 and abs(o[2] - 150) <= 14 and zx.peek_word(s["cam"]) == c0
        check(f"no way through: {name}", ok, tuple(o[1:3]))
def guards():
    quiet(); p("objs", [122, 170], 1); a = under()
    for dx in (-1, 0, 1): 
        for dy in range(-8, 1): zx.poke(a(dx, dy), [0])
    p("nspr", 1); enemy(1, 2, 122, 100, 2, 4); zx.poke(s["objs"] + 16 + 10, [200, 2, 6, 0]); p("objs", [122, 160, 0], 1); q = score()
    zx.keys({0x7F: 1}); time.sleep(1.6); zx.keys({}); check("a crouched guard is safe", score() == q and objs()[1][11] == 2, objs()[1].hex(" "))
    zx.poke(s["objs"] + 16 + 10, [200, 2, 12, 1]); zx.keys({0x7F: 1}); time.sleep(2); zx.keys({}); check("up, he falls after two hits", score() - q == 50 and objs()[1][0] == 255, (score() - q, objs()[1][0]))
    enemy(1, 2, 60, 100, 2, 4); zx.poke(s["objs"] + 16 + 10, [5, 2, 6, 0]); seen = set(); shot = False; t = time.time()
    while time.time() - t < 4: seen.add(objs()[1][12]); shot |= any(g("shots", 16 * NS)[i] == 8 for i in range(0, 16 * NS, 16))
    check("he rises, shoots and crouches", seen == {6, 12} and shot, (seen, shot))
    p("nspr", 0); p("shots", [255] + [0] * 15); 
    p("objs", [122, 160], 1); time.sleep(.2); a = under(); zx.poke(a(0, -3), [2]); q = score(); p("objs", [0], 3); zx.keys({0x7F: 1}); t = time.time(); far = 255
    while time.time() - t < 2:
        d = g("shots", 16 * NS); far = min([far] + [d[i + 2] for i in range(0, 16 * NS, 16) if d[i] == 6])
    zx.keys({}); check("a tree stops the fire", far > 160 - 56, far)
def walls():
    """A trooper on each side of a wall that it cannot cross: it goes round or turns, it never jumps."""
    quiet(); p("objs", [122, 160], 1); time.sleep(.3); a = under(); worst = 0; met = 0
    for dx in range(-4, 5): zx.poke(a(dx, -3), [6])
    for x, y in ((60, 60), (122, 70), (180, 60), (90, 90)):
        p("life", 37); p("inv", 4); enemy(1, 1, x, y, 5); p("nspr", 1); last = None; t = time.time()
        while time.time() - t < 5:
            o = objs()[1]
            if last and o[0] == 1 and last[2] < 206: worst = max(worst, abs(o[1] - last[1]), abs(o[2] - last[2]))
            met += o[4] == 7; last = o; p("inv", 4)
        p("nspr", 0)
    check("they met the wall", met > 0, met); check("and never jumped", worst <= 12, worst)
def frost():
    """In the arena: the boss thaws after half the time of the troops."""
    p("warp", [190, 0]); p("event", 3); time.sleep(2.5); p("force", 1); time.sleep(.6); p("force", 0); time.sleep(1.5); p("inv", 250); p("life", 37); p("pcount", [1] * 6); p("cast", 2)
    moved = {1: 0, 2: 0}; last = None; a0 = s["frozen"]; t = time.time()
    while time.time() - t < 8:
        f = g("frozen")[0]; o = objs(); f2 = g("frozen")[0]
        if last and f and last[0]:
            for i in moved:
                if o[i][1:6] != last[1][i][1:6]: moved[i] = max(moved[i], f)
        last = f2, o
    check("the boss moves again at half the frost", 30 <= moved[1] <= 44, moved); check("the troops do not", moved[2] == 0, moved)
def again():
    """No power is invoked, nor its charge spent, while its own effect goes on."""
    for k, (name, var, secs) in enumerate((("fire", "firet", 2.5), ("frost", "frozen", 6), ("poison", "cloudt", 8), ("dragon", "drake", 4), ("double", "twint", 8), ("sudden death", "deatht", 1))):
        crowd(); p("pcount", [5] * 6); v = lambda: zx.peek(s[var] + 2 * (var == "drake"))[0]; p("cast", k + 1); t = time.time()
        while not v() and time.time() - t < 1: pass
        a = v(); p("cast", k + 1); time.sleep(.13); b = v(); n = g("pcount", 6)[k]; check(f"{name}: once", n == 4 and a > 0 and b <= a, (n, a, b)); t = time.time()
        while v() and time.time() - t < secs + 3: time.sleep(.05)
        time.sleep(.2); p("cast", k + 1); time.sleep(.3); check("  and again when it is over", g("pcount", 6)[k] == 3, g("pcount", 6)[k])
    crowd(); p("pcount", [5] * 6); p("flash", 8); p("cast", 6); time.sleep(.3); check("a flash of something else does not stop sudden death", g("pcount", 6)[5] == 4, g("pcount", 6)[5])
    late = []
    for k in range(6):
        crowd(); p("pcount", [5] * 6); p("hudd", 2); time.sleep(.6); a = panel(k); p("cast", k + 1); time.sleep(.35); b = panel(k); time.sleep(5); c = panel(k)
        if a[0] != a[1] or b[0] != b[1] or b == a or c != b: late.append(k + 1)
    check("the panel shows it at once, on both screens", not late, late)
def panel(k): return [b"".join(zx.peek_bank(b, 0x10E0 + 256 * r + 21 + 2 * k, 1) for r in range(8)) for b in (5, 7)]
def best():
    """The best score goes up with the score, on both screens."""
    quiet(); p("high_score", [0, 0x50, 0]); p("score", [0, 0x49, 0x90]); p("hudd", 2); time.sleep(.5); check("below it, it stays", g("high_score", 3).hex() == "005000")
    enemy(1, 1, 60, 80, 1); p("nspr", 1); p("cast", 6); p("pcount", [1] * 6); time.sleep(.2); p("cast", 6); time.sleep(.8); check("over it, it goes with it", score() > 5000 and g("high_score", 3) == g("score", 3), (score(), g("high_score", 3).hex()))
    cells = lambda b, c: [zx.peek_bank(b, 0x10C0 + 256 * r + c, 4) for r in range(8)]
    check("and both screens show it", cells(5, 10)[2:7] == cells(7, 10)[2:7] == [bytes(x) for x in map(bytes, cells(5, 3)[2:7])], (cells(5, 3)[2:7], cells(5, 10)[2:7]))
def rain():
    """The rain of Gullveig is of flames, whoever shot last, and sweeps the screen down to the last row."""
    p("stage", 3); p("warp", 190, 0); p("event", 3); time.sleep(2); p("force", 1); time.sleep(.8); p("force", 0); time.sleep(1.5); p("nspr", 2); n = s["NSHOT"]; last = {}; ends = []; kinds = set(); hurt = 0; t = time.time(); zx.keys({0x7F: 1})
    while time.time() - t < 30:
        hurt += g("life")[0] < 37; p("life", 37); p("glow", 38); p("bosshp", 61); p("inv", 0); p("bpat", 5); p("bcnt", 9); zx.poke(s["objs"] + 1, [122, 190]); zx.poke(s["objs"] + 32, [255]); d = zx.peek(s["shots"], 16 * n)
        for i in range(n):
            o = d[16 * i:16 * i + 16]; falls = o[0] < 17 and o[8:10] == b"\0\0" and 0 < o[11] < 128           # straight down
            if i in last and (not falls or o[2] < last[i][1]): ends.append(last.pop(i))
            if falls: last[i] = o[1], o[2]; kinds.add(o[0])
    zx.keys({}); low = [x for x, y in ends if y >= 196]; check("only flames fall", kinds == {13}, kinds); check("most go down to the last row, from side to side", len(low) > .6 * len(ends) > 6 and min(low) < 60 and max(low) > 180, (len(low), len(ends), min(low, default=0), max(low, default=0))); check("and hurt the wizard there", hurt > 0, hurt)
def boulder():
    """On the head a boulder takes twice what it takes on the tiles around, and nothing beyond."""
    quiet(); p("p_hard", 1); lost = {}; at = s["shots"] + 16 * s["NBOLT"]
    for dx, dy in ((0, 0), (10, 0), (0, -10), (18, 0), (-18, 0), (0, 18), (0, -18), (18, 18), (34, 0), (0, 34), (-34, -34)):
        p("objs", [122, 140], 1); p("inv", 0); p("life", 37); p("glow", 38); x, y = 124 + dx, 145 + dy
        zx.poke(at, [12, x, y, 0, 2, 0, 0, 0, 0, 0, 0, 0, 2, y, 0, 0x46]); time.sleep(.5); lost[dx, dy] = 37 - g("life")[0]
    near = {k: v for k, v in lost.items() if max(map(abs, k)) < 12}; side = {k: v for k, v in lost.items() if 12 < max(map(abs, k)) < 24}; far = {k: v for k, v in lost.items() if max(map(abs, k)) > 24}
    check("on him: more than half of his life", set(near.values()) == {20}, near); check("on the tiles around: half of that", set(side.values()) == {10}, side); check("beyond them: nothing", set(far.values()) == {0}, far)
def friends():
    """A boulder kills the troops it falls on or beside, for the wizard's good, and never the boss."""
    quiet(); at = s["shots"] + 16 * s["NBOLT"]
    def fall(x, y): zx.poke(at, [12, x, y, 0, 2, 0, 0, 0, 0, 0, 0, 0, 2, y, 0, 0x46]); time.sleep(.5)
    for kind in range(1, 6):
        got = {}
        for d in ((0, 0), (18, 0), (-18, 18), (0, -18), (36, 0), (-36, 0), (0, 36)):
            quiet(); p("objs", [20, 190], 1); enemy(1, kind, 120, 100, 3); p("nspr", 1); q = score(); fall(122 + d[0], 105 + d[1]); got[d] = score() - q; p("nspr", 0)
        check(f"kind {kind}", all((v > 0) == (max(map(abs, d)) < 25) for d, v in got.items()), got)
    p("stage", 5); p("warp", [190, 0]); p("event", 3); time.sleep(2); p("force", 1); time.sleep(.8); p("force", 0); time.sleep(.6); p("lives", 9); p("life", 37); p("bosshp", 61); p("bossf", 0); o = g("objs", 19)[17:]
    fall(o[0] + 10, o[1] + 10); check("the boss does not mind", g("bosshp")[0] == 61 and g("bossf")[0] == 0, g("bosshp")[0])
def mage():
    """A mage throws now an orb that turns after him, now a fast fireball."""
    quiet(); n = {11: 0, 13: 0}; turned = 0; speed = []; last = {}; p("objs", [30, 170], 1); p("p_mix", [3] * 8); t = time.time()
    while time.time() - t < 30:
        p("life", 37); p("inv", 4); p("nspr", 1); enemy(1, 3, 200, 70, 3, 1); p("objs", [1], 26); zx.keys({0xDF: 1 + (int(time.time() - t) // 2 % 2)}); time.sleep(.05); d = g("shots", 16 * NS)
        for i in range(NBOLT, NS):
            o = d[16 * i:16 * i + 16]; v = tuple(int.from_bytes(o[a:a + 2], "little", signed=True) / 256 for a in (8, 10))
            if o[0] in n and (i not in last or last[i][0] != o[0] or o[5] < last[i][2]): n[o[0]] += 1
            elif o[0] == 11 and v != last[i][1]: turned += 1
            if o[0] == 13: speed.append(max(map(abs, v)))
            last[i] = o[0], v, o[5]
    zx.keys({}); check("both, by lot", min(n.values()) > .25 * sum(n.values()) > 2, n); check("the orbs turn", turned > 5, turned); check("the fireballs are fast", set(speed) == {6}, set(speed))
def slay():
    """Sudden death takes less from the boss of each stage, and at most a twentieth from the last."""
    took = []
    for k in range(8):
        p("stage", k); p("warp", [190, 0]); p("event", 3); time.sleep(2); p("force", 1); time.sleep(.8); p("force", 0); time.sleep(.6); p("lives", 9); p("life", 37); p("bosshp", 61); p("bossf", 0); p("pcount", [1] * 6); p("cast", 6); time.sleep(.5)
        took.append(round((61 - g("bosshp")[0] - g("bossf")[0] / 256) / .61, 1))
    check("less in each stage", all(a > b for a, b in zip(took, took[1:])), took); check("the last one, 5 % at most", 0 < took[7] <= 5)
try: time.sleep(1); dict(powers=powers, tiles=tiles, guards=guards, walls=walls, frost=frost, again=again, best=best, rain=rain, boulder=boulder, friends=friends, mage=mage, slay=slay)[sys.argv[1]]()
finally: zx.close()
print("PASS" if not fails else f"{fails} FAILED"); sys.exit(bool(fails))
