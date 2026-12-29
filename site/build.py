#!/usr/bin/env python3
"""build.py CLIPS TRAILER.mp4: the web page of the game in site/public, from the build of the game. CLIPS: see tools/promo/record.py.
build.py page: only the page, its style and its script. build.py game: these, and the game (make game).
What it writes is kept in git, so that the image can be made (docker build site) without the emulator."""
import html, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); OUT = os.path.join(HERE, "public")
sys.path[:0] = [os.path.join(ROOT, "tools/promo"), os.path.join(ROOT, "prototype/tools")]
import art, stages, trailer as T
ALL = sys.argv[1] not in ("page", "game")
if ALL: CLIPS, VIDEO = sys.argv[1:3]; T.CLIPS = CLIPS
REL = open(os.path.join(ROOT, "prototype/VERSION")).read().strip(); URL = os.environ.get("SITE_URL", "https://mbarchein.itch.io/seidr/"); CODE = "https://github.com/mbarchein/seidr"; YOUTUBE = "https://www.youtube.com/watch?v=Thgc_ZCcoZ8"
e = html.escape; path = lambda *p: os.path.join(OUT, *p)
if ALL: shutil.rmtree(OUT, ignore_errors=True); os.makedirs(path("img"))
for f in ("style.css", "play.js"): shutil.copy(os.path.join(HERE, f), path(f))
CSSCOL = {1: "#00f", 2: "#f00", 3: "#f0f", 4: "#0f0", 5: "#0ff", 6: "#ff0", 7: "#fff"}

# --- pictures
def grid_svg(rows, colour, label="", cls=""):
    """Rows of booleans, as an SVG of runs."""
    w = max(len(r) for r in rows); d = ""
    for y, r in enumerate(rows):
        x = 0
        while x < len(r):
            n = x
            while n < len(r) and r[n]: n += 1
            if n > x: d += f"M{x} {y}h{n - x}v1h-{n - x}z"
            x = max(n, x + 1)
    a = f' role="img" aria-label="{e(label)}"' if label else ' aria-hidden="true"'
    return f'<svg class="px {cls}" viewBox="0 0 {w} {len(rows)}"{a} style="--w:{w}" shape-rendering="crispEdges"><path fill="{colour}" d="{d}"/></svg>'
def words(s, colour="currentColor", cls=""):
    """A line in the letters of the game."""
    rows = [[] for _ in range(5)]
    for ch in s.upper():
        for y, b in enumerate(T.FONT[ch]): rows[y] += [b >> 2 & 1, b >> 1 & 1, b & 1, 0]
    return grid_svg(rows, colour, cls=cls)
def title(tag, lines, colour):
    """A heading: each line one row of large letters, the text itself for who does not see it."""
    return f'<{tag}><span class="sr">{e(" ".join(lines))}</span>' + "".join(words(l.ljust(max(map(len, lines))), colour, "head") for l in lines) + f"</{tag}>"
def write_apng(name, frames, w=256, h=192):
    """[(ticks, pixels)] as an animated PNG with only what changes; and the first one, still."""
    head = lambda n: b"\x89PNG\r\n\x1a\n" + T.chunk(b"IHDR", T.struct.pack(">IIBBBBB", w, h, 8, 3, 0, 0, 0)) + n + T.chunk(b"PLTE", b"".join(map(bytes, T.PAL)) + b"\0\0\0") + T.chunk(b"tRNS", b"\xff" * len(T.PAL) + b"\0")
    pack = lambda p, c: T.zlib.compress(b"".join(b"\0" + p[i:i + c] for i in range(0, len(p), c)), 9); out = b""; seq = 0; prev = None
    for ticks, p in frames:
        x0, y0, cw, ch, blend = 0, 0, w, h, 0; data = pack(p, w)
        if prev is not None:
            ys = [y for y in range(h) if p[y * w:y * w + w] != prev[y * w:y * w + w]] or [0]; y0, ch = ys[0], ys[-1] - ys[0] + 1
            q = bytes(a if a != b else len(T.PAL) for a, b in zip(p[y0 * w:(y0 + ch) * w], prev[y0 * w:(y0 + ch) * w])); data = pack(q, w); blend = 1
        out += T.chunk(b"fcTL", T.struct.pack(">IIIIIHHBB", seq, cw, ch, x0, y0, ticks * 2, 100, 0, blend)); seq += 1
        if prev is None: out += T.chunk(b"IDAT", data)
        else: out += T.chunk(b"fdAT", T.struct.pack(">I", seq) + data); seq += 1
        prev = p
    open(path("img", name + ".png"), "wb").write(head(T.chunk(b"acTL", T.struct.pack(">II", len(frames), 0))) + out + T.chunk(b"IEND", b""))
    open(path("img", name + "-still.png"), "wb").write(head(b"") + T.chunk(b"IDAT", pack(frames[0][1], w)) + T.chunk(b"IEND", b""))
