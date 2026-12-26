"""test_attacks.py [SCENE...]: every enemy and every boss shoots what it should; also its stills."""
import sys, time
from zx import Spectrum, symbols, save_apng
T = dict(arrow=8, spear=9, axe=10, orb=11, boulder=12, flame=13, venom=14, star=15, hammer=16)
WANT = dict(infantry={"spear"}, archer={"arrow"}, mage={"orb"}, horse={"axe"}, catapult={"boulder"}, garmr={"flame"}, starkadr={"axe", "spear"}, julebukk={"orb"}, gullveig={"flame"},
            jormungandr={"venom"}, volundr={"hammer", "boulder"}, baldr={"star"}, emperor={"spear", "orb"})
RUSH = {"infantry", "horse", "garmr", "julebukk", "emperor"}; bad = 0
for k, name in enumerate(sys.argv[1:] or WANT):
    s = symbols(f"build/{name}/engine.sym"); zx = Spectrum(f"build/{name}/engine.sna", 10000 + k); seen, rush, most = set(), False, 0; fr = []
    try:
        zx.poke(s["nspr"], [1 if s["BOSSID"] else 3]); zx.poke(s["demo"], [0]); t = time.time()          # still: he steps on no dart plate
        while time.time() - t < 17:
            zx.poke(s["reloadt"], [255]); zx.poke(s["life"], [37]); n = s["NSHOT"]; d = zx.peek(s["shots"], 16 * n); a = {d[i] for i in range(0, 16 * n, 16) if 8 <= d[i] <= 16}; seen |= {x for x, v in T.items() if v in a}
            most = max(most, sum(8 <= d[i] <= 16 for i in range(0, 16 * n, 16))); rush |= any(zx.peek(s["objs"] + 16 * i + 9)[0] == 2 for i in (1, 2, 3))
            if len(fr) < 40 and time.time() - t > 2: zx.pause(); fr.append(zx.peek_bank(7 if zx.peek(s["port"])[0] & 8 else 5, 0, 6912)); zx.resume(); time.sleep(.05)
        save_apng(fr, f"build/{name}/anim.png", 120)
    finally: zx.close()
    good = seen == WANT[name] and (rush or name not in RUSH); bad += not good
    print("ok  " if good else "FAIL", name, sorted(seen), "rushes" if rush else "", "up to", most, "in the air", flush=True)
sys.exit(bad)
