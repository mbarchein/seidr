"""measure.py STAGE: frames an update, marching and in the arena, firing and walking."""
import sys, time
from zx import Spectrum, symbols
k = int(sys.argv[1]); s = symbols("build/game/engine.sym"); zx = Spectrum("build/game/engine.sna", 10300 + k)
def rate(sec, live=lambda: 0):
    f, u = zx.peek_word(s["frames"]), zx.peek_word(s["updates"]); t = time.time()
    while time.time() - t < sec: live(); time.sleep(.3)
    return round(((zx.peek_word(s["frames"]) - f) & 65535) / ((zx.peek_word(s["updates"]) - u) & 65535), 2)
def alive(): zx.poke(s["life"], [37]); zx.poke(s["glow"], [38])
def begin(warp): zx.poke(s["warp"], list(warp.to_bytes(2, "little"))); zx.poke(s["stage"], [k]); zx.poke(s["event"], [3]); time.sleep(2.2)
try:
    time.sleep(1.2); begin(8); zx.poke(s["demo"], [1]); zx.poke(s["force"], [1]); a = rate(14, alive); begin(188); zx.poke(s["demo"], [1])
    def boss(): alive(); zx.poke(s["bosshp"], [61])
    time.sleep(1.5); b = rate(10, boss); print(f"stage {k + 1}: march {a}, boss {b} frames an update", "ok" if max(a, b) < 3.1 else "SLOW")
finally: zx.close()
