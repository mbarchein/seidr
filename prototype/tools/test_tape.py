"""test_tape.py NAME: load the tape as a 128K does; the game must start with its memory as assembled."""
import sys, time
from zx import Spectrum, symbols
name = sys.argv[1]; D = f"build/{name}/"; s = symbols(D + "engine.sym"); zx = Spectrum(None); ok = False
try:
    time.sleep(2); print(zx.cmd(f"smartload {D}seidr.tap")[:100]); t = time.time()
    while time.time() - t < 45:
        time.sleep(1)
        if zx.peek(s["ring"] - 0, 1) and zx.peek_word(s["updates"]) > 20 and zx.peek(s["main"], 8) == open(D + "tapemain", "rb").read()[s["main"] - 0x5B00:][:8]: ok = True; break
    print("running after", round(time.time() - t), "s"); a = zx.peek_word(s["updates"]); time.sleep(1); ok &= zx.peek_word(s["updates"]) - a > 10
    for b in (0, 1, 3, 4, 6):
        want = open(D + f"bank{b}.bin", "rb").read(); good = zx.peek_bank(b, 0, len(want)) == want; ok &= good; print("bank", b, "ok" if good else "WRONG")
    want = open(D + "bank7.bin", "rb").read(); good = zx.peek_bank(7, 0x1B00, len(want)) == want; ok &= good; print("bank 7", "ok" if good else "WRONG")
finally: zx.close()
print("PASS" if ok else "FAIL"); sys.exit(not ok)
