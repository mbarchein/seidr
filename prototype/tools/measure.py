"""measure.py NAME [counts...]: T-states an update takes, with ZEsarUX; captures."""
import sys, time
from zx import Spectrum, symbols, screen_to_png
name = sys.argv[1]; counts = [int(a) for a in sys.argv[2:]] or [0, 8, 16, 24]
s = symbols(f"build/{name}/engine.sym"); FRAME = 70908
zx = Spectrum(f"build/{name}/engine.sna")
def grab(path):
    zx.pause(); p = zx.peek(s["port"])[0]
    screen_to_png(zx.peek_bank(7 if p & 8 else 5, 0, 6912), path, 2)
    raw = zx.peek_bank(7 if p & 8 else 5, 0, 6912); open(path[:-3] + "scr", "wb").write(raw); zx.resume()
try:
    time.sleep(1.5)
    for i in range(3): grab(f"build/{name}/shot{i}.png"); time.sleep(1.3)
    zx.poke(s["sync"], [0])
    for n in counts:
        zx.poke(s["nspr"], [n]); time.sleep(.5)
        def rd():
            zx.pause(); f, u = zx.peek_word(s["frames"]), zx.peek_word(s["updates"]); zx.resume(); return f, u
        f0, u0 = rd(); time.sleep(5); f1, u1 = rd()
        f, u = (f1 - f0) & 65535, (u1 - u0) & 65535
        print(f"{name} sprites={n:2d}+1 updates={u} frames={f} T/update={f * FRAME / u:8.0f} fps={50 * u / f:.1f}")
    zx.poke(s['always'], [1]); time.sleep(.3); f0, u0 = rd(); time.sleep(5); f1, u1 = rd()
    print(f"{name} same, attributes every update: {((f1-f0)&65535)*FRAME/((u1-u0)&65535):8.0f}")
finally: zx.close()
