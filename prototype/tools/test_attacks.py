"""test_attacks.py NAME...: every enemy and every boss shoots what it should."""
import sys, time
from zx import Spectrum, symbols
T = dict(arrow=8, spear=9, axe=10, orb=11, boulder=12, flame=13, venom=14, star=15, hammer=16)
TROOPS = ["infantry", "archer", "mage", "horse", "catapult"]; BOSSES = ["garmr", "starkadr", "julebukk", "gullveig", "jormungandr", "volundr", "baldr", "emperor"]
WANT = dict(infantry={"spear"}, archer={"arrow"}, mage={"orb", "flame"}, horse={"axe"}, catapult={"boulder"}, garmr={"flame"}, starkadr={"axe", "spear"}, julebukk={"orb"}, gullveig={"flame"},
            jormungandr={"venom"}, volundr={"hammer", "boulder"}, baldr={"star"}, emperor={"spear", "orb"})
RUSH = {"infantry", "horse", "garmr", "julebukk", "emperor"}; bad = 0; s = symbols("build/game/engine.sym")
for name in sys.argv[1:] or WANT:
    boss = name in BOSSES; zx = Spectrum("build/game/engine.sna", 10500 + list(WANT).index(name)); seen, rush, most = set(), False, 0; n = s["NSHOT"]
    try:
        time.sleep(1.2)
        if boss: zx.poke(s["stage"], [BOSSES.index(name)]); zx.poke(s["warp"], [190, 0])
        zx.poke(s["event"], [3]); time.sleep(2)
        if boss: zx.poke(s["force"], [1]); time.sleep(.8); zx.poke(s["force"], [0]); zx.poke(s["nspr"], [1])
        else: k = TROOPS.index(name) + 1; zx.poke(s["p_mix"], [k] * 8); zx.poke(s["p_wait"], [0]); zx.poke(s["event"], [0]); [zx.poke(s["objs"] + 16 * i, [k, 40 + 40 * i, 50, 4, 9, 0, [1, 1, 1, 0, 3][k - 1], 236, 9, 0, 0, 9, 0, 0, 0, 0]) for i in (3, 4)]; zx.poke(s["nspr"], [4])
        t = time.time()
        while time.time() - t < 17:
            for v, x in (("reloadt", 255), ("life", 37), ("glow", 38)): zx.poke(s[v], [x])
            d = zx.peek(s["shots"], 16 * n); a = {d[i] for i in range(0, 16 * n, 16) if 8 <= d[i] <= 16}; seen |= {x for x, v in T.items() if v in a}
            most = max(most, sum(8 <= d[i] <= 16 for i in range(0, 16 * n, 16))); rush |= any(zx.peek(s["objs"] + 16 * i + 9)[0] == 2 for i in ((1,) if boss else (3, 4)))
    finally: zx.close()
    good = seen == WANT[name] and (rush or name not in RUSH); bad += not good
    print("ok  " if good else "FAIL", name, sorted(seen), "rushes" if rush else "", "up to", most, "in the air", flush=True)
sys.exit(bad)
