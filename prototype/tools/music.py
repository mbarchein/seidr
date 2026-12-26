#!/usr/bin/env python3
"""Soundtrack: a theme for each stage, its black metal version for the boss and its triumph.
music.py asm OUT            what stays in memory (src/music.asm): instruments, notes, drums
music.py wav OUT SONG [S]   what the player outputs, S seconds of it, through a model of the AY
Songs: title, stage0 to stage7, boss0 to boss7, win0 to win7, over, end. The three of a stage are one tune: they share
its patterns, and the order lists change instrument, key, tempo and the way of picking the notes.
Pattern: "D4:8" (rows), "-:4" rest, "!voice" instrument. Order list: patterns and "s8" frames a row,
"!voice" instrument, "+12" key, "*" each row strikes the note again, "." no longer, "|" the loop goes back here.
"""
import math, struct, sys, wave
CLOCK = 1773400
NAMES = dict(zip("C C# D Eb E F F# G G# A Bb B".split(), range(12)))
freq = lambda n: 440 * 2 ** ((n - 45) / 12)                      # note 0 is C1
PER = [min(4095, round(CLOCK / 16 / freq(n))) for n in range(92)]
ENV = [max(1, (p + 8) >> 4) for p in PER]                        # as the player works it out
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
    saw=([16 + H], [0], 0, 8, 0, 8, 0),
    organ=([9, 11, 12, 12, 11 + H], [0, 7, 12], 0, 8, 0, 0, 0), hum=([6, 8, 10, 11, 10 + H], [0, 0, 7, 7], 0, 8, 0, 0, 1),
    bell=([14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 5, 4, 4, 3, 3, 2, 2, 1, H], [0, 0, 12, 12], 0, 8, 0, 0, 0),
    ice=([12, 11, 9, 8, 7, 6, 5, 4, 4, 3, 3, 2, 2, 1, H], [0, 12, 19], 0, 8, 0, 0, 0),
    anvil=([14, 11, 8, 6, 4, 3, 2, 1, H], [0, 6], 0, 0, 1, 0, 0))
def hits(s, **k):
    """One letter a row: a drum line."""
    M = dict(D="!drum G1", d="!skin D3", S="!stomp C2", b="!bones C4", r="!rattle C4", K="!kick C2", N="!snare G3", X="!crash C4", a="!anvil C5"); o = []
    for ch in s.replace(" ", ""): o.append("-:1" if ch == "." else f"{M[ch]}:1")
    return " ".join(o)
# --- drums every tune can use, always in memory: 16 rows
SHARED = dict(hush="-:16", d1=hits("D..d..D. D.d.r.b."), d2=hits("D..d..D. D.ddS.Sd"), d3=hits("S.bdr.Sb S.dbS.rd"),
    bx=hits("X.KNKNKN KNKNKNKN"), bl=hits("KNKNKNKN KNKNKNKN"), bf=hits("KNKNKNKN NNKNNNNN"), dm=hits("KKKKNKKK KKKKNKKK"), ht=hits("X...K.K. N...K.KK"))
