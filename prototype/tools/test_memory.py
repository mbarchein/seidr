"""test_memory.py STAGE [SECONDS] [arena]: what must not change does not change (map, tiles, graphics), and the ring matches the map."""
import sys, time
from zx import Spectrum, symbols
import stages
k = int(sys.argv[1]); secs = float(sys.argv[2]) if len(sys.argv) > 2 else 12; D = "build/game/"; s = symbols(D + "engine.sym"); zx = Spectrum(D + "engine.sna", 10400 + k); ok = True
tl = stages.tiles(k) + stages.fixed(); rd = lambda f: open(D + f, "rb").read()
def ring_bad():
    """Cells of the ring that are not the map's, with the engine stopped between updates."""
    cam, top, ring, m = zx.peek_word(s["cam"]), zx.peek(s["top"])[0], zx.peek(s["ring"], 5632), zx.peek(s["map"], 2048); b = set()
    for y in range(176):
        wy = (cam + y) % 2048; r = (top + y) % 176
        for c in range(32):
            t = m[wy // 16 * 16 + c // 2]
            if ring[r * 32 + c] != tl[t * 32 + wy % 16 * 2 + c % 2]: b.add((wy, c))
    return b
try:
    time.sleep(1.2); zx.poke(s["stage"], [k]); arena = "arena" in sys.argv
    if arena: zx.poke(s["warp"], [188, 0])
    zx.poke(s["event"], [3]); time.sleep(2.5); zx.poke(s["demo"], [1]); zx.poke(s["force"], [1]); t0 = time.time(); n = 0
    level = stages.level(k); start = zx.peek(s["posts"], 128); ok = start == level[1]
    while time.time() - t0 < secs and ok:
        for v, x in (("life", 37), ("glow", 38), ("lives", 9), ("bosshp", 61)): zx.poke(s[v], [x])
        time.sleep(.5); zx.poke(s["hold"], [1]); time.sleep(.25); b = ring_bad(); n += 1
        if b: ok = False; print("ring wrong", len(b), sorted(b)[:12])
        if zx.peek(s["tiles"], len(tl)) != tl: ok = False; print("tiles changed")
        for bank in (0, 1, 3, 4, 6, 7):
            g = rd(f"bank{bank}.bin"); at = 0x1B00 if bank == 7 else 0; m = zx.peek_bank(bank, at, len(g)); lo, hi = {4: (s["FRONT"] - 0xC000, s["FRONT_END"] - 0xC000), 6: (0, 10368)}.get(bank, (0, 0))
            d = [i for i in range(len(g)) if g[i] != m[i] and not lo <= i < hi]
            if d: ok = False; print("bank", bank, "changed", len(d), "bytes from", hex(d[0]), "to", hex(d[-1]))
        size = s["type_boss"] - s["ftab"]; at = 27 + 16384 + s["ftab"] - 0x8000; f0, f1 = open(D + "engine.sna", "rb").read()[at:at + size], zx.peek(s["ftab"], size); lo = s["ftab_boss"] - s["ftab"]
        d = [i for i in range(size) if f0[i] != f1[i] and not lo <= i < lo + 48]
        if d: ok = False; print("table of graphics changed", d[:9])
        zx.poke(s["hold"], [0])
finally: zx.close()
print("stage", k + 1, n, "looks", "PASS" if ok else "FAIL"); sys.exit(not ok)
