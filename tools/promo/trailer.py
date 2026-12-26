#!/usr/bin/env python3
"""The trailer of the game, made of its own screens, letters and music. No libraries.
trailer.py apng CLIPS OUT.png          the short one, silent, an animated PNG
trailer.py video CLIPS                 the long one: frames of 384 x 216 (gbrp, 50 a second) to the standard output
trailer.py audio OUT.wav               its sound: the noise of the tape and the songs, cut at their bars
trailer.py still CLIPS OUT.png T...    the long one at the ticks T, one under another
CLIPS: what record.py leaves, NAME.pk with (tick, screen) for each picture of the game. A tick is a fiftieth of a second."""
import math, os, pickle, random, struct, sys, wave, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, "prototype/tools"))
import art
W, H, X0, Y0 = 384, 216, 64, 12
PAL = [(0, 0, 0), (0, 0, 205), (205, 0, 0), (205, 0, 205), (0, 205, 0), (0, 205, 205), (205, 205, 0), (205, 205, 205), (0, 0, 0), (0, 0, 255), (255, 0, 0), (255, 0, 255), (0, 255, 0), (0, 255, 255), (255, 255, 0), (255, 255, 255), (62, 0, 0), (110, 0, 0)]
RED, MAG, GRE, CYA, YEL, WHI, EMBER, BLOOD = 10, 11, 12, 13, 14, 15, 16, 17
DARK = bytes([0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 3, 4, 5, 6, 7, 0, 16]) + bytes(238)          # one step towards black
NEG = bytes([0] + [WHI if i else 0 for i in range(1, 18)]) + bytes(238)                       # all that is lit, white
FONT = dict(art.FONT); FONT.update({"'": [2, 2, 0, 0, 0], ",": [0, 0, 0, 2, 4], "!": [2, 2, 2, 0, 2], '"': [5, 5, 0, 0, 0]})
STAGES = ["THE DUNGEONS", "THE BURNING VILLAGE", "THE COVEN WOODS", "THE STAVE CHURCH", "THE FROZEN FJORD", "THE SIEGE CAMP", "THE SANCTUARY", "THE CITADEL"]
POWERS = [("fire", "RING OF FIRE", RED), ("frost", "FROST", CYA), ("poison", "POISON CLOUD", YEL), ("dragon", "THE DRAGON", RED), ("double", "THE TWIN", MAG), ("death", "SUDDEN DEATH", WHI)]
BOSSES = [("GARMR", WHI), ("STARKADR", RED), ("JULEBUKK", RED), ("GULLVEIG", YEL), ("JORMUNGANDR", GRE), ("VOLUNDR", YEL), ("BALDR", YEL), ("THE EMPEROR", MAG)]
# runes: strokes on a grid of 4 x 6
RUNES = [[(1, 0, 1, 6), (1, 2, 3, 0), (1, 4, 3, 2)], [(0, 6, 0, 0), (0, 0, 3, 2), (3, 2, 3, 6)], [(1, 0, 1, 6), (1, 1, 3, 3), (3, 3, 1, 5)], [(1, 0, 1, 6), (1, 0, 3, 2), (1, 2, 3, 4)],
         [(1, 6, 1, 0), (1, 0, 3, 1), (3, 1, 1, 3), (1, 3, 3, 6)], [(3, 0, 1, 3), (1, 3, 3, 6)], [(0, 0, 4, 6), (4, 0, 0, 6)], [(2, 0, 2, 6), (0, 2, 2, 0), (2, 0, 4, 2)]]

# --- pictures
_t = {}
def pixels(scr):
    """A Spectrum screen, a colour a byte."""
    out = []
    for y in range(192):
        b = (y & 0xC0) << 5 | (y & 7) << 8 | (y & 0x38) << 2; a = 6144 + (y >> 3) * 32
        for x in range(32):
            k = (scr[b + x], scr[a + x]); r = _t.get(k)
            if r is None:
                br = 8 if k[1] & 64 else 0; i, p = (k[1] & 7) + br, (k[1] >> 3 & 7) + br; r = _t[k] = bytes(i if k[0] >> (7 - n) & 1 else p for n in range(8))
            out.append(r)
    return b"".join(out)
class Clip:
    def __init__(s, path): s.f = pickle.load(open(path, "rb")); s.c = {}
    def at(s, t):
        i = 0
        while i + 1 < len(s.f) and s.f[i + 1][0] <= t: i += 1
        if i not in s.c: s.c[i] = pixels(s.f[i][1])
        return s.c[i]
clips = {}
def clip(n):
    if n not in clips: clips[n] = Clip(f"{CLIPS}/{n}.pk")
    return clips[n]