WIN = "s7 d2 d2 d2 d3"
# --- the tunes: patterns, then (drums, melody, bass) of each song
def tune(pats, **songs): return pats, songs
TUNES = [
    # the dungeons: chains, throat singing, a chant in D phrygian
    tune(dict(m1="-:4 D3:6 F3:2 E3:2 D3:2", m2="C3:4 D3:8 -:4", m3="-:4 A3:4 G3:2 F3:2 G3:2 E3:2", m4="F3:3 Eb3:1 D3:8 -:4", b1="D2:6 D2:2 D2:4 D2:2 Eb2:2", b2="D2:3 D2:3 D2:2 F2:3 Eb2:3 D2:2",
              c1=hits("b..r.... b.b.r...")),
         stage=("s8 c1 c1 d1 c1 d1 d2 d1 d2 s4 bx bl bl bf bx bl bl bf s8 d3 c1", "!voice hush hush m1 m2 m3 m4 m1 m2 !trem * +12 m1 m2 m3 m4 m3 m4 m1 m4 !choir . +0 m3 m4", "!throat b1 b1 b1 b2 b1 b2 b1 b2 !saw * b1 b1 b2 b2 b1 b1 b2 b2 !growl . b1 b2"),
         boss=("s4 bx bl bl bf bx bl bl bf ht ht dm dm", "!trem * +12 m1 m2 m3 m4 !lead m3 m4 m1 m4 !choir . +0 m1 m2 m3 m4", "!saw * b1 b1 b2 b2 b1 b1 b2 b2 -2 b1 b2 +0 b1 b2")),
    # the burning village: horns of alarm over galloping drums, E with the flat second
    tune(dict(m1="E3:3 E3:1 B3:4 A3:2 G#3:2 F3:4", m2="E3:3 F3:1 G#3:4 A3:4 B3:4", m3="C4:4 B3:2 A3:2 G#3:4 F3:4", m4="E3:8 -:4 B2:2 D3:2", b1="E2:2 E2:2 E2:2 F2:2 E2:2 E2:2 D2:2 F2:2", b2="A1:4 A1:4 B1:4 F2:4",
              c1=hits("S.ddS.dd S.ddSdSd"), c2=hits("S.dbS.db SSd.S.Sd")),
         stage=("s6 c1 c1 c1 c2 c1 c2 c1 c2 s4 bx bl bx bf s6 c1 c2", "!lur hush m4 m1 m2 m1 m2 m3 m4 !trem * +12 m1 m2 m3 m4 !choir . +0 m3 m4", "!growl b1 b1 b1 b1 b1 b1 b2 b1 !saw * b1 b1 b2 b1 !throat . b2 b1"),
         boss=("s5 ht ht dm dm ht ht bx bl bl bf", "!lead * +12 m1 m2 m3 m4 !trem m3 m2 m1 m2 m3 m4", "!saw * b1 b1 b2 b1 b2 b1 b1 b1 b2 b1")),
    # the coven woods: a crooked waltz of the witches, twelve rows a turn
    tune(dict(rest="-:12", m1="C#3:4 E3:2 G3:4 F#3:2", m2="E3:4 D3:2 C#3:6", m3="G3:4 Bb3:2 A3:4 G3:2", m4="F#3:2 G3:2 E3:2 C#3:6", b1="C#2:6 C#2:4 D2:2", b2="G1:6 A1:6",
              c1=hits("D..b.bd..r.b"), c2=hits("D.bd.bD.dr.d"), c3=hits("XNKNKNKNKNKN"), c4=hits("K.NK.NKKNKNN")),
         stage=("s8 c1 c1 c1 c1 c1 c2 c1 c2 c1 c2 c1 c2 s5 c3 c3 c4 c4 s8 c1 c2", "!voice rest rest m1 m2 m3 m4 m1 m2 !bell +12 m1 m2 m3 m4 !trem * m1 m2 m3 m4 !choir . +0 m3 m4", "!throat b1 b1 b1 b1 b2 b1 b1 b1 !hum +12 b1 b1 b2 b1 !saw * +0 b1 b1 b2 b1 !growl . b2 b1"),
         boss=("s4 c3 c3 c4 c3 c3 c3 c4 c4 c3 c3", "!trem * +12 m1 m2 m3 m4 !choir . +0 m3 m4 !lead * +12 m1 m2 +18 m1 m2", "!saw * b1 b1 b2 b1 b2 b1 b1 b1 +6 b1 b1")),
    # the stave church: organ and tolling bells in G minor
    tune(dict(m1="G3:4 Bb3:4 A3:4 F#3:4", m2="G3:6 D4:2 C4:4 Bb3:4", m3="Eb4:4 D4:4 C4:4 A3:4", m4="Bb3:4 A3:4 G3:8", b1="G2:8 D2:8", b2="Eb2:8 D2:8", c1=hits("D....... ..b....."), c2=hits("D...b... D...b.r.")),
         stage=("s9 hush c1 c1 c1 c2 c2 c2 c2 s4 ht ht bx bf s9 c2 c1", "!organ hush hush m1 m2 m3 m4 m1 m4 !trem * +12 m1 m2 m3 m4 !choir . +0 m3 m4", "!bell +12 b1 b1 b1 b1 b2 b1 b1 b1 !saw * +0 b1 b1 b2 b1 !throat . b2 b1"),
         boss=("s4 bx bl bl bf ht ht ht ht bx bf", "!organ * m1 m2 m3 m4 !trem +12 m1 m2 m3 m4 +15 m1 m4", "!saw * b1 b1 b2 b1 b1 b1 b2 b1 +3 b1 b1")),
    # the frozen fjord: drops of ice in B minor, and something that turns below
    tune(dict(m1="B4:2 F#4:2 D5:2 C#5:2 B4:2 F#4:2 E4:4", m2="G4:2 D4:2 B4:2 A4:2 F#4:4 -:4", m3="E5:2 D5:2 C#5:2 B4:2 Bb4:4 F#4:4", m4="B4:8 -:8", b1="B1:12 C2:4", b2="G1:8 F#1:8", c1=hits("D.....r. ..b....."), c2=hits("D..D..r. D..D.bbr")),
         stage=("s9 c1 c1 c1 c1 c2 c2 c1 c1 s5 ht ht dm dm s9 c2 c1", "!ice hush m4 m1 m2 m3 m4 m1 m2 !trem * m1 m2 m3 m4 !choir . -12 m1 m2", "!throat b1 b1 b1 b2 b2 b1 !growl b1 b2 !saw * b1 b2 b2 b1 !throat . b1 b2"),
         boss=("s6 ht ht dm dm s4 bx bl bl bf bx bf", "!lead * m1 m2 m3 m4 !trem m1 m2 m3 m4 -5 m1 m3", "!saw * b1 b2 b2 b1 +12 b1 b2 b2 b1 +7 b1 b2")),
    # the siege camp: a march of hammers and horns in A minor
    tune(dict(m1="A3:2 A3:1 A3:1 C4:4 B3:2 A3:2 E3:4", m2="A3:2 A3:1 A3:1 D4:4 C4:2 B3:2 G#3:4", m3="E4:4 D4:2 C4:2 B3:4 C4:2 B3:2", m4="A3:6 E3:2 A3:8", b1="A1:2 E2:2 A1:2 E2:2 A1:2 E2:2 G1:2 G#1:2", b2="D2:2 A2:2 D2:2 A2:2 E2:2 B2:2 E2:2 G#2:2",
              c1=hits("D.a.d.a. D.addda."), c2=hits("KrrrNrrr KrKrNrNN")),
         stage=("s7 c1 c1 c2 c2 c1 c1 c2 c2 s4 bx bl bl bf s7 c1 c2", "!lur hush hush m1 m2 m3 m4 m1 m4 !lead * +12 m1 m2 m3 m4 !choir . +0 m3 m4", "!growl b1 b1 b1 b2 b2 b1 b1 b1 !saw * b1 b2 b2 b1 !throat . b2 b1"),
         boss=("s5 c2 c2 dm dm bx bl bl bf ht ht", "!lead * +12 m1 m2 m3 m4 !trem m1 m2 m3 m4 !lur . +0 m1 m4", "!saw * b1 b2 b2 b1 b1 b2 b2 b1 b1 b1")),
    # the sanctuary: a music box in F lydian, too sweet; for the child it turns to minor
    tune(dict(m1="C5:2 A4:2 F4:2 A4:2 B4:4 A4:4", m2="G4:2 B4:2 D5:2 B4:2 C5:8", m3="E5:4 D5:2 C5:2 B4:4 G4:4", m4="A4:4 G4:4 F4:8", m5="C5:2 G#4:2 F4:2 G#4:2 B4:4 G#4:4", b1="F2:8 C2:8", b2="G2:8 F2:8", c1=hits("b....... r......."), c2=hits("D...b... d...r.b.")),
         stage=("s8 hush hush c1 c1 c1 c1 c2 c2 c2 c2 s5 ht ht ht bf s8 c2 c1", "!bell m1 m2 m1 m2 m3 m4 m1 m2 m3 m4 !trem * m5 m2 m3 m5 !choir . -12 m3 m4", "!hum hush hush +12 b1 b2 b2 b1 b1 b2 b2 b1 !saw * +0 b1 b2 b2 b1 !hum . +12 b2 b1"),
         boss=("s4 c1 c1 bx bl bl bf bx bl ht ht bx bf", "!bell m5 m5 !trem * m5 m2 m3 m5 !lead m5 m4 !choir . -12 m5 m3 !trem * +0 m5 m5", "!hum b1 b1 !saw * b1 b2 b2 b1 b1 b1 b1 b2 +1 b1 b1")),
    # the citadel: the horns of the crown in C minor over the great drums
    tune(dict(m1="C3:4 G3:6 F3:2 Eb3:4", m2="D3:4 G3:8 -:4", m3="C4:6 Bb3:2 G#3:4 G3:4", m4="F3:4 Eb3:2 D3:2 C3:8", b1="C2:4 C2:4 C2:4 G1:4", b2="G#1:8 G1:8", c1=hits("S...S... S.S.dddd"), c2=hits("S..dS..d S.S.S.SS")),
         stage=("s8 c1 c1 c1 c1 c2 c2 c1 c2 s4 bx bl bl bf bx bl bl bf s8 c1 c2", "!lur hush m2 m1 m2 m3 m4 m1 m4 !trem * +12 m1 m2 m3 m4 !lead m1 m2 m3 m4 !choir . +0 m3 m4", "!growl b1 b1 b1 b1 b2 b1 b1 b1 !saw * b1 b1 b2 b1 b1 b1 b2 b1 !throat . b2 b1"),
         boss=("s3 bx bl bl bf bx bl bl bf s4 ht ht dm dm bx bl bl bf", "!trem * +12 m1 m2 m3 m4 !lead m1 m2 m3 m4 !lur . +0 m1 m2 m3 m4 !lead * +14 m1 m2 m3 m4", "!saw * b1 b1 b2 b1 b1 b1 b2 b1 b1 b1 b2 b1 +2 b1 b1 b2 b1")),
]
for k, (pats, songs) in enumerate(TUNES):                        # the triumph: horns and choir on the theme, the drums of the feast
    low = [0, 0, 0, 0, -12, 0, -12, 0][k]
    songs["win"] = (WIN, f"!lur {low:+d} m1 m2 m3 m4", "!hum +12 b1 b1 b2 b1") if k != 2 else ("s7 c2 c2 c2 c2", "!lur m1 m2 m3 m4", "!hum +12 b1 b1 b2 b1")
