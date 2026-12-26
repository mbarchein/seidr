"""test_tape.py: load the tape as a 128K does; the title must come up with its memory as assembled, and the game begin."""
import sys, time
from zx import Spectrum, symbols
D = "build/game/"; s = symbols(D + "game.sym"); zx = Spectrum(None); ok = False
try:
    time.sleep(2); print(zx.cmd(f"smartload {D}seidr.tap")[:100]); t = time.time()
    while time.time() - t < 45:
        time.sleep(1)
        if zx.peek(s["main"], 8) == open(D + "tapemain", "rb").read()[s["main"] - 0x5B00:][:8] and zx.peek_word(s["frames"]) > 20: ok = True; break
    print("title after", round(time.time() - t), "s")
    for b in (0, 1, 3, 4, 6):
        want = open(D + f"bank{b}.bin", "rb").read(); got = zx.peek_bank(b, 0, len(want)); lo, hi = (s["FRONT"] - 0xC000, s["FRONT_END"] - 0xC000) if b == 4 else (0, 0); good = got[:lo] + got[hi:] == want[:lo] + want[hi:]; ok &= good; print("bank", b, "ok" if good else "WRONG")
    want = open(D + "bank7.bin", "rb").read(); good = zx.peek_bank(7, 0x1B00, len(want)) == want; ok &= good; print("bank 7", "ok" if good else "WRONG")
    good = zx.peek_bank(5, 0, 6912) == open(D + "loading.scr", "rb").read(); ok &= good; print("the loading screen stays", "ok" if good else "WRONG")
    zx.keys({0x7F: 1}); time.sleep(.3); zx.keys({}); time.sleep(3); zx.keys({0x7F: 1}); time.sleep(.3); zx.keys({}); time.sleep(12); a = zx.peek_word(s["updates"]); time.sleep(1); n = zx.peek_word(s["updates"]) - a; ok &= n > 10; print("updates in a second of play:", n)
finally: zx.close()
print("PASS" if ok else "FAIL"); sys.exit(not ok)
