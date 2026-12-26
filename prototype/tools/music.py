#!/usr/bin/env python3
"""Soundtrack: ritual drums, throat singing and chant that break into black metal.
music.py asm OUT SONG...    data for src/music.asm
music.py wav OUT SONG       what the player outputs, through a model of the AY
Notes: "D4:8" (rows), "-:4" rest, "!voice" instrument, "@4" frames a row.
"""
import math, struct, sys, wave
CLOCK = 1773400
NAMES = dict(zip("C C# D Eb E F F# G G# A Bb B".split(), range(12)))
freq = lambda n: 440 * 2 ** ((n - 45) / 12)                      # note 0 is C1
PER = [min(4095, round(CLOCK / 16 / freq(n))) for n in range(92)]
ENV = [max(1, round(CLOCK / 256 / freq(n))) for n in range(92)]
H = 128
# volumes (16: the envelope drives it; +128 held), arpeggio, slide, mixer (1 no tone, 8 no noise), noise, envelope, vibrato
INS = dict(
    drum=([15, 15, 14, 13, 12, 11, 9, 8, 6, 5, 3, 2, 1, H], [0], 34, 8, 0, 0, 0),            # great frame drum
    skin=([14, 13, 11, 9, 7, 5, 3, 1, H], [0], 22, 8, 0, 0, 0),                              # hand drum
    stomp=([15, 14, 12, 10, 8, 6, 4, 2, 1, H], [0], 60, 0, 28, 0, 0),                        # drum and feet
    bones=([11, 7, 4, 2, H], [0], 0, 1, 3, 0, 0), rattle=([5, 7, 9, 6, 3, 1, H], [0], 0, 1, 1, 0, 0),
    voice=([7, 10, 12, 13, 13, 12, 12, 11, 11, 10 + H], [0], 0, 8, 0, 0, 1),
    choir=([8, 11, 12, 12, 11, 11, 10 + H], [0, 0, -5, -5], 0, 8, 0, 0, 1),                  # two men, a fourth apart
    lur=([4, 6, 8, 10, 11, 12, 13, 13, 12 + H], [0, 0, 7, 7], 0, 8, 0, 0, 1),                # bronze horns
    throat=([16 + H], [0], 0, 9, 0, 8, 0), growl=([16 + H], [12], 0, 8, 0, 10, 0),
    kick=([15, 13, 10, 6, 2, H], [0], 90, 8, 0, 0, 0), snare=([14, 12, 9, 6, 3, H], [0], 40, 0, 12, 0, 0),
    crash=([15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1, H], [0], 0, 1, 6, 0, 0),
    trem=([14, 13, 12, 11 + H], [0, 3, 7], 0, 8, 0, 0, 0), lead=([14, 12, 11, 10 + H], [0, 0, 12, 0], 0, 8, 0, 0, 0),
    saw=([16 + H], [0], 0, 8, 0, 8, 0))
def bar(s): return s
# --- patterns -----------------------------------------------------------------------
def hits(s, **k):
    """One letter a row: a drum line."""
    M = dict(D="!drum G1", d="!skin D3", S="!stomp C2", b="!bones C4", r="!rattle C4", K="!kick C2", N="!snare G3", X="!crash C4"); o = []
    for ch in s.replace(" ", ""): o.append("-:1" if ch == "." else f"{M[ch]}:1")
    return " ".join(o)
def trem(ins, *notes): return f"!{ins} " + " ".join(" ".join([n + ":1"] * k) for n, k in notes)
R1, R2 = hits("D..d..D. D.d.r.b."), hits("D..d..D. D.ddS.Sd"); R3, R4 = hits("S.bdr.Sb S.dbS.rd"), hits("S.bdr.Sb SdSdSSSS")
BL, BF = hits("KNKNKNKN KNKNKNKN"), hits("KNKNKNKN NNKNNNNN"); BX = hits("X.KNKNKN KNKNKNKN"); DM = hits("KKKKNKKK KKKKNKKK"); HT = hits("X...K.K. N...K.KK")
P = dict(
    hush="-:16", d1="@8 " + R1, d2=R2, d3=R3, d4=R4, bx="@4 " + BX, bl=BL, bf=BF, dm="@5 " + DM, ht=HT,
    drone="!throat D2:6 D2:2 D2:4 D2:2 Eb2:2", drone2="!throat D2:3 D2:3 D2:2 F2:3 Eb2:3 D2:2", drone3="!growl D2:4 D2:4 C2:4 D2:2 Eb2:2",
    ch1="!voice -:4 D3:6 F3:2 E3:2 D3:2", ch2="!voice C3:4 D3:8 -:4", ch3="!voice -:4 A3:4 G3:2 F3:2 G3:2 E3:2", ch4="!voice F3:3 Eb3:1 D3:8 -:4",
    co1="!choir A3:6 A3:2 Bb3:4 A3:4", co2="!choir G3:4 F3:4 G3:2 Eb3:2 D3:4", co3="!choir D4:6 C4:2 Bb3:4 A3:4", co4="!choir G3:4 Bb3:4 A3:8",
    lu1="!lur D3:12 Eb3:4", lu2="!lur F3:8 Eb3:4 D3:4",
    t1=trem("trem", ("D4", 16)), t2=trem("trem", ("Bb3", 16)), t3=trem("trem", ("G3", 8), ("F#3", 8)), t4=trem("trem", ("C#4", 8), ("A3", 8)),
    l1=trem("lead", ("A4", 6), ("Bb4", 2), ("A4", 4), ("F4", 4)), l2=trem("lead", ("G4", 4), ("F4", 4), ("E4", 4), ("C#4", 4)), l3=trem("lead", ("D5", 6), ("Eb5", 2), ("D5", 4), ("Bb4", 4)), l4=trem("lead", ("A4", 4), ("G#4", 4), ("A4", 2), ("C5", 2), ("C#5", 4)),
    g1=trem("saw", ("D2", 16)), g2=trem("saw", ("Bb1", 16)), g3=trem("saw", ("G1", 8), ("F#1", 8)), g4=trem("saw", ("C#2", 8), ("A1", 8)),
    h1="!saw D2:4 D2:2 Eb2:2 D2:4 C2:2 C#2:2", h2="!saw Bb1:4 Bb1:4 A1:4 C#2:4")