TUNES.append(tune(dict(ch1="-:4 D3:6 F3:2 E3:2 D3:2", ch2="C3:4 D3:8 -:4", ch3="-:4 A3:4 G3:2 F3:2 G3:2 E3:2", ch4="F3:3 Eb3:1 D3:8 -:4", co1="A3:6 A3:2 Bb3:4 A3:4", co2="G3:4 F3:4 G3:2 Eb3:2 D3:4", co3="D4:6 C4:2 Bb3:4 A3:4", co4="G3:4 Bb3:4 A3:8",
                       lu1="D3:12 Eb3:4", lu2="F3:8 Eb3:4 D3:4", b1="D2:6 D2:2 D2:4 D2:2 Eb2:2", b2="D2:3 D2:3 D2:2 F2:3 Eb2:3 D2:2", b3="D2:4 D2:4 C2:4 D2:2 Eb2:2"),
    title=("s9 hush hush d1 d1 d2 d1 d2 d1 d2 d1 d2 d1", "!lur lu1 lu2 !voice ch1 ch2 ch3 ch4 !lur lu1 lu2 !choir co1 co2 co3 co4", "!throat b1 b1 b1 b2 !growl b3 !throat b2 b1 b2 !growl b3 !throat b2 !growl b3 !throat b2")))
