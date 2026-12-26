"""test_music.py title | stageK | bossK | winK | over | end [fire] (K 0 to 7): the registers the Z80 player computes are those of the model.
fire: firing all the time, the two channels without sounds must not lose a frame."""
import sys, time
from zx import Spectrum, symbols
import music
song = sys.argv[1]; s = symbols("build/game/engine.sym"); zx = Spectrum("build/game/" + ("game.sna" if song == "title" else "engine.sna")); want = music.frames(song, 1500); bad = ok = 0; fire = "fire" in sys.argv; heard = 0
def part(r): return [r[i] for i in (2, 3, 4, 5, 9, 10)] + [r[7] & 0x36] if fire else r[:6] + [r[6] if ~r[7] & 0x38 else 0] + r[7:11]             # (the noise counts only while it is heard)
try:
    time.sleep(1.2)
    if song != "title": zx.poke(s["stage"], [7 if song == "end" else 0 if song == "over" else int(song[-1])]); zx.poke(s["warp"], [186, 0] if song[:3] in ("bos", "win", "end") else [8, 0]); zx.poke(s["event"], [3]); time.sleep(2.5); zx.poke(s["nspr"], [0])
    if song[:3] in ("bos", "win", "end"): zx.poke(s["force"], [1]); time.sleep(.5); zx.poke(s["force"], [0]); zx.poke(s["nspr"], [0])
    if song[:3] == "win": time.sleep(1.2); zx.poke(s["nspr"], [1]); zx.poke(s["bosshp"], [1]); zx.poke(s["pcount"], [1, 9, 1, 1, 1, 1]); zx.poke(s["cast"], [2]); time.sleep(.8); zx.poke(s["hold"], [1])
    if song == "end": time.sleep(1.2); zx.poke(s["nspr"], [0]); zx.poke(s["wleft"], [0]); zx.poke(s["finev"], [1]); zx.poke(s["fin"], [4]); time.sleep(.6)
    if song == "over": zx.poke(s["souls"], [0]); zx.poke(s["lives"], [0]); zx.poke(s["inv"], [4]); zx.poke(s["finev"], [3]); zx.poke(s["fin"], [s["FALLING"]]); time.sleep(2.5)
    if fire: zx.poke(s["demo"], [1])
    t = time.time()
    while time.time() - t < 24:
        zx.pause(); pc = int(zx.registers()["PC"], 16); f = zx.peek_word(s["frames"]); got = list(zx.peek(s["m_ay"], 11)); f2 = zx.peek_word(s["frames"]); zx.resume()              # (a frame may go by between two commands)
        if not (s["music_play"] <= pc < s["song_stage"] or s["isr"] <= pc < s["isr_stack"] or f != f2 or f == 0 or f > 1500 or song[:3] == "win" and f < 60 or song in ("over", "end") and f < 40):
            heard += got[8] != want[f - 1][8]
            if part(got) == part(want[f - 1]): ok += 1
            else:
                bad += 1
                if bad < 4: print(hex(pc), "frame", f, got, want[f - 1][:11])
        time.sleep(.05)
finally: zx.close()
print(song, ok, "frames equal,", bad, "different", f"sounds heard in {heard}" if fire else "", "PASS" if ok > 30 and not bad and (heard or not fire) else "FAIL"); sys.exit(bad > 0 or ok < 30 or fire and not heard)
