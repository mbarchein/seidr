"""hot.py STAGE [march]: where the time goes in the arena: the address each interrupt breaks in, by routine."""
import sys, time, bisect, collections
from zx import Spectrum, symbols
s = symbols("build/game/engine.sym"); k = int(sys.argv[1]); march = len(sys.argv) > 2; zx = Spectrum("build/game/engine.sna", 10900 + k); p = lambda n, *v: zx.poke(s[n], list(v))
names = sorted((a, n) for n, a in s.items() if "." not in n and 0x5B00 <= a < 0xC000 and not n.isupper() and n[:2] != "x_"); at = [a for a, _ in names]; c = collections.Counter(); fine = collections.Counter(); shots = []
try:
    time.sleep(1.2); p("stage", k)
    if not march: p("warp", 188, 0)
    p("event", 3); time.sleep(2.2); p("force", 1); time.sleep(.6); p("force", int(march)); p("demo", 1); p("sync", 0); t = time.time(); i = 0
    while time.time() - t < 45:
        if i % 20 == 0:
            for n, v in (("life", 37), ("glow", 38), ("bosshp", 61), ("lives", 9)): p(n, v)
        pc = zx.peek_word(s["isr.ret"]); c[names[bisect.bisect(at, pc) - 1][1]] += 1; fine[pc & ~15] += 1; i += 1
        if i % 10 == 0: d = zx.peek(s["shots"], 16 * s["NSHOT"]); shots.append(sum(d[j] != 255 for j in range(0, len(d), 16)))
        time.sleep(.023)
finally: zx.close()
n = sum(c.values()); print(f"stage {k + 1}", n, "samples, shots", round(sum(shots) / len(shots), 1), " ".join(f"{a} {v * 100 / n:.0f}%" for a, v in c.most_common(16)))
