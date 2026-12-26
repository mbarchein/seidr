"""capture.py march|POWER: animations of the engine running, build/k1/*.png."""
import sys, time
from zx import Spectrum, symbols, save_apng
s = symbols("build/k1/engine.sym"); zx = Spectrum("build/k1/engine.sna")
def record(name, n, first=lambda: 0):
    fr = []; first()
    for _ in range(n): zx.pause(); fr.append(zx.peek_bank(7 if zx.peek(s["port"])[0] & 8 else 5, 0, 6912)); zx.resume(); time.sleep(.05)
    save_apng(fr, f"build/k1/{name}.png", 120)
try:
    zx.poke(s["nspr"], [6]); time.sleep(1.2)
    if sys.argv[1] == "march": record("anim", 70)
    else:
        for name in sys.argv[1:]: k = ("fire", "death", "dragon", "frost", "poison", "double").index(name) + 1; zx.poke(s["life"], [37]); record(name, 32, lambda: zx.poke(s["cast"], [k])); time.sleep(1.5)
finally: zx.close()
