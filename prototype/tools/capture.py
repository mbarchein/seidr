"""capture.py NAME NSPR: a still and a short animation of the engine running."""
import sys, time
from zx import Spectrum, symbols, screen_to_png, save_apng
name, n = sys.argv[1], int(sys.argv[2])
s = symbols(f"build/{name}/engine.sym"); zx = Spectrum(f"build/{name}/engine.sna")
try:
    zx.poke(s["nspr"], [n]); time.sleep(1.2); fr = []
    for i in range(45):
        zx.pause(); fr.append(zx.peek_bank(7 if zx.peek(s["port"])[0] & 8 else 5, 0, 6912)); zx.resume(); time.sleep(.06)
    save_apng(fr, f"build/{name}/anim.png", 120)
    for i in (0, 22, 44): screen_to_png(fr[i], f"build/{name}/still{i}.png", 2)
finally: zx.close()
