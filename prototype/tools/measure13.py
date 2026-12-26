"""measure13.py NAME NSPR: frames an update in play, by situation (3 is the aim: 16.7 fps)."""
import sys, time
from zx import Spectrum, symbols
name, n = sys.argv[1], int(sys.argv[2]); s = symbols(f"build/{name}/engine.sym"); zx = Spectrum(f"build/{name}/engine.sna")
def run(what, secs=4):
    zx.pause(); a, f = zx.peek_word(s["updates"]), zx.peek_word(s["frames"]); zx.resume(); time.sleep(secs); zx.pause()
    b, h = zx.peek_word(s["updates"]), zx.peek_word(s["frames"]); zx.resume(); print(f"{name} {what:22s} {(h - f) / (b - a):.2f} frames an update, {50 * (b - a) / (h - f):.1f} fps", flush=True)
try:
    zx.poke(s["nspr"], [n]); time.sleep(1); run("attract", 8); zx.poke(s["force"], [1]); run("always scrolling", 6); zx.poke(s["force"], [0])
    zx.poke(s["demo"], [0]); run("no scroll", 6)
    for k, t in enumerate(("ring of fire", "sudden death", "dragon", "frost", "poison", "double"), 1): zx.poke(s["demo"], [1]); zx.poke(s["cast"], [k]); run(t, 3)
finally: zx.close()
