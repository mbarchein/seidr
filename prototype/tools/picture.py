#!/usr/bin/env python3
"""The pictures of the ends, from NAME.svg to NAME.bin: rows of 32 bytes and then the colours, one ink a cell.
Run it by hand after a change of the drawing: it needs google-chrome and ImageMagick, which the build does not have.
picture.py fallen | horizon [PREVIEW.png]"""
import os, re, subprocess, sys, tempfile
D = os.path.dirname(os.path.abspath(__file__)); INK = {(1, 1, 1): 71, (1, 0, 0): 66, (0, 1, 1): 69, (1, 1, 0): 70, (1, 0, 1): 67}
N = sys.argv[1]; H = int(re.search(r'viewBox="0 0 256 (\d+)"', open(f"{D}/{N}.svg").read())[1]); R = H // 8
with tempfile.TemporaryDirectory() as t:
    subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", f"--user-data-dir={t}/c", f"--window-size=2048,{H * 8}", "--hide-scrollbars", f"--screenshot={t}/a.png", f"file://{D}/{N}.svg"], check=True, stderr=subprocess.DEVNULL)
    d = subprocess.run(["convert", f"{t}/a.png", "-filter", "box", "-resize", f"256x{H}!", "-depth", "8", "rgb:-"], check=True, stdout=subprocess.PIPE).stdout
px = [[tuple(int(v > 127) for v in d[(y * 256 + x) * 3:][:3]) for x in range(256)] for y in range(H)]; bits = bytearray(H * 32); cols = bytearray(R * 32)
for r in range(R):
    for c in range(32):
        cell = [px[r * 8 + y][c * 8 + x] for y in range(8) for x in range(8)]; n = {k: cell.count(k) for k in INK}; best = max(n, key=n.get); cols[r * 32 + c] = INK[best] if n[best] else 0
        for y in range(8): bits[(r * 8 + y) * 32 + c] = sum((cell[y * 8 + x] == best) << (7 - x) for x in range(8))
for i in range(1, R * 32): cols[i] = cols[i] or cols[i - 1]                    # an empty cell shows no colour: as the one before it packs better
cols[0] = cols[0] or 71; open(os.path.join(D, N + ".bin"), "wb").write(bits + cols)
if len(sys.argv) > 2:
    P = {71: (255, 255, 255), 66: (255, 0, 0), 69: (0, 255, 255), 70: (255, 255, 0), 67: (255, 0, 255)}; raw = b"".join(bytes(P[cols[y // 8 * 32 + x // 8]] if bits[y * 32 + x // 8] >> (7 - x % 8) & 1 else (0, 0, 0)) for y in range(H) for x in range(256))
    subprocess.run(["convert", "-size", f"256x{H}", "-depth", "8", "rgb:-", "-filter", "point", "-resize", "700%", sys.argv[2]], input=raw, check=True)
