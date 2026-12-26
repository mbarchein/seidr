"""test_pages.py: every line of the title, of the pages of the stages, of the defeat and of the end is centred;
and the bars fill in the page of a stage."""
import sys, time
from zx import Spectrum, symbols
N = "build/game/game"; s = symbols(N + ".sym"); zx = Spectrum(N + ".sna"); bad = 0
def look(name, first=0, least=2):
    """The lines in the bank 5, rows FIRST to 21: how far their middle is from that of the screen."""
    global bad; d = zx.peek_bank(5, 0, 6144); row = lambda y: int.from_bytes(d[(y & 0xC0) << 5 | (y & 7) << 8 | (y & 0x38) << 2:][:32], "big"); y = first * 8; off = []
    while y < 176:
        v = 0
        while y < 176 and row(y): v |= row(y); y += 1
        if v: off.append(((255 - v.bit_length() + 1) + 255 - ((v & -v).bit_length() - 1)) / 2 - 127.5)
        y += 1
    good = len(off) >= least and max(map(abs, off)) <= 1; bad += not good; print("ok  " if good else "FAIL", name, off, flush=True)
def space(): zx.keys({0x7F: 1}); time.sleep(.25); zx.keys({})
try:
    time.sleep(2); space(); time.sleep(3); look("title", 17); space(); time.sleep(1.5); look("stage 1")
    def go(stage, event, wait=2.2): zx.poke(s["stage"], [stage]); zx.poke(s["event"], [event]); time.sleep(wait)
    space(); time.sleep(3)
    zx.poke(s["life"], [6]); zx.poke(s["glow"], [3]); zx.poke(s["stage"], [1]); zx.poke(s["event"], [3]); seen = []; t = time.time()
    def bar(col): return sum(bin(v).count("1") for v in zx.peek(0x54E0 + col, 5))                  # the middle line of the bar, on the screen 5
    while time.time() - t < 6: seen.append((bar(2), bar(10))); time.sleep(.1)
    low = min(range(len(seen)), key=lambda i: sum(seen[i])); fill = seen[low:]                      # before it, the page that was there
    up = all(b[0] >= a[0] and b[1] >= a[1] for a, b in zip(fill, fill[1:])); good = up and sum(fill[0]) < 30 and min(fill[-1]) >= 37 and len(set(fill)) > 8; bad += not good; print("ok  " if good else "FAIL", "the bars fill", fill[0], fill[-1], len(set(fill))); space(); time.sleep(2.5)
    for k in range(1, 8): go(k, 3); look(f"stage {k + 1}"); space(); time.sleep(2.5)
    go(7, 1, 3); look("the end"); time.sleep(13); look("the dawn", 20, 1); space(); time.sleep(3); space(); time.sleep(2); space(); time.sleep(3); go(0, 2, 3); look("defeat", 11)
finally: zx.close()
print("PASS" if not bad else "FAIL"); sys.exit(bool(bad))