def clip(name, first, last):
    f = [x for x in T.pickle.load(open(f"{CLIPS}/{name}.pk", "rb")) if first <= x[0] <= last]
    write_apng(name, [((f[i + 1][0] if i + 1 < len(f) else f[i][0] + 3) - f[i][0], T.pixels(s)) for i, (t, s) in enumerate(f)])
def moving(name, alt):
    return f'<picture><source srcset="img/{name}-still.png" media="(prefers-reduced-motion: reduce)"><img src="img/{name}.png" width="256" height="192" loading="lazy" alt="{e(alt)}"></picture>'
if ALL:
    for k in range(8): clip(f"stage{k + 1}", 30, 200); clip(f"boss{k + 1}", 60, 220)
    for k in ("fire", "frost", "poison", "dragon", "double", "death"): clip(k, 15, 175)
    write_apng("loading", [(1, T.pixels(T.SCR))]); os.remove(path("img", "loading-still.png")); write_apng("title", [(1, T.png_pixels(os.path.join(ROOT, "prototype/build/game/title.png")))]); os.remove(path("img", "title-still.png"))
    shutil.copy(os.path.join(ROOT, "gallery/files/promo_poster.png"), path("img/poster.png"))
    G = os.path.join(ROOT, "prototype/build/game"); shutil.copy(f"{G}/seidr.tap", path("seidr.tap")); shutil.copy(f"{G}/game.sna", path("game.sna")); shutil.copy(VIDEO, path("trailer.mp4"))
    shutil.copytree(os.path.join(ROOT, "gallery/emu/jsspeccy"), path("jsspeccy"), ignore=shutil.ignore_patterns(".DS_Store"))
if sys.argv[1] == "game":
    for f in ("seidr.tap", "game.sna"): shutil.copyfile(os.path.join(ROOT, "prototype/build/game", f), path(f))
b = lambda pic: [[c == "#" for c in r.ljust(8)] for r in pic]
ICON = {k: grid_svg(b(v), CSSCOL[art.PCOL[k]], cls="icon") for k, v in art.PICON.items()}; ICON["life"] = grid_svg(b(art.HEART), CSSCOL[2], cls="icon"); ICON["soul"] = grid_svg(b(art.GHOST), CSSCOL[7], cls="icon")
TILE = {n: grid_svg([[bool(c) for c in r] for r in pic], CSSCOL[ink & 7], cls="tile") for n, pic, ink, *_ in art.EXTRA}
open(path("icon.svg"), "w").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16"><rect width="16" height="16"/><path d="M5 2v12M5 6l5-4M5 10l5-4" stroke="#f00" stroke-width="2" fill="none"/></svg>')

# --- words
ABOUT = ["Bars, chains and torches. The first lancers and archers.", "Thatched houses on fire, and the first riders.", "Firs, standing stones and ritual circles. Rival mages.", "Graves outside; pews, columns and stained glass inside.",
         "Ice floes, ships and spires of ice. Riders on the ice.", "Tents, stockades and the catapults.", "Columns, altars and veils of light. Mages in number.", "The red carpet to the throne. Every kind of enemy."]
