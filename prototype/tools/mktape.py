#!/usr/bin/env python3
"""mktape.py NAME [OUT.tap]: a tape for the 128K from build/NAME/engine.sna and the loading screen."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
QUICK = [] if "--best" in sys.argv else ["-q"]; sys.argv = [a for a in sys.argv if a != "--best"]            # the optimal packing takes minutes
name = sys.argv[1]; D = f"build/{name}/"; out = sys.argv[2] if len(sys.argv) > 2 else D + "seidr.tap"
sna = open(D + "engine.sna", "rb").read(); start = int.from_bytes(sna[49179:49181], "little"); page = lambda i: sna[27 + i * 16384:27 + (i + 1) * 16384]
bank = {5: page(0), 2: page(1), sna[49181] & 7: page(2)}
rest = sna[49183:]
for i, b in enumerate(b for b in range(8) if b not in bank.copy()): bank[b] = rest[i * 16384:(i + 1) * 16384]
def pack(data, n):
    open(D + n, "wb").write(data); subprocess.run(["zx0", "-f", *QUICK, D + n, D + n + ".zx0"], check=True, stdout=subprocess.DEVNULL); return open(D + n + ".zx0", "rb").read()
def trim(d): return d.rstrip(b"\0") or b"\0"
order = (0, 1, 3, 4, 6, 7)
with ThreadPoolExecutor(4) as pool:
    jobs = [pool.submit(pack, trim(bank[b]) if b != 7 else trim(bank[5][:6912] + bank[7][6912:]), f"tape{b}") for b in order]; last = pool.submit(pack, bank[5][0x1B00:] + bank[2][:0x3D00], "tapemain")
packed = [(b, j.result()) for b, j in zip(order, jobs)]; main = last.result()
for b, d in packed: assert len(d) < 0x3E00, (b, len(d))
at = 0xBE80 - len(main)          # ends past its own output
open(D + "tape.inc", "w").write(f"L_MAIN equ {len(main)}\nMAIN_AT equ {at}\nSTART equ {start}\n MACRO BLOCKS\n" + "".join(f" db {b}\n dw {len(d)}\n" for b, d in packed) + " ENDM\n")
subprocess.run(["sjasmplus", "--nologo", "--msg=war", "-I" + D, f'-DBINFILE="{D}loader.bin"', "src/loader.asm"], check=True); loader = open(D + "loader.bin", "rb").read()
subprocess.run([sys.executable, "tools/loading.py", D + "loading.scr"], check=True)
def block(flag, d):
    b = bytes([flag]) + d; x = 0
    for v in b: x ^= v
    return (len(b) + 1).to_bytes(2, "little") + b + bytes([x])
word = lambda v: v.to_bytes(2, "little")
head = lambda kind, n, size, a, b: block(0, bytes([kind]) + n.ljust(10).encode() + word(size) + word(a) + word(b))
val = lambda n: b'\xB0"' + str(n).encode() + b'"'
line = b"\xE7" + val(0) + b":\xDA" + val(0) + b":\xD9" + val(0) + b":\xFD" + val(32767) + b':\xEF""\xAA:\xF4' + val(23739) + b"," + val(111) + b':\xEF""\xAF:\xF9\xC0' + val(0xBE80) + b"\r"
prog = (10).to_bytes(2, "big") + word(len(line)) + line
tap = head(0, "SEIDR", len(prog), 10, len(prog)) + block(255, prog) + head(3, "roots", 6912, 16384, 32768) + block(255, open(D + "loading.scr", "rb").read()) + head(3, "loader", len(loader), 0xBE80, 32768) + block(255, loader)
for _, d in packed: tap += block(255, d)
tap += block(255, main); open(out, "wb").write(tap)
pulses = len(tap) * 8 * 2 * 1282 / 3.5e6; print(out, len(tap), "bytes, about", round((pulses + 11 * 4) / 60, 1), "minutes of tape")