# the end of the game: a dirge in D phrygian, a toll and the voices of the dead
TUNES.append(tune(dict(o1="A3:6 G3:2 F3:4 E3:4", o2="F3:4 Eb3:4 D3:8", o3="D4:4 C4:4 Bb3:4 A3:4", o4="G3:4 Eb3:4 D3:8", b1="D2:8 C2:8", b2="Bb1:8 D2:8", c1=hits("D......D ........"), c2=hits("D..d.... b...r...")),
    over=("s9 c1 c1 c2 c2 c1 c1", "!bell o1 o2 !choir o3 o4 !voice o1 o2", "!throat b1 b2 b1 b2 b1 b2")))
# the crown, in time with the scene (f_crown in src/front.asm: its cues are the bars of this one). Bars of 128 frames: three
# of bells as he goes to it, two of sweet voices as it calls him, two of steps down as he refuses it, one of drums; eight of 64
# in black metal, a crash for each blow; three of 144 for his gesture and his way out. After "|" the page of the end: the chant
# of the title, now in C major, again and again
TUNES.append(tune(dict(k1="C3:4 G3:6 F3:2 Eb3:4", k2="D3:4 G3:8 -:4", k3="C4:6 Bb3:2 G#3:4 G3:4", k4="F3:4 Eb3:2 D3:2 C3:8", t1="G3:4 Eb4:6 D4:2 C4:4", t2="C4:4 D4:4 Eb4:8", r1="C4:4 B3:4 Bb3:4 A3:4", r2="G#3:4 G3:4 F#3:4 F3:4", r3="G3:2 G3:2 G3:2 G3:2 G#3:2 G#3:2 B3:2 B3:2",
                       h1="-:4 C4:6 E4:2 D4:2 C4:2", h2="G3:4 C4:8 -:4", h3="-:4 G4:4 F4:2 E4:2 F4:2 D4:2", h4="E4:3 D4:1 C4:8 -:4", h5="A4:4 G4:4 E4:4 G4:4", h6="F4:4 E4:2 D4:2 C4:8",
                       b0="C2:16", b1="C2:4 C2:4 G#1:4 G1:4", b2="C2:8 G1:8", b3="A1:8 C2:8", b4="F1:8 C2:8", b5="G#1:8 C2:8",
                       c1=hits("D......D ........"), c2=hits("D.D.D.D. DDDDSSSS"), c3=hits("D.d..... D.d....."), c4=hits("S.d.S.d. S.d.S.d."), c5=hits("X.KNKNKN X.KNKNKN"), c6=hits("X...S... D.d.S.d.")),
    end=("s8 c1 c1 c1 c3 c3 c4 c4 c2 s4 c5 c5 c5 c5 c5 c5 c5 c5 s9 c6 d1 d2 | d1 d1 d2 d1 d2 d1 d2 d2 d1 d2 c1 c1",
         "!bell k1 k2 k1 !choir t1 t2 !lur r1 r2 r3 !trem * +12 k1 k2 k3 k4 !lead k1 k2 k3 k4 !lur . +0 h5 h6 h2 | !voice h1 h2 h3 h4 !choir h5 h6 h3 h4 !lur h1 h2 !organ h5 h6",
         "!throat b0 b0 b0 !hum +12 b5 b5 !growl +0 b0 b0 b1 !saw * b1 b1 b1 b1 b1 b1 b1 b1 !hum . +12 b3 b4 b2 | b2 b2 b2 b2 b3 b4 b2 b2 b2 b2 b3 b4")))