SONGS = dict(
    # the march through the woods: a rite that ends in a storm
    stage=(8, ["d1 d1 d1 d2 d1 d2 d1 d2 d3 d4 d3 d4", "bx bl bl bf bx bl bl bf bx bl bl bf", "dm dm dm dm d1 d2"],
           ["hush hush ch1 ch2 ch3 ch4 ch1 ch2 co1 co2 co3 co4", "t1 t2 t3 t4 t1 t2 t3 t4 l1 l2 l3 l4", "co1 co2 co3 co4 lu1 lu2"],
           ["drone drone drone drone2 drone drone2 drone drone2 drone3 drone2 drone3 drone2", "g1 g2 g3 g4 g1 g2 g3 g4 g1 g2 g3 g4", "h1 h2 h1 h2 drone drone2"]),
    # a boss: black metal from the first bar, the choir over the slow part
    boss=(4, ["bx bl bl bf bx bl bl bf", "ht ht ht ht dm dm dm dm bx bl bx bf"], ["l1 l2 l3 l4 t1 t2 t3 t4", "co1 co2 co3 co4 co1 co2 co3 co4 l3 l4 l3 l2"],
          ["g1 g3 g2 g4 g1 g2 g3 g4", "h1 h2 h1 h2 h1 h2 h1 h2 g1 g4 g2 g4"]),
    # the title: the rite alone
    title=(9, ["hush hush d1 d1 d2 d1 d2 d1 d2 d1 d2 d1"], ["lu1 lu2 ch1 ch2 ch3 ch4 lu1 lu2 co1 co2 co3 co4"], ["drone drone drone drone2 drone3 drone2 drone drone2 drone3 drone2 drone3 drone2"]))
def note(s):
    n = s[:-1]; return NAMES[n] + 12 * (int(s[-1]) - 1)
def encode(text):
    out, ln, names = [], None, list(INS)
    for w in text.split():
        if w[0] == "!": out.append(0x60 + names.index(w[1:]))
        elif w[0] == "@": out += [0x5E, int(w[1:])]
        else:
            n, k = w.split(":"); k = int(k)
            if k != ln: out.append(0x7F + k); ln = k
            out.append(0x5F if n == "-" else note(n))
    r = []; last = None                                          # the same instrument again needs no byte
    i = 0
    while i < len(out):
        b = out[i]
        if b == 0x5E: r += out[i:i + 2]; i += 2; continue
        if 0x60 <= b < 0x80:
            if b == last: i += 1; continue
            last = b
        r.append(b); i += 1
    return r + [0xFF]
def rows(text): return sum(int(w.split(":")[1]) for w in text.split() if ":" in w)
for k, v in P.items(): assert rows(v) == 16, (k, rows(v))
for k, (_, *ch) in SONGS.items(): assert len({sum(len(x.split()) for x in c) for c in ch}) == 1, k
def asm(path, songs):
    L = []; db = lambda n, v: L.append(f"{n}: db " + ",".join(str(x & 255) for x in v)); used = []
    for s in songs:
        sp, *ch = SONGS[s]; L.append(f"song_{s}: db {sp}\n dw " + ",".join(f"o_{s}{i}" for i in range(3)))
        for i, c in enumerate(ch):
            names = " ".join(c).split(); used += names; L.append(f"o_{s}{i}: dw " + ",".join("p_" + n for n in names) + f",0,o_{s}{i}")
    for n in dict.fromkeys(used): db("p_" + n, encode(P[n]))
    L.append("m_ins:"); tab = {}
    for k, (vol, arp, *rest) in INS.items():
        a, b = tab.setdefault(tuple(vol), f"mt{len(tab)}"), tab.setdefault((*arp, 128), f"mt{len(tab)}"); L.append(f" dw {a},{b}\n db " + ",".join(str(x & 255) for x in rest))
    for v, n in tab.items(): db(n, v)
    L.append("m_per: dw " + ",".join(map(str, PER))); L.append("m_env: dw " + ",".join(map(str, ENV))); open(path, "w").write("\n".join(L) + "\n")
