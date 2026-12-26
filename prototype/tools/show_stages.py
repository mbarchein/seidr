"""show_stages.py OUT.ppm: the eight maps side by side, top 64 rows and bottom 64 rows."""
import sys
import stages as S
C = [(0, 0, 0), (40, 40, 255), (255, 40, 40), (255, 40, 255), (40, 220, 40), (40, 220, 220), (240, 240, 40), (255, 255, 255)]
W, H = 8 * 264, 2048; out = [bytearray(b"\x30" * W * 3) for _ in range(H)]
for k in range(8):
    m, g = S.level(k); pic = [p for p, _, _ in S.STAGES[k][2]] + [e[1] for e in S.EXTRA]; col = [c for _, c, _ in S.STAGES[k][2]] + [e[2] for e in S.EXTRA]
    for y in range(H):
        for x in range(256): t = m[y // 16 * 16 + x // 16]; o = (k * 264 + x) * 3; out[y][o:o + 3] = bytes(C[col[t]] if pic[t][y % 16][x % 16] else (0, 0, 0))
open(sys.argv[1], "wb").write(b"P6 %d %d 255\n" % (W, H) + b"".join(out))
