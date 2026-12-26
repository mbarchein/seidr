"""test_music.py NAME SONG: the registers the Z80 player computes are those of the model."""
import sys, time
from zx import Spectrum, symbols
import music
name, song = sys.argv[1:3]; s = symbols(f"build/{name}/engine.sym"); zx = Spectrum(f"build/{name}/engine.sna"); n = music.length(song); want = music.frames(song, 1500); bad = ok = 0
try:
    t = time.time()
    while time.time() - t < 24:
        zx.pause(); pc = int(zx.registers()["PC"], 16); f = zx.peek_word(s["frames"]); got = list(zx.peek(s["m_ay"], 11)); f2 = zx.peek_word(s["frames"]); zx.resume()
        inside = s["music_play"] <= pc < s["song_" + song] or f != f2 or f == 0 or f > 1500
        if not inside:
            if got == want[f - 1][:11]: ok += 1
            else:
                bad += 1
                if bad < 4: print("frame", f, got, want[f - 1][:11])
        time.sleep(.05)
finally: zx.close()
print(song, ok, "frames equal,", bad, "different", "PASS" if ok > 30 and not bad else "FAIL"); sys.exit(bad > 0 or ok < 30)
