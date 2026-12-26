"""profile.py NAME NSPR: T-states an update, without waiting for the frame, by situation."""
import re, sys, time
from zx import Spectrum, symbols
name, n = sys.argv[1], int(sys.argv[2]); s = symbols(f"build/{name}/engine.sym"); zx = Spectrum(f"build/{name}/engine.sna")
def run(what, secs=4):
    zx.pause(); zx.cmd("reset-tstates-partial"); a = zx.peek_word(s["updates"]); zx.resume(); time.sleep(secs); zx.pause()
    t = int(re.search(r"\d+", zx.cmd("get-tstates-partial")).group()); u = (zx.peek_word(s["updates"]) - a) & 65535; zx.resume(); print(f"{name} {what:24s} {t / u:8.0f} T  {3546900 * 1.0 / (t / u):5.1f} fps", flush=True)
try:
    zx.poke(s["sync"], [0]); zx.poke(s["nspr"], [0]); zx.poke(s["demo"], [0]); time.sleep(1); run("still, alone")
    zx.poke(s["force"], [1]); run("scroll, alone"); zx.poke(s["nspr"], [n]); run("scroll, enemies", 6); zx.poke(s["demo"], [1]); run("scroll, enemies, fire", 6)
    zx.poke(s["force"], [0]); zx.poke(s["demo"], [0]); run("still, enemies", 6)
finally: zx.close()
