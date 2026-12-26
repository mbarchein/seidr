"""test_music.py SONG: the registers the Z80 player computes are those of the model."""
import sys, time
from zx import Spectrum, symbols
import music
song = sys.argv[1]; s = symbols("build/game/engine.sym"); zx = Spectrum("build/game/" + ("game.sna" if song == "title" else "engine.sna")); want = music.frames(song, 1500); bad = ok = 0
try:
    time.sleep(1.2)
    if song != "title": zx.poke(s["nspr"], [0])
    if song == "boss": zx.poke(s["warp"], [186, 0]); zx.poke(s["event"], [3]); time.sleep(2.5); zx.poke(s["force"], [1]); time.sleep(.5); zx.poke(s["nspr"], [0])
    t = time.time()
    while time.time() - t < 24:
        zx.pause(); pc = int(zx.registers()["PC"], 16); f = zx.peek_word(s["frames"]); got = list(zx.peek(s["m_ay"], 11)); f2 = zx.peek_word(s["frames"]); zx.resume()              # (a frame may go by between two commands)
        if not (s["music_play"] <= pc < s["song_stage"] or s["isr"] <= pc < s["isr_stack"] or f != f2 or f == 0 or f > 1500):
            if got == want[f - 1][:11]: ok += 1
            else:
                bad += 1
                if bad < 4: print(hex(pc), "frame", f, got, want[f - 1][:11])
        time.sleep(.05)
finally: zx.close()
print(song, ok, "frames equal,", bad, "different", "PASS" if ok > 30 and not bad else "FAIL"); sys.exit(bad > 0 or ok < 30)
