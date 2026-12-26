"""test_pace.py STAGE...: how evenly the updates come while the level scrolls, without fire and with it. A few bytes of code put
in free memory note the frame of each change of screen: 3 frames each is even, a 4 is a jerk."""
import sys, time
from collections import Counter
from zx import Spectrum, symbols
s = symbols("build/game/engine.sym"); zx = Spectrum("build/game/engine.sna", 10400 + int(sys.argv[1])); LOG, HOOK = s["m_log"], s["m_free"]; w = lambda v: [v & 255, v >> 8]; bad = 0; N = 255 - (LOG & 255)
hook = [0x2A, *w(HOOK + 19), 0x3A, *w(s["frames"]), 0x77, 0x2C, 0x28, 3, 0x22, *w(HOOK + 19), 0x3A, *w(s["port"]), 0xC9, 0, 0, *w(LOG)]          # ld hl,(p): ld a,(frames): ld (hl),a: inc l: jr z,+3: ld (p),hl: ld a,(port): ret
def run(k, fire):
    zx.poke(s["warp"], [8, 0]); zx.poke(s["stage"], [k]); zx.poke(s["event"], [3]); time.sleep(2.3); zx.poke(s["force"], [1]); zx.keys({0x7F: 1} if fire else {}); zx.poke(HOOK, hook); zx.poke(s["flip"], [0xCD, *w(HOOK)])
    while zx.peek(HOOK + 19)[0] < 255: zx.poke(s["life"], [37]); zx.poke(s["glow"], [38]); time.sleep(.2)
    zx.keys({}); zx.poke(s["flip"], [0x3A, *w(s["port"])]); d = zx.peek(LOG, N); return Counter((b - a) & 255 for a, b in zip(d, d[1:]))
try:
    time.sleep(1.2)
    for k in map(int, sys.argv[1:]):
        a, b = run(k, 0), run(k, 1); late = sum(v for f, v in b.items() if f > 3); bad += late > 4; print(f"stage {k + 1}: frames an update, only marching {dict(sorted(a.items()))}, firing {dict(sorted(b.items()))}, late {late}", "ok" if late <= 4 else "SLOW", flush=True)
finally: zx.close()
print("PASS" if not bad else "FAIL"); sys.exit(bool(bad))
