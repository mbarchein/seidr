"""test_flow.py start|modes|deaths|souls|stages [FIRST LAST]: the game goes from the title to the end as it should."""
import sys, time
from zx import Spectrum, symbols
what = sys.argv[1]; D = "build/game/"; s = symbols(D + "engine.sym"); zx = Spectrum(D + ("game.sna" if what in ("start", "modes", "deaths") else "engine.sna")); fails = 0
g = lambda n: zx.peek(s[n])[0]; p = lambda n, *v: zx.poke(s[n], list(v))
def check(w, good, info=""):
    global fails; fails += not good; print("ok  " if good else "FAIL", w, info, flush=True)
def until(f, secs=12):
    t = time.time()
    while time.time() - t < secs:
        if f(): return True
        time.sleep(.1)
    return False
def running(): a = zx.peek_word(s["updates"]); time.sleep(.4); return zx.peek_word(s["updates"]) != a
def space(): time.sleep(.4); zx.keys({0x7F: 1}); time.sleep(.3); zx.keys({})
try:
    time.sleep(1.5)
    if what in ("start", "deaths"):
        screen = lambda: zx.peek_bank(5, 0, 6144) == open(D + "loading.scr", "rb").read()[:6144]
        check("the loading screen stays, with the music", screen() and not running() and any(zx.peek(s["m_ay"], 11)[8:11])); space(); time.sleep(2); check("a key brings the title", not screen()); check("the title waits", not running()); space(); check("space begins stage 1", until(running) and g("stage") == 0 and g("lives") == 3 and g("easy") == 0)
    if what == "modes":
        import stages
        signed = lambda n: (g(n) + 128) % 256 - 128; press = lambda b: (time.sleep(.4), zx.keys({0xF7: b}), time.sleep(.3), zx.keys({}))
        space(); time.sleep(2)
        for b, name, ease in ((1, "1: easy", s["EASE"]), (2, "2: normal", 0), (1, "1: easy again", s["EASE"]), (0, "space: normal", 0)):
            press(b) if b else space(); check(name, until(running) and g("easy") == ease and g("lives") == 3, (g("easy"), g("lives")))
            for k in (0, 5): p("stage", k); p("event", 3); time.sleep(1); space(); until(running); time.sleep(1); check(f"  the wait of stage {k + 1}", signed("p_wait") == stages.STAGES[k][8] + ease, signed("p_wait"))
            p("lives", 0); p("event", 2); time.sleep(2.5); space(); time.sleep(2.5); check("  over, and the title waits", not running())
    if what == "deaths":
        spikes = lambda: (zx.poke(s["map"] + 1408, [15] * 640), zx.poke(s["objs"] + 1, [122, 130]))
        own = zx.peek(s["ftab"] + 24, 6)
        for n in (2, 1):
            p("nspr", 0); p("glow", 5); p("score", 1, 0x23, 0x45); p("inv", 0); p("life", 1); spikes(); zx.keys({0xFD: 1}); check(f"a death leaves {n} lives", until(lambda: g("lives") == n)); zx.keys({}); zx.poke(s["map"] + 1408, [0] * 640);
            check("  he falls, and stays there", g("finev") == 3 and until(lambda: zx.peek(s["ftab"] + 24, 2) == zx.peek(s["ftab"] + 26, 2) == (s["fall"] + 192).to_bytes(2, "little"), 4) and g("life") == 0)
            check("  another one comes: full life, some light, his own frames", until(lambda: g("finev") == 0, 4) and g("life") > 25 and g("glow") >= 15 and zx.peek(s["ftab"] + 24, 6) == own, (g("life"), g("glow")))
        spikes()
        p("inv", 0); p("life", 1); zx.keys({0xFD: 1}); p("souls", 0x23); check("the last one falls and gives back the souls", until(lambda: g("finev") == 4, 6) and until(lambda: 0 < g("souls") < 0x23, 3), hex(g("souls"))); zx.keys({}); top = 0; t0 = time.time()
        while g("finev") == 4 and time.time() - t0 < 14: d = zx.peek(s["shots"], 16 * s["NSHOT"]); top = max(top, sum(d[i] == 19 for i in range(0, len(d), 16))); dark = max(zx.peek(s["cdim"], 1408)); time.sleep(.1)
        check("  all of them, and the colours go out", g("souls") == 0 and dark == 0, (top, "at once", round(time.time() - t0, 1), "s")); check("the game is over", until(lambda: not running(), 5)); time.sleep(2); check("the best score is kept", bytes(zx.peek(s["high_score"], 3)) > bytes([0, 0x50, 0]), zx.peek(s["high_score"], 3).hex())
        space(); time.sleep(1); space(); check("and another game begins", until(running) and g("lives") == 3 and zx.peek(s["score"], 2) == b"\0\0")
    if what == "souls":
        p("event", 3); time.sleep(2.5); p("nspr", 0); p("lives", 3); p("souls", 0x98)
        def soul(): o = zx.peek(s["objs"], 3); zx.poke(s["shots"] + 16 * s["NBOLT"], [19, o[1], o[2], 0, 80, 0, 0, 0, 0, 0, 0, 0, 6, 0, 0, 0x47]); time.sleep(.5)
        color = lambda: [zx.peek_bank(b, 0x1AF1, 2).hex() for b in (5, 7)]
        soul(); check("99 souls", g("souls") == 0x99 and g("lives") == 3 and color() == ["4747"] * 2, (hex(g("souls")), color()))
        soul(); check("the hundredth: 00, in flashing red, and a life", g("souls") == 0 and g("lives") == 4 and color() == ["c2c2"] * 2, (hex(g("souls")), g("lives"), color()))
        soul(); check("the count goes on", g("souls") == 1); time.sleep(4.5); check("and white again", color() == ["4747"] * 2, color())
    if what == "stages":
        a, b = map(int, sys.argv[2:4] or (0, 7))
        for k in range(a, b + 1):
            p("warp", 190, 0)
            if k == a: p("stage", k); p("event", 3); time.sleep(2)
            p("force", 1); check(f"stage {k + 1}: the arena", until(lambda: g("arena") == 1) and g("stage") == k); p("force", 0); p("lives", 5); a = zx.peek(s["score"], 3).hex(); p("bosshp", 1)
            zx.poke(s["cast"], [6]); p("pcount", *[9] * 6); p("cast", 6)
            if k < 7: check("  its boss dies and the next stage begins", until(lambda: g("stage") == k + 1 and g("arena") == 0 and running(), 25))
            else:
                crown = lambda: zx.peek(s["map"] + 55)[0]; at = lambda: tuple(zx.peek(s["objs"] + 1, 2)); clock = lambda: zx.peek_word(s["frames"]); cue = {}; pos = {}; kinds = set()
                check("  the emperor dies and leaves his crown", until(lambda: g("fin") >= 5 and crown() == 8, 20))
                a0 = s["wint"]; n = s["fin"] + 1 - a0; word = lambda d, k: d[s[k] - a0] | d[s[k] + 1 - a0] << 8; f = 5; shots = []; p("glow", 25); p("life", 37)
                while f >= 2:                                                                    # (one reading a time, all of the same update)
                    d = zx.peek(a0, n); f, c, w = d[s["fin"] - a0], word(d, "frames"), d[0]
                    if f and f not in cue: cue[f] = c; pos[f] = at()
                    if f == 11 and w > len(shots): shots += [c] * (w - len(shots)); d = zx.peek(s["shots"], 16 * s["NSHOT"]); kinds |= {d[i] for i in range(0, len(d), 16) if d[i] not in (17, 255)}
                    if f == 11 and w == 14: cracked = zx.peek(s["tiles"] + 256, 32)
                    if f == 5: whole = zx.peek(s["tiles"] + 256, 32)
                check("  the wizard goes to it and stands there", pos.get(8) == (112, 96), pos); check("  steps back", pos.get(11) == (112, 160)); check("  sixteen shots of six kinds, and the crown cracks", kinds >= {6, 11, 13, 14, 15, 16} and len(shots) == 16 and cracked != whole, (kinds, len(shots)))
                late = {k: cue.get(k, 9999) - v for k, v in {6: 64, 7: 256, 8: 384, 9: 640, 10: 896, 11: 1034, 12: 1536, 2: 1680, 3: 1824}.items()}; check("  each thing on its bar", all(-4 <= v <= 6 for v in late.values()), late); off = [c - 1034 - 32 * k for k, c in enumerate(shots)]; check("  each shot on its beat", all(0 <= v <= 6 for v in off), off)
                check("  his light and his life do not go down", g("glow") >= 20 and g("life") > 30, (g("glow"), g("life")))
                check("  and the page of the end", until(lambda: g("stage") == 8 and not running(), 25), round(clock() / 50, 1)); time.sleep(2); space(); time.sleep(2.5); space(); time.sleep(1); check("  no page of defeat: the title is next", not running()); space(); check("  and another game begins", until(running) and g("lives") == 3)
finally: zx.close()
print(what, "PASS" if not fails else "FAIL"); sys.exit(bool(fails))