def rect(c, x, y, w, h, v):
    x1, y1 = min(W, x + w), min(H, y + h); x, y = max(0, x), max(0, y)
    if x1 > x:
        for r in range(y, y1): c[r * W + x:r * W + x1] = bytes([v]) * (x1 - x)
def text(c, s, y, k, v, shade=None, x=None, n=None):
    """S in the letters of the game, K times as large, centred; only its first N letters."""
    x = (W - (len(s) * 4 - 1) * k) // 2 if x is None else x
    for i, ch in enumerate(s if n is None else s[:n]):
        for r, bits in enumerate(FONT[ch]):
            for b in range(3):
                if bits >> (2 - b) & 1: rect(c, x + (i * 4 + b) * k, y + r * k, k, k, v if shade is None or r < 3 else shade)
def rune(c, i, x, y, k, w, v):
    for a, b, d, e in RUNES[i]:
        n = max(abs(d - a), abs(e - b)) * k
        for q in range(n + 1): rect(c, x + (a * k * (n - q) + d * k * q) // n - w // 2, y + (b * k * (n - q) + e * k * q) // n - w // 2, w, w, v)
def put(c, p):
    for y in range(192): c[(y + Y0) * W + X0:(y + Y0) * W + X0 + 256] = p[y * 256:y * 256 + 256]
def sides(c, lit, hot=-1):
    """Eight runes, four at each side: one more lit for each stage and boss."""
    for i in range(8): rune(c, i, (20 if i < 4 else W - 44), 18 + i % 4 * 48, 6, 3, WHI if i == hot else RED if i < lit else EMBER)
def close(p, x, y):
    """128 x 72 of a screen, three times as large: the whole frame."""
    x, y = max(0, min(128, x)), max(0, min(104, y)); o = []
    for r in range(y, y + 72): l = p[r * 256 + x:r * 256 + x + 128]; o.append(bytes(v for v in l for _ in range(3)) * 3)
    return bytearray(b"".join(o))
def third(c, s, v, t, y=Y0 + 172):
    """The name of what is seen, over the panel of the game."""
    rect(c, X0, y, 256, 32, 0); text(c, s, y + 4, 3, v, max(v - 8, 0) if v < 16 else None, n=t // 2 + 1)
    w = min(256, t * 16); rect(c, X0 + 128 - w // 2, y, w, 1, v)
def flash(c, t):
    return c.translate(NEG) if t < 2 else c

# --- shots: f(t, d) gives the frame T of D
def prompt(t, d):
    c = bytearray([7]) * (W * H); s = 'LOAD ""'; n = min(len(s), max(0, (t - d // 5) * 10 // (d * 5 // 10 or 1)))
    if t > d * 9 // 10: return bytearray([7]) * (W * H)
    text(c, s, Y0 + 178, 2, 0, x=X0 + 4, n=n); rect(c, X0 + 4 + n * 8, Y0 + 178, 6, 10, 9 if t // 8 & 1 else 7); return c
SCR = open(os.path.join(ROOT, "prototype/build/game/loading.scr"), "rb").read()
def tape(t, d):
    """As a tape loads: the tone, then line by line in the order of the memory, and the colours at the end."""
    pilot = d * 3 // 10; R = random.Random(t); c = bytearray(); a, b = (2, 5) if t < pilot else (6, 1); y = 0; on = R.random() < .5
    while y < H: n = 9 if t < pilot else R.choice((1, 2, 2, 3, 4)); n = n if y else R.randrange(1, n + 1); c += bytes([a if on else b]) * (W * n); y += n; on = not on
    c = c[:W * H]; n = 0 if t < pilot else 6912 * (t - pilot) // (d - pilot - 1); s = SCR[:n] + (bytes(6144 - n) if n < 6144 else b"") + b"\x07" * (6912 - max(6144, n)); put(c, pixels(s[:6912])); return c
def loading(t, d):
    c = bytearray(W * H); put(c, pixels(SCR)); c = flash(c, t); return c.translate(DARK) if t > d - 5 else c
def card(lines, r):
    def f(t, d):
        c = bytearray(W * H); rune(c, r, W // 2 - 68, 6, 34, 16, EMBER if t % 12 < 9 else BLOOD); R = random.Random(r)
        for _ in range(26): x, y, v = R.randrange(W), R.randrange(H), R.randrange(1, 4); rect(c, (x + int(6 * math.sin((t + y) / 14))) % W, (y - t * v) % H, 1 + v // 2, 1 + v // 2, BLOOD if v < 3 else RED)
        n = 0; y = (H - sum(5 * k + 12 for _, k, _ in lines) + 12) // 2
        for s, k, v in lines: text(c, s, y, k, v, v - 8, n=max(0, t * 3 // 2 - n)); y += 5 * k + 12; n += len(s) // 2
        return c.translate(DARK) if t > d - 4 else c
    return f
def march(i, start):
    def f(t, d): c = bytearray(W * H); put(c, clip(f"stage{i + 1}").at(start + t)); sides(c, i + 1, i if t < 8 else -1); return flash(c, t)
    return f
def power(i, start):
    n, s, v = POWERS[i]
    def f(t, d): c = bytearray(W * H); put(c, clip(n).at(start + t)); sides(c, 8); third(c, s, v, t); return flash(c, t)
    return f
def boss(i, start):
    def f(t, d):
        s, v = BOSSES[i]; z = d * 2 // 5
        if t < z: x, y, s0 = frame_boss(i, 0, 200); c = close(clip(f"boss{i + 1}").at(s0 + t), x, y - 2 + t * 4 // z); rect(c, 0, 172, W, 44, 0); rect(c, 0, 172, W, 2, v); text(c, s, 182, 5, v, v - 8, n=t + 1)
        else: c = bytearray(W * H); put(c, clip(f"boss{i + 1}").at(start + t)); sides(c, i + 1, i); third(c, s, v, 99)
        return flash(c, t)
    return f
def frame_boss(i, a, b, seen={}):
    """Where the camera goes for the boss I between the ticks A and B, and the tick when it is whole there and least of others over it."""
    if i not in seen:
        v = BOSSES[i][1]; best = None
        for s in range(a, b, 12):
            ps = [clip(f"boss{i + 1}").at(s + q) for q in (4, 18, 32)]; p = ps[1]
            cols = [[[q[y * 256 + x * 8:y * 256 + x * 8 + 8].count(v) for x in range(32)] for y in range(168)] for q in ps]
            n, x, y = max((min(sum(sum(c[r][x:x + 6]) for r in range(y * 8, y * 8 + 48)) for c in cols), x, y) for y in range(0, 14) for x in range(4, 22))
            o = sum(1 for r in range(y * 8, y * 8 + 48) for q in p[r * 256 + x * 8:r * 256 + x * 8 + 48] if q not in (0, v)); n -= o * 2
            if best is None or n > best[0]: best = (n, x * 8 + 24 - 64, y * 8 - 6, s)
        seen[i] = best[1:]
    return seen[i]
FALLEN = open(os.path.join(ROOT, "prototype/tools/fallen.bin"), "rb").read()
def fallen(t, d):
    s = bytearray(6912)
    for y in range(80): q = y + 24; o = (q & 0xC0) << 5 | (q & 7) << 8 | (q & 0x38) << 2; s[o:o + 32] = FALLEN[y * 32:y * 32 + 32]
    s[6144 + 96:6144 + 96 + 320] = FALLEN[2560:2880]; c = bytearray(W * H); put(c, pixels(bytes(s))); text(c, "THE LIGHT IS GONE", Y0 + 122, 3, RED, 2, n=t // 3)
    if t > d * 6 // 10: text(c, "NOT YET.", Y0 + 152, 3, CYA, 5, n=(t - d * 6 // 10) // 2)
    if t > d - 3: return bytearray([WHI]) * (W * H)
    return c
ORDER = [("stage2", 60), ("fire", 30), ("boss5", 150), ("stage8", 90), ("boss1", 200), ("dragon", 34), ("stage6", 100), ("boss8", 180), ("stage5", 60), ("boss4", 220), ("death", 26), ("stage3", 120), ("boss7", 210), ("dragon", 60), ("boss2", 160), ("stage7", 60),
         ("boss3", 120), ("poison", 60), ("boss6", 200), ("stage4", 120), ("double", 90), ("boss5", 250), ("fire", 36), ("boss8", 280), ("stage2", 160), ("boss1", 90), ("stage8", 170), ("frost", 40), ("boss4", 90), ("dragon", 50), ("boss7", 90), ("stage6", 180)]
def montage(cut, words):
    def f(t, d):
        i = t // cut; u = t % cut; n = d // cut; per = n // len(words); w = i // per if i % per == per - 1 and i // per < len(words) else -1
        if w >= 0: c = bytearray([(RED, YEL, CYA, WHI)[w % 4]]) * (W * H); text(c, words[w], 68, 16, 0); return c
        name, s = ORDER[i % len(ORDER)]; p = clip(name).at(s + u)
        if i % 3 == 1: return close(p, 64, 84 if name[0] != "b" else 20)
        c = bytearray(W * H); put(c, p); sides(c, 8, i % 8); return c
    return f
def title(t, d):
    c = bytearray(W * H); put(c, TITLE); sides(c, 8, t // 6 if t < 48 else -1); rect(c, X0, Y0 + 176, 256, 16, 0)
    if t < 2: return bytearray([WHI]) * (W * H)
    if t > 30: text(c, "ZX SPECTRUM 128K", Y0 + 182, 2, YEL, 6, n=(t - 30) // 2)
    k = 0 if d < 200 else max(0, t - (d - 24)) // 8
    for _ in range(k): c = c.translate(DARK)
    return c
def png_pixels(path):
    """A picture of the emulator, 256 x 192 with its own palette, in the colours of here."""
    d = open(path, "rb").read(); i = 8; z = b""; pal = None
    while i < len(d):
        n = struct.unpack(">I", d[i:i + 4])[0]; k = d[i + 4:i + 8]; b = d[i + 8:i + 8 + n]; i += 12 + n
        if k == b"PLTE": pal = [tuple(b[j:j + 3]) for j in range(0, n, 3)]
        if k == b"IDAT": z += b
    r = zlib.decompress(z); m = bytes(PAL.index(p) for p in pal).ljust(256, b"\0"); return b"".join(r[y * 257 + 1:y * 257 + 257] for y in range(192)).translate(m)

# --- the two cuts: (ticks, shot, song, first tick of it); the long one goes by the bars of the songs
C1 = [("ONE", 6, WHI), ("RENEGADE WIZARD", 6, YEL)]; C2 = [("AN EMPIRE", 9, WHI), ("BEHIND HIM", 9, RED)]; C3 = [("SIX", 14, CYA), ("FORBIDDEN POWERS", 5, WHI)]; C4 = [("EIGHT", 12, RED), ("LORDS OF THE NORTH", 5, WHI)]
WORDS = ["RUN", "CAST", "BURN", "RISE"]
def long_cut():
    L = [(75, prompt, None, 0), (275, tape, "tape", 0), (288, loading, "title", 0), (144, card(C1, 0), "title", 288), (144, card(C2, 5), "title", 432)]
    L += [(96, march(i, 40), "stage1", 96 * i) for i in range(8)] + [(128, card(C3, 6), "stage7", 128)] + [(128, power(i, 8), "stage7", 256 + 128 * i) for i in range(6)]
    L += [(80, card(C4, 7), "boss1", 0)] + [(80 if i < 7 else 160, boss(i, 60), "boss1", 80 + 80 * i) for i in range(8)]
    return L + [(216, fallen, "over", 0), (384, montage(12, WORDS), "boss7", 0), (448, title, "win7", 0)]
def short_cut():
    L = [(45, prompt), (105, tape), (75, loading), (66, card(C1, 0))] + [(36, march(i, 60)) for i in range(8)] + [(54, card(C3, 6))] + [(66, power(i, 20)) for i in range(6)] + [(54, card(C4, 7))]
    return [(d, f, None, 0) for d, f in L + [(60, boss(i, 60)) for i in range(8)] + [(144, montage(9, WORDS)), (171, title)]]
def frames(cut, step):
    t0 = 0; T = 0; total = sum(x[0] for x in cut)
    for d, f, *_ in cut:
        while T < t0 + d: yield T, bytes(f(T - t0, d)); T += step
        t0 += d

# --- outputs
chunk = lambda k, b: struct.pack(">I", len(b)) + k + b + struct.pack(">I", zlib.crc32(k + b))
def big(p, w, k):
    return [b"".join(bytes([v]) * k for v in p[i:i + w]) for i in range(0, len(p), w)]
def apng(path, k=2, step=3):
    seq = 0; out = []; prev = None
    head = lambda w, h: chunk(b"IHDR", struct.pack(">IIBBBBB", w * k, h * k, 8, 3, 0, 0, 0))
    def pack(rows): return zlib.compress(b"".join((b"\0" + r + (b"\2" + bytes(len(r))) * (k - 1)) for r in rows), 9)
    shots = []
    for t, p in frames(short_cut(), step):
        if shots and shots[-1][0] == p: shots[-1][1] += step
        else: shots.append([p, step])
    for p, ticks in shots:                                                          # what shows it still has the loading screen: IDAT, out of the animation
        if prev is None: x0, y0, w, h, q = 0, 0, W, H, p
        else:
            ys = [y for y in range(H) if p[y * W:y * W + W] != prev[y * W:y * W + W]]; y0, h = ys[0], ys[-1] - ys[0] + 1
            q = bytes(a if a != b else 255 for a, b in zip(p[y0 * W:(y0 + h) * W], prev[y0 * W:(y0 + h) * W])); x0 = min(len(q[r * W:r * W + W]) - len(q[r * W:r * W + W].lstrip(b"\xff")) for r in range(h)); x1 = max(len(q[r * W:r * W + W].rstrip(b"\xff")) for r in range(h)); w = x1 - x0
            q = b"".join(q[r * W + x0:r * W + x1] for r in range(h)).replace(b"\xff", bytes([len(PAL)])); raw = b"".join(p[(y0 + r) * W + x0:(y0 + r) * W + x1] for r in range(h))
        data = pack(big(q, w, k)); blend = 1
        if prev is not None: alt = pack(big(raw, w, k)); data, blend = (alt, 0) if len(alt) < len(data) else (data, 1)
        out.append(chunk(b"fcTL", struct.pack(">IIIIIHHBB", seq, w * k, h * k, x0 * k, y0 * k, ticks * 2, 100, 0, blend if prev is not None else 0))); seq += 1
        out.append(chunk(b"fdAT", struct.pack(">I", seq) + data)); seq += 1
        prev = p
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + head(W, H) + chunk(b"acTL", struct.pack(">II", len(shots), 0)) + chunk(b"PLTE", b"".join(map(bytes, PAL)) + b"\0\0\0") + chunk(b"tRNS", b"\xff" * len(PAL) + b"\0") + chunk(b"IDAT", pack(big(bytes(loading(9, 99)), W, k))) + b"".join(out) + chunk(b"IEND", b""))
    print(len(shots), "pictures,", sum(s[1] for s in shots) / 50, "s,", os.path.getsize(path), "bytes")
def video():
    G, B, R = (bytes(c[i] for c in PAL).ljust(256, b"\0") for i in (1, 2, 0)); o = sys.stdout.buffer
    for _, p in frames(long_cut(), 1): o.write(p.translate(G) + p.translate(B) + p.translate(R))
def audio(path, rate=22050):
    n = rate // 50; out = []; song = {}; L = long_cut()
    for i, (d, _, s, t) in enumerate(L):
        if s is None: x = [0] * (d * n)
        elif s == "tape":                                                           # the tone at 807 Hz, then bits of 2 and 1 kHz, not loud
            x = []; R = random.Random(1); pilot = d * n * 3 // 10; v = 1400
            while len(x) < d * n: h = rate / 1614 if len(x) < pilot else rate / (4094 if R.random() < .55 else 2047); x += [v] * round(h) + [-v] * round(h)
            x = x[:d * n]
        else:
            if s not in song:
                with wave.open(os.path.join(ROOT, f"gallery/files/{s}.wav")) as w: b = w.readframes(w.getnframes()); song[s] = struct.unpack(f"<{len(b) // 2}h", b)
            x = list(song[s][t * n:(t + d) * n]); x += [0] * (d * n - len(x))
            if i + 1 == len(L) or L[i + 1][2] != s or L[i + 1][3] != t + d:         # the end of a song: out without a click
                m = min(len(x), rate // 25 if i + 1 < len(L) else rate * 3 // 2)
                for j in range(m): x[-1 - j] = x[-1 - j] * j // m
        out += x
    with wave.open(path, "wb") as w: w.setparams((1, 2, rate, 0, "NONE", "")); w.writeframes(struct.pack(f"<{len(out)}h", *out))
    print(len(out) / rate, "s")
def still(path, ts, cut=None):
    want = set(ts); got = {t: p for t, p in frames(cut or long_cut(), 1) if t in want}; n = 3; rows = []
    for i in range(0, len(ts), n): rows += [b"\0" + b"".join((got[t] if t in got else bytes(W * H))[y * W:y * W + W] for t in (ts[i:i + n] + [-1] * n)[:n]) for y in range(H)]
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W * n, len(rows), 8, 3, 0, 0, 0)) + chunk(b"PLTE", b"".join(map(bytes, PAL))) + chunk(b"IDAT", zlib.compress(b"".join(rows))) + chunk(b"IEND", b""))
if __name__ == "__main__":
    what = sys.argv[1]
    if what != "audio": CLIPS = sys.argv[2]; TITLE = png_pixels(os.path.join(ROOT, "prototype/build/game/title.png"))
    if what == "apng": apng(sys.argv[3])
    elif what == "video": video()
    elif what == "audio": audio(sys.argv[2])
    elif what == "still": still(sys.argv[3], [int(x) for x in sys.argv[4:]])