def note(s):
    n = s[:-1]; return NAMES[n] + 12 * (int(s[-1]) - 1)
def encode(text):
    """$00-$5B note, $5F rest, $60 + instrument, $80 + rows - 1, $FF end; what does not change is not repeated."""
    out, ln, ins, names = [], None, None, list(INS)
    for w in text.split():
        if w[0] == "!":
            i = 0x60 + names.index(w[1:])
            if i != ins: out.append(i); ins = i
        else:
            n, k = w.split(":"); k = int(k)
            if k != ln: out.append(0x7F + k); ln = k
            out.append(0x5F if n == "-" else note(n))
    return out + [0xFF]
def rows(text): return sum(int(w.split(":")[1]) for w in text.split() if ":" in w)
def loop(text):
    """Where the loop goes back to in the order list: each word after "|" is one thing of it."""
    return len(order(text)) - len(text.partition("|")[2].split()) if "|" in text else 0
def order(text):
    """[(command, value) or pattern name]: 1 key, 2 pick, 3 speed, 4 instrument. The loop goes back to the start, or to "|"; what changes later is set there."""
    o = []; w = text.replace("|", " ").split()
    if any(x[0] in "+-" for x in w) and w[1][0] not in "+-" and w[0][0] not in "+-": o.append((1, 0))
    if "*" in w and "." in w: o.append((2, 0))
    for x in w:
        if x[0] in "+-": o.append((1, int(x) & 255))
        elif x in "*.": o.append((2, int(x == "*")))
        elif x[0] == "s" and x[1:].isdigit(): o.append((3, int(x[1:])))
        elif x[0] == "!": o.append((4, list(INS).index(x[1:])))
        else: o.append(x)
    return o
