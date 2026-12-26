"""profile.py STAGE...: T-states an update in the arena, firing, without waiting for the frame; two frames are 141,816."""
import re, sys, time
from zx import Spectrum, symbols
s = symbols("build/game/engine.sym")
for k in map(int, sys.argv[1:]):
    zx = Spectrum("build/game/engine.sna", 10800 + k); p = lambda n, *v: zx.poke(s[n], list(v))
    try:
        time.sleep(1.2); p("stage", k); p("warp", 188, 0); p("event", 3); time.sleep(2.2); p("force", 1); time.sleep(.6); p("force", 0); p("demo", 1); p("sync", 0); r = []
        for _ in range(14):
            for n, v in (("life", 37), ("glow", 38), ("bosshp", 61), ("lives", 9)): p(n, v)
            zx.pause(); zx.cmd("reset-tstates-partial"); a = zx.peek_word(s["updates"]); zx.resume(); time.sleep(1); zx.pause()
            t = int(re.search(r"\d+", zx.cmd("get-tstates-partial")).group()); u = (zx.peek_word(s["updates"]) - a) & 65535; zx.resume(); r.append(t / max(u, 1))
        r.sort(); print(f"stage {k + 1} arena: mean {sum(r) / len(r):7.0f}  worst second {r[-1]:7.0f} T", flush=True)
    finally: zx.close()