BOSS = ["Three flames in a fan, and a charge.", "Rings of axes and bursts of spears.", "The he-goat charges, then sends an orb from each side.", "Rain of fire, and a spiral of it.", "A wall of venom with a single gap.", "A hammer that returns, and boulders.", "A child. Rings and spirals of stars.", "Bursts of spears, paired orbs and a charge."]
NAME = ["Garmr", "Starkaðr", "Julebukk", "Gullveig", "Jörmungandr", "Völundr", "Baldr", "The emperor"]
src = open(os.path.join(ROOT, "prototype/tools/game.py")).read(); i = src.index("LORE = ["); LORE = eval(src[i + 7:src.index("]", i) + 1])
low = lambda s: s[0] + s[1:].lower().replace(" odin", " Odin").replace(" north", " North")
sentence = lambda s: ". ".join(x[:1] + x[1:].lower() for x in s.split(". ")).replace("odin", "Odin").replace("north", "North")
POWER = [("fire", "fire", "Ring of fire", "Eight flames outwards. They burn the shots in the air."), ("frost", "frost", "Frost", "Everyone stands still for about five seconds; a boss, for half of that."), ("cloud", "poison", "Poison cloud", "Ten clouds rise at random and wear down whoever touches them."),
         ("dragon", "dragon", "The dragon", "It crosses the field and burns every row it flies over."), ("twin", "double", "The twin", "A mirrored wizard fires with you and draws half of the attacks, for about seven seconds."), ("death", "death", "Sudden death", "Every trooper in view falls. A boss loses about a fifth of its life.")]
key = lambda k, wide="": f'<kbd class="{wide}">{k}</kbd>'
stage = "".join(f"""<article>{moving(f"stage{k + 1}", f"Stage {k + 1}, {low(n)}, in play")}{moving(f"boss{k + 1}", f"{NAME[k]}, the boss of stage {k + 1}")}
<div><h3>{k + 1}. {low(n)}</h3><p class="lore">{e(sentence(LORE[k]))}</p><p>{ABOUT[k]}</p><p><b>{NAME[k]}.</b> {BOSS[k]}</p></div></article>""" for k, (n, *_) in enumerate(stages.STAGES))
power = "".join(f'<li>{moving(c, n + ", in play")}<div>{key(i + 1)}{ICON[k]}<h3>{n}</h3><p>{d}</p></div></li>' for i, (k, c, n, d) in enumerate(POWER))
THINGS = [(ICON["soul"], "Souls", "Each enemy that falls leaves one. It drifts towards you for about five seconds and feeds your light."), (ICON["life"], "Lives", "You begin with three. A hundred souls grant another."),
          (TILE["bread"], "Bread", "Restores about a fifth of your life."), (TILE["apple"], "Apple of Idunn", "Restores more than two fifths."), (TILE["fire"], "Runestones", "Each one adds a charge of the power it shows, up to nine."),
          (TILE["parapet"], "Parapets", "Someone crouches behind. A guard who is down cannot be wounded: wait for the head."), (TILE["spikes"], "Spikes", "They wound whoever steps on them."), (TILE["plate"], "Dart plate", "Two arrows, one from each side. Once."), (TILE["snare"], "Snare", "Holds you for about a second. Once.")]
things = "".join(f"<li>{i}<div><h3>{n}</h3><p>{d}</p></div></li>" for i, n, d in THINGS)
rune = lambda k: '<svg viewBox="-1 -1 6 8"><path d="' + "".join(f"M{a} {c}L{d} {f}" for a, c, d, f in T.RUNES[k]) + '"/></svg>'
runes = lambda a: f'<div class="runes" aria-hidden="true">{"".join(rune(k) for k in range(a, a + 4))}</div>'
size = lambda f: os.path.getsize(path(f))
page = open(os.path.join(HERE, "template.html")).read()
for k, v in dict(H_STORY=title("h2", ["One renegade wizard.", "An empire behind him."], "#000"), H_PLAY=title("h2", ["How to stay alive"], "#ff0"), H_POWERS=title("h2", ["Six forbidden powers"], "#0ff"), H_STAGES=title("h2", ["Eight stages.", "Eight lords of the North."], "#f00"),
                 H_REAL=title("h2", ["On your Spectrum"], "#000"), RUNES_A=runes(0), RUNES_B=runes(4), STAGES=stage, POWERS=power, THINGS=things, REL=REL, URL=URL, CODE=CODE, YOUTUBE=YOUTUBE, TAPE=f"{size('seidr.tap') / 1024:.0f} KB", VIDEO=f"{size('trailer.mp4') / 1e6:.0f} MB").items(): page = page.replace("{{" + k + "}}", v)
assert "{{" not in page; open(path("index.html"), "w").write(page)
print(sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(OUT) for f in fs) // 1024, "KB")