def locate(song): return (8, "title") if song == "title" else (9, "over") if song == "over" else (10, "end") if song == "end" else (int(song[-1]), song[:-1])
def orders(song):
    k, kind = locate(song); pats, songs = TUNES[k]; return {**SHARED, **pats}, [order(c) for c in songs[kind]]
SONGS = ["title"] + [f"{n}{k}" for n in ("stage", "boss", "win") for k in range(8)] + ["over", "end"]
for _s in SONGS:
    _p, _o = orders(_s); _r = [[rows(_p[x]) for x in c if isinstance(x, str)] for c in _o]; assert _r[0] == _r[1] == _r[2], (_s, _r)
# --- memory: the tune of the stage is unpacked at TUNE, what never changes ends there
def tune_bytes(k, base, shared):
    """Three lists a song, the lists, the patterns it has of its own."""
    pats, songs = TUNES[k]; used = [n for n in pats if any(n in c.split() for s in songs.values() for c in s)]; at = {}; head = 6 * len(songs); lists = [order(c) for s in songs.values() for c in s]; backs = [loop(c) for s in songs.values() for c in s]
    pos = base + head; where = []
    for l in lists: where.append(pos); pos += 2 * len(l) + 4
    for n in used: at[n] = pos; pos += len(encode(pats[n]))
    word = lambda v: v.to_bytes(2, "little"); out = b"".join(map(word, where))
    for l, w, k in zip(lists, where, backs): out += b"".join(bytes([x[1], x[0]]) if isinstance(x, tuple) else word(at.get(x) or shared[x]) for x in l) + word(0) + word(w + 2 * k)
    return out + b"".join(bytes(encode(pats[n])) for n in used)
def shared_bytes(base):
    """Drums, instruments, notes; and the address of each thing."""
    out = b""; at = {}
    for n, p in SHARED.items(): at[n] = base + len(out); out += bytes(encode(p))
    tab = {}
    for vol, arp, *_ in INS.values(): tab.setdefault(tuple(vol)); tab.setdefault((*arp, 128))
    for v in tab: tab[v] = base + len(out); out += bytes(x & 255 for x in v)
    at["m_ins"] = base + len(out)
    for vol, arp, *rest in INS.values(): out += tab[tuple(vol)].to_bytes(2, "little") + tab[(*arp, 128)].to_bytes(2, "little") + bytes(x & 255 for x in rest)
    at["m_per"] = base + len(out); return out + b"".join(p.to_bytes(2, "little") for p in PER), at
