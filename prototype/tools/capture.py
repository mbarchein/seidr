"""capture.py stage|boss K, capture.py win K, or capture.py power NAME...: animations of the game, build/game/v_*.png.
capture.py fall: the death of the wizard, v_fall.png; over K: of the last one, v_over.png; end: of the crown, v_end.png. capture.py title: the title screen, build/game/title.png."""
import sys, time
from zx import Spectrum, symbols, save_apng
D = "build/game/"; what = sys.argv[1]; N = "game" if what == "title" else "engine"; s = symbols(f"{D}{N}.sym"); zx = Spectrum(f"{D}{N}.sna", 10700); p = lambda n, *v: zx.poke(s[n], list(v))
def begin(k, warp): p("stage", k); p("warp", warp & 255, warp >> 8); p("event", 3); time.sleep(2.2); p("lives", 3)
def record(name, n, each=lambda i: 0, wait=.05, ms=120):
    fr = []
    for i in range(n): each(i); zx.pause(); fr.append(zx.peek_bank(7 if zx.peek(s["port"])[0] & 8 else 5, 0, 6912)); zx.resume(); time.sleep(wait)
    zx.keys({}); save_apng(fr, f"{D}v_{name}.png", ms)
def walk(i):                                                     # up, weaving, always firing
    if i % 6 == 0: p("life", 37); side = (0, 1, 0, 2)[i // 12 % 4]; zx.keys({0x7F: 1, 0xFB: 1, 0xDF: side} if side else {0x7F: 1, 0xFB: 1})
def duel(i):
    if i % 4 == 0:
        p("life", 37); o = zx.peek(s["objs"], 20); d = o[17] + 18 - o[1]; r = {0x7F: 1}
        if abs(d) > 10: r[0xDF] = 1 if d > 0 else 2
        if o[3] or i % 12 == 0: r[0xFB] = 1
        if o[2] < 110: r = {0x7F: 1, 0xFD: 1}
        zx.keys(r)
try:
    time.sleep(1.2)
    if what == "title": time.sleep(2); zx.keys({0x7F: 1}); time.sleep(.2); zx.keys({}); time.sleep(3); save_apng([zx.visible_screen(s["port"])], D + "title.png")
    elif what == "fall": begin(0, 1500); time.sleep(1.5); p("lives", 3); p("life", 0); p("lives", 2); p("inv", 4); p("finev", 3); p("fin", s["FALLING"]); record("fall", 45)
    elif what == "over": k = int(sys.argv[2]); begin(k, 188 if k else 1500); p("force", int(k > 0)); time.sleep(1.5); p("force", 0); p("souls", 0x47); p("life", 0); p("lives", 0); p("inv", 4); p("finev", 3); p("fin", s["FALLING"]); record("over", 100)
    elif what == "stage": k = int(sys.argv[2]); begin(k, 1700); record(f"stage{k + 1}", 90, walk)
    elif what == "boss": k = int(sys.argv[2]); begin(k, 188); p("force", 1); time.sleep(.5); p("force", 0); time.sleep(.6); record(f"boss{k + 1}", 80, duel)
    elif what == "end":
        begin(7, 188); p("force", 1); time.sleep(.5); p("force", 0); time.sleep(1.2); p("life", 37); p("bosshp", 1); p("pcount", *[9] * 6); p("cast", 6)
        while zx.peek(s["fin"])[0] < 4: time.sleep(.1)
        record("end", 190, wait=.12, ms=210)
    elif what == "win":
        k = int(sys.argv[2]); begin(k, 188); p("force", 1); time.sleep(.5); p("force", 0); time.sleep(1.2); p("life", 37); p("bosshp", 1); p("pcount", *[9] * 6); p("cast", 6); record(f"win{k + 1}", 100)
    else:
        for name in sys.argv[2:]: begin(2, 1500); p("pcount", *[9] * 6); time.sleep(1); p("cast", ("fire", "frost", "poison", "dragon", "double", "death").index(name) + 1); record(name, 32, walk if name == "double" else lambda i: 0)
finally: zx.close()