def frames(song, count):
    """The registers R0-R13 frame by frame (R13 0: not written): the same steps as music.asm."""
    speed, *orders = SONGS[song]; names = list(INS)
    ch = [dict(q=" ".join(o).split(), i=0, pat=[0xFF], p=0, left=1, len=1, on=0) for o in orders]; tick = 1; beat = 0; r = [0] * 14; out = []
    for _ in range(count):
        beat = (beat + 1) & 255; r[13] = 0; tick -= 1
        if not tick:
            for c in ch:
                c["left"] -= 1
                while not c["left"]:
                    b = c["pat"][c["p"]]; c["p"] += 1
                    if b == 0xFF: c["pat"] = encode(P[c["q"][c["i"] % len(c["q"])]]); c["i"] += 1; c["p"] = 0
                    elif b >= 0x80: c["len"] = b - 0x7F
                    elif b >= 0x60: c["ins"] = INS[names[b - 0x60]]
                    elif b == 0x5E: speed = c["pat"][c["p"]]; c["p"] += 1
                    else:
                        c["left"] = c["len"]; c["on"] = b != 0x5F
                        if b != 0x5F:
                            c.update(n=b, sl=0, v=0, a=0)
                            if c["ins"][5]: r[13] = c["ins"][5]; r[11], r[12] = ENV[b] & 255, ENV[b] >> 8
            tick = speed
        r[7] = 0x3F
        for i, c in enumerate(ch):
            if not c["on"]: r[8 + i] = 0; continue
            vol, arp, slide, mix, noise, env, vib = c["ins"]; per = PER[(c["n"] + arp[c["a"] % len(arp)]) & 255] + c["sl"]; c["a"] += 1; c["sl"] += slide
            if vib: per += (0, 1, 2, 1, 0, -1, -2, -1)[beat >> 1 & 7]
            if not mix & 8: r[6] = noise
            r[7] &= ~(((0 if mix & 1 else 1) | (0 if mix & 8 else 8)) << i); r[2 * i], r[2 * i + 1] = per & 255, per >> 8 & 15
            v = vol[c["v"]]; c["v"] += v < 128; r[8 + i] = v & 31
        out.append(list(r))
    return out
def length(song):
    """Frames of one turn of the song."""
    speed, first, *_ = SONGS[song]; n = 0
    for p in " ".join(first).split():
        for w in P[p].split():
            if w[0] == "@": speed = int(w[1:])
            elif ":" in w: n += int(w.split(":")[1]) * speed
    return n
def render(path, song, rate=22050, over=3):
    LV = [0, .0137, .0205, .0291, .0423, .0618, .0847, .1369, .1691, .2647, .3527, .4499, .5704, .6873, .8482, 1.0]; fr = frames(song, length(song)); st = CLOCK / 8 / rate / over
    tc, tb, nc, lfsr, nb, ec, es, shape = [0.0] * 3, [0] * 3, 0.0, 1, 0, 0.0, 0, 0; hold = False; pcm = bytearray(); low = avg = 0.0
    for r in fr:
        per = [max(1, r[2 * i] | r[2 * i + 1] << 8) for i in range(3)]; np_ = max(1, r[6]) * 2; ep = max(1, r[11] | r[12] << 8) * 2
        if r[13]: shape = r[13]; es = 0; ec = 0.0
        ton, noi = [not r[7] >> i & 1 for i in range(3)], [not r[7] >> (3 + i) & 1 for i in range(3)]
        for _ in range(rate // 50):
            s = 0.0
            for _ in range(over):
                for i in (0, 1, 2):
                    tc[i] += st
                    if tc[i] >= per[i]: k = int(tc[i] // per[i]); tc[i] -= k * per[i]; tb[i] ^= k & 1
                nc += st
                while nc >= np_: nc -= np_; lfsr = lfsr >> 1 | ((lfsr ^ lfsr >> 3) & 1) << 16; nb = lfsr & 1
                ec += st
                if ec >= ep: k = int(ec // ep); ec -= k * ep; es = (es + k) & 31
                e = 15 - (es & 15) if shape == 8 or es < 16 else es & 15
                for i in (0, 1, 2):
                    if (tb[i] or not ton[i]) and (nb or not noi[i]): s += LV[e if r[8 + i] & 16 else r[8 + i]]
            s /= over * 3; low += (s - low) * .55; avg += (low - avg) * .002; pcm += struct.pack("<h", max(-32767, min(32767, int((low - avg) * 42000))))
    with wave.open(path, "wb") as w: w.setparams((1, 2, rate, 0, "NONE", "")); w.writeframes(bytes(pcm))
    print(path, round(len(fr) / 50, 1), "s")
if __name__ == "__main__":
    if sys.argv[1] == "asm": asm(sys.argv[2], sys.argv[3:])
    else: render(sys.argv[2], sys.argv[3])
