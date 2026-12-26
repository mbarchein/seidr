"""test_memory.py NAME NSPR [SECONDS]: what must not change does not change (map,
tiles, graphics), and the background ring matches the map once sprites are lifted."""
import sys, time
from zx import Spectrum, symbols
name, n = sys.argv[1], int(sys.argv[2]); secs = float(sys.argv[3]) if len(sys.argv) > 3 else 12
s = symbols(f"build/{name}/engine.sym"); zx = Spectrum(f"build/{name}/engine.sna"); D = f"build/{name}/"
rd = lambda f: open(D + f, "rb").read(); mp, tl = rd("map.bin"), rd("tiles.bin"); ok = True
def ring_bad():
    """Cells of the ring that are not the map's, with the engine stopped between updates."""
    cam, top, ring, m = zx.peek_word(s["cam"]), zx.peek(s["top"])[0], zx.peek(s["ring"], 5632), zx.peek(s["map"], len(mp)); b = set()
    for y in range(176):
        wy = (cam + y) % 1024; r = (top + y) % 176
        for c in range(32):
            t = m[wy // 16 * 16 + c // 2]
            if ring[r * 32 + c] != tl[t * 32 + wy % 16 * 2 + c % 2]: b.add((wy, c))
    return b
try:
    zx.poke(s["nspr"], [n]); t0 = time.time()
    while time.time() - t0 < secs and ok:
        time.sleep(.5); zx.poke(s["hold"], [1]); time.sleep(.2); b = ring_bad()
        if b: ok = False; print("ring wrong", len(b), sorted(b)[:12])
        if zx.peek(s["tiles"], len(tl)) != tl: ok = False; print("tiles changed")
        for k in (0, 1, 3, 4, 6):
            g = rd(f"bank{k}.bin"); m = zx.peek_bank(k, 0, len(g)); d = [i for i in range(len(g)) if g[i] != m[i]]
            if d: ok = False; print("bank", k, "changed", len(d), "bytes from", hex(d[0]), "to", hex(d[-1]))
        if not ok: print("t", round(time.time() - t0, 1), "cam", zx.peek_word(s["cam"]), "top", zx.peek(s["top"])[0], "objs", zx.peek(s["objs"], 16 * (n + 1)).hex(" ", 16)); print("shots", zx.peek(s["shots"], 176).hex(" ", 16))
        zx.poke(s["hold"], [0])
finally: zx.close()
print(name, "PASS" if ok else "FAIL"); sys.exit(not ok)
