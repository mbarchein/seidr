"""measure_t.py NAME [counts...]: T-states an update from the emulator's own counter."""
import sys, time, re
from zx import Spectrum, symbols
name = sys.argv[1]; counts = [int(a) for a in sys.argv[2:]] or [0, 8, 16, 24]
s = symbols(f"build/{name}/engine.sym")
zx = Spectrum(f"build/{name}/engine.sna")
def upd(): return zx.peek_word(s["updates"])
def once():
    zx.pause(); zx.cmd("reset-tstates-partial"); u0 = upd(); zx.resume(); time.sleep(4); zx.pause()
    t = int(re.search(r"\d+", zx.cmd("get-tstates-partial")).group()); u = (upd() - u0) & 65535; zx.resume()
    return t / u, u
try:
    time.sleep(1.5); zx.poke(s['sync'], [0]); zx.poke(s['force'], [1])
    for n in counts:
        zx.poke(s["nspr"], [n]); time.sleep(.3); t, u = once()
        print(f"{name} sprites={n:2d}+1 updates={u} T/update={t:8.0f} fps={3546900 / t:.1f}")
    zx.poke(s["always"], [1]); time.sleep(.3); print(f"{name} attributes every update {once()[0]:8.0f}")
finally: zx.close()