END = 0x7FF0; ROOM = max(len(tune_bytes(k, 0x7000, {n: 0x7000 for n in SHARED})) for k in range(len(TUNES))); TUNE = END - ROOM; FIXED = TUNE - len(shared_bytes(0x7000)[0])
def packed_tune(k): return tune_bytes(k, TUNE, shared_bytes(FIXED)[1])
def asm(path):
    d, at = shared_bytes(FIXED); open(path, "w").write(f"m_free:\n ASSERT $ <= {FIXED}\n DISPLAY \"free before the music: \",/D,{FIXED}-$\n org {FIXED}\n db " + "\n db ".join(",".join(map(str, d[i:i + 32])) for i in range(0, len(d), 32)) + f"\nm_ins equ {at['m_ins']}\nm_per equ {at['m_per']}\nTUNE:\nsong_title: ds {ROOM}\nsong_stage equ TUNE\nsong_boss equ TUNE+6\nsong_win equ TUNE+12\n ASSERT TUNE = {TUNE}\n")
def frames(song, count):
    """The registers R0-R13 frame by frame (R13 0: not written): the same steps as music.asm."""
    pats, lists = orders(song); back = [loop(c) for c in TUNES[locate(song)[0]][1][locate(song)[1]]]; pats = {n: encode(p) for n, p in pats.items()}; names = list(INS); speed = 6
    ch = [dict(q=o, back=k, i=0, pat=[0xFF], p=0, left=1, len=1, on=0, key=0, pick=0, ins=None) for o, k in zip(lists, back)]; tick = 1; beat = 0; r = [0] * 14; out = []
    def strike(c):
        c.update(on=1, sl=0, v=0, a=0)
        if c["ins"][5]: r[13] = c["ins"][5]; r[11], r[12] = ENV[c["n"]] & 255, ENV[c["n"]] >> 8
    for _ in range(count):
        beat = (beat + 1) & 255; r[13] = 0; tick -= 1
        if not tick:
            for c in ch:
                c["left"] -= 1
                if c["left"]:
                    if c["pick"] and c["on"]: strike(c)
                    continue
                while not c["left"]:
                    b = c["pat"][c["p"]]; c["p"] += 1
                    if b == 0xFF:
                        while True:
                            x = c["q"][c["i"]]; c["i"] = c["i"] + 1 if c["i"] + 1 < len(c["q"]) else c["back"]
                            if isinstance(x, str): c["pat"] = pats[x]; c["p"] = 0; break
                            n, v = x
                            if n == 1: c["key"] = v
                            elif n == 2: c["pick"] = v
                            elif n == 3: speed = v
                            else: c["ins"] = INS[names[v]]
                    elif b >= 0x80: c["len"] = b - 0x7F
                    elif b >= 0x60: c["ins"] = INS[names[b - 0x60]]
                    else:
                        c["left"] = c["len"]
                        if b == 0x5F: c["on"] = 0
                        else: c["n"] = (b + c["key"]) & 255; assert c["n"] < 92, (song, c["n"]); strike(c)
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
    pats, lists = orders(song); speed = 6; n = 0
    for x in lists[0]:
        if isinstance(x, str): n += rows(pats[x]) * speed
        elif x[0] == 3: speed = x[1]
    return n
def render(path, song, secs=999, rate=22050, over=3):
    LV = [0, .0137, .0205, .0291, .0423, .0618, .0847, .1369, .1691, .2647, .3527, .4499, .5704, .6873, .8482, 1.0]; fr = frames(song, min(length(song), int(secs) * 50)); st = CLOCK / 8 / rate / over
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
    if sys.argv[1] == "asm": asm(sys.argv[2])
    elif sys.argv[1] == "wav": render(*sys.argv[2:])
    else:
        for s in SONGS: frames(s, length(s) + 50); print(s, round(length(s) / 50, 1), "s")
        print("tunes", [len(packed_tune(k)) for k in range(len(TUNES))], "room", ROOM, "fixed", TUNE - FIXED)
