"""test_flow.py start|deaths|stages|end: the game goes from the title to the end as it should."""
import sys, time
from zx import Spectrum, symbols
what = sys.argv[1]; D = "build/game/"; s = symbols(D + "engine.sym"); zx = Spectrum(D + ("game.sna" if what in ("start", "deaths") else "engine.sna")); fails = 0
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
        check("the title waits", not running()); space(); check("space begins stage 1", until(running) and g("stage") == 0 and g("lives") == 3)
    if what == "deaths":
        spikes = lambda: (zx.poke(s["map"] + 1408, [15] * 640), zx.poke(s["objs"] + 1, [122, 130]))
        for n in (2, 1):
            p("nspr", 0); p("glow", 5); p("score", 1, 0x23, 0x45); p("inv", 0); p("life", 1); spikes(); zx.keys({0xFD: 1}); check(f"a death leaves {n} lives", until(lambda: g("lives") == n)); zx.keys({}); p("inv", 60)
            check("  and full life and some light", g("life") > 25 and g("glow") >= 18, (g("life"), g("glow")))
        spikes()
        p("inv", 0); p("life", 1); zx.keys({0xFD: 1}); check("the last one ends the game", until(lambda: not running(), 15)); zx.keys({}); time.sleep(2); check("the best score is kept", bytes(zx.peek(s["high_score"], 3)) > bytes([0, 0x50, 0]), zx.peek(s["high_score"], 3).hex())
        space(); time.sleep(1); space(); check("and another game begins", until(running) and g("lives") == 3 and zx.peek(s["score"], 2) == b"\0\0")
    if what == "stages":
        for k in range(8):
            p("warp", 190, 0)
            if k == 0: p("event", 3); time.sleep(2)
            p("force", 1); check(f"stage {k + 1}: the arena", until(lambda: g("arena") == 1) and g("stage") == k); p("force", 0); p("lives", 5); a = zx.peek(s["score"], 3).hex(); p("bosshp", 1)
            zx.poke(s["cast"], [2]); p("pcount", 1, 9, 1, 1, 1, 1); p("cast", 2)
            if k < 7: check("  its boss dies and the next stage begins", until(lambda: g("stage") == k + 1 and g("arena") == 0 and running(), 14))
            else: check("  the emperor dies: the end", until(lambda: g("stage") == 8 and not running(), 14))
finally: zx.close()
print(what, "PASS" if not fails else "FAIL"); sys.exit(bool(fails))
