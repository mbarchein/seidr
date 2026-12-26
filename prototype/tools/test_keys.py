"""The wizard walks and faces the eight directions with Q A O P."""
import time
from zx import Spectrum, symbols
s = symbols("build/game/engine.sym"); zx = Spectrum("build/game/engine.sna")
Q, A, O, P = (0xFB, 1), (0xFD, 1), (0xDF, 2), (0xDF, 1); ok = True
try:
    time.sleep(1.5); zx.poke(s["nspr"], [0]); zx.poke(s["map"] + 1408, [0] * 640); time.sleep(.3)
    for d, ks in enumerate(([Q], [Q, P], [P], [A, P], [A], [A, O], [O], [Q, O])):
        zx.poke(s["objs"] + 1, [120, 32 + 130])                 # low enough: north walks, not scrolls
        rows = {}
        for r, b in ks: rows[r] = rows.get(r, 0) | b
        zx.keys(rows); time.sleep(.45); zx.keys({}); o = zx.peek(s["objs"], 4)
        want = ((0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1))[d]
        sg = lambda v: (v > 0) - (v < 0); got = (sg(o[1] - 120), sg(o[2] - 162)); good = got == want and o[3] == d; ok &= good
        print(d, "ok" if good else "FAIL", "moved", o[1] - 120, o[2] - 162, "facing", o[3])
finally: zx.close()
print("PASS" if ok else "FAIL")
