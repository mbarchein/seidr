#!/usr/bin/env python3
"""Builds gallery/index.html (served at :8081) and gallery/publish.html, the
same page without the emulator. Every item keeps a fixed reference."""
import html, json, os
G = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "gallery")
sk = json.load(open(os.path.join(G, "sketches.json"))); e = html.escape
# fixed references; B-012 and B-013 (the old narrow windows) are retired
REF = {"files/troops.png": 9, "files/bosses.png": 10, "files/grid.png": 11, "files/roses.png": 14, "files/tiles.png": 15, "files/scenery.png": 16, "files/poses.png": 17, **{f"files/stage{n}.png": n for n in range(1, 9)}}
for s in sk: s["ref"] = f"B-{REF[s['file']]:03d}"
MARCH = [("stage1", "1. The dungeons", "Cells with bars, chains and torches. Lancers and archers."),
         ("stage2", "2. The burning village", "Thatched houses on fire. The first riders."),
         ("stage3", "3. The coven woods", "Firs, standing stones and ritual circles. Rival mages."),
         ("stage4", "4. The stave church", "Graves outside; pews, columns and stained glass inside."),
         ("stage5", "5. The frozen fjord", "Ice floes, ships and spires of ice. Riders on the ice."),
         ("stage6", "6. The siege camp", "Tents, stockades and the catapults."),
         ("stage7", "7. The sanctuary", "Columns, altars and veils of light. Mages in number."),
         ("stage8", "8. The citadel", "The red carpet to the throne. Every kind of enemy.")]
POWERS = [("fire", "1. Ring of fire", "Eight flames leave the wizard and burn every shot in the air."), ("frost", "2. Frost", "Troops and guards stand still for about five seconds; a boss, for half of the time."), ("poison", "3. Poison cloud", "Ten clouds rise at random over the screen and kill the troops that touch them."),
          ("dragon", "4. Dragon", "Flies over the field and burns every row it crosses."), ("double", "5. Double", "Mirrors the wizard, fires with him and draws half of the attacks."), ("death", "6. Sudden death", "Kills every trooper in view; a boss loses about a fifth of its life.")]
BOSSES = [("boss1", "Garmr", "Fan of three flames and a charge."), ("boss2", "Starkaðr", "Rings of axes and bursts of spears."), ("boss3", "Julebukk", "Charges, then two orbs that close in from both sides."), ("boss4", "Gullveig", "Rain and spiral of fire."),
          ("boss5", "Jörmungandr", "Fan of five and a wall of venom with one gap."), ("boss6", "Völundr", "A hammer that returns and boulders."), ("boss7", "Baldr", "Rings and spirals of stars."), ("boss8", "The emperor", "Bursts of spears, paired orbs and a charge.")]
WINS = [(f"win{k + 1}", n) for k, n in enumerate(("The dungeons", "The burning village", "The coven woods", "The stave church", "The frozen fjord", "The siege camp", "The sanctuary", "The citadel"))]
THEMES = ["Chains, throat singing and a chant in D phrygian.", "Horns of alarm over galloping drums.", "A crooked waltz of the witches, twelve rows a turn.", "Organ and tolling bells in G minor.", "Drops of ice in B minor, and a growl below.", "A march of hammers and horns in A minor.", "A music box in F lydian, too sweet.", "The horns of the crown in C minor over great drums."]
FALLS = [("fall", "A life is lost", "He is struck, kneels, bends and is a heap of cloth; his soul leaves and another one comes."), ("over", "The last life is lost", "The souls he had gathered leave the body and the screen while the colours go out."), ("end", "The crown", "The emperor is dead. The wizard goes to the crown, refuses it, steps back and breaks it with shots of every kind. Forty seconds, each thing on a bar of the music.")]
SONGS = [("title", "The rite", "Title. Drums of hide, bronze horns, throat singing and chant.")] + [s for k, ((_, n), d) in enumerate(zip(WINS, THEMES)) for s in ((f"stage{k}", f"{k + 1}. {n}: stage", d), (f"boss{k}", f"{k + 1}. {n}: boss", "The theme of the stage in black metal: tremolo guitars, distorted bass, blast beats."), (f"win{k}", f"{k + 1}. {n}: triumph", "The theme on horns, as the souls of the boss are gathered."))]
SONGS.append(("end", "The crown", "The end of the game: bells and sweet voices, steps down as he refuses it, black metal as he breaks it, and then the chant of the title in C major."))
SONGS.append(("over", "The light is gone", "The end of the game. A toll and the voices of the dead in D phrygian."))
# V-002 to V-007 powers and V-013 to V-020 bosses as before; V-001 (the test level) and V-008 to V-012 (one enemy each) are retired
VID = {**{k: i + 2 for i, k in enumerate(("fire", "death", "dragon", "frost", "poison", "double"))}, **{k: i + 13 for i, (k, *_) in enumerate(BOSSES)}, **{k: i + 21 for i, (k, *_) in enumerate(MARCH)}, **{k: i + 29 for i, (k, *_) in enumerate(WINS)}, **{k: i + 37 for i, (k, *_) in enumerate(FALLS)}}
CSS = """:root{color-scheme:dark;--bg:#111;--card:#1b1b1b;--line:#333;--fg:#ddd;--dim:#999;--hi:#ff0;--acc:#0ff}
*{box-sizing:border-box;min-width:0}body{background:var(--bg);color:var(--fg);font:15px/1.45 system-ui,sans-serif;margin:0}
header{padding:1em 1.5em .4em}h1{color:var(--hi);margin:0;font-size:1.6em}.meta{color:var(--dim);font-size:13px}
nav{display:flex;gap:.3em;padding:0 1.5em;border-bottom:1px solid var(--line);flex-wrap:wrap}
nav a{padding:.55em 1em;color:var(--fg);text-decoration:none;border:1px solid transparent;border-bottom:none;border-radius:6px 6px 0 0;margin-bottom:-1px}
nav a.on{background:var(--card);border-color:var(--line);color:var(--hi)}nav a span{color:var(--dim);font-size:12px;margin-left:.3em}
main{padding:1.2em 1.5em}section{display:none}section.on{display:block}
.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,400px),1fr));gap:1em}.g.w{grid-template-columns:minmax(0,1100px)}
.g.two{grid-template-columns:repeat(auto-fit,minmax(min(100%,520px),1fr))}
.card{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:.7em}.card p{margin:.3em 0;color:#bbb}
.ref{font:bold 16px monospace;color:var(--hi)}.pic{position:relative;margin-top:.5em}.pic img{display:block;width:100%;image-rendering:pixelated;background:#000}
.pic i{position:absolute;inset:0;pointer-events:none}
.g8 .pic i{background-image:linear-gradient(#0ff5 1px,transparent 1px),linear-gradient(90deg,#0ff5 1px,transparent 1px);background-size:calc(100%/var(--c)) calc(100%/var(--r))}
.g16 .pic i{background-image:linear-gradient(#f5f9 1px,transparent 1px),linear-gradient(90deg,#f5f9 1px,transparent 1px);background-size:calc(200%/var(--c)) calc(200%/var(--r))}
.bar{margin:0 0 1em;display:flex;gap:.4em;flex-wrap:wrap;align-items:center}button,.btn{background:#234;color:#fff;border:1px solid #456;border-radius:5px;padding:.6em 1em;font:inherit;cursor:pointer;text-decoration:none;display:inline-block}
button[aria-pressed=true]{background:#063;border-color:#2a6}iframe{width:100%;height:82vh;border:1px solid var(--line);background:#000}a:focus-visible,button:focus-visible{outline:2px solid var(--acc)}
audio{width:100%}@media(max-width:600px){header,main{padding-inline:16px}nav{padding-inline:16px}}"""
JS = """{const T=[...document.querySelectorAll('nav a')],show=()=>{let id=location.hash.slice(1);if(!T.some(a=>a.hash==='#'+id))id='march';
T.forEach(a=>a.classList.toggle('on',a.hash==='#'+id));document.querySelectorAll('main>section').forEach(s=>{const on=s.id===id;s.classList.toggle('on',on);
s.querySelectorAll('iframe[data-src]').forEach(f=>{if(on&&!f.src)f.src=f.dataset.src;else if(!on&&f.id==='emu')f.removeAttribute('src')})})};
addEventListener('hashchange',show);show();
document.querySelectorAll('[data-g]').forEach(b=>b.onclick=()=>{document.body.classList.remove('g8','g16');if(b.dataset.g)document.body.classList.add(b.dataset.g);
document.querySelectorAll('[data-g]').forEach(x=>x.setAttribute('aria-pressed',x.dataset.g===b.dataset.g))});
document.querySelectorAll('[data-f]').forEach(b=>b.onclick=()=>{const f=document.getElementById('emu');f.dataset.src=f.src='play.html?f=files/'+b.dataset.f+'.sna';
document.querySelectorAll('[data-f]').forEach(x=>x.setAttribute('aria-pressed',x===b))});}"""
BAR = "<div class='bar'>Grid: " + "".join(f"<button data-g='{g}' aria-pressed='{str(not g).lower()}'>{n}</button>" for g, n in (("", "None"), ("g8", "8×8 colour"), ("g16", "16×16 tiles"))) + "</div>"
def card(ref, title, desc, f, c=0, r=0):
    over = f"<i style='--c:{c};--r:{r}'></i>" if c else ""
    return f"<div class='card'><span class='ref'>{ref}</span> {e(title)}<p>{e(desc)}</p><div class='pic'><img src='{f}' alt='{e(title)}' loading='lazy'>{over}</div></div>"
def page(local):
    s = lambda t, grid=False: "".join(card(k["ref"], k["title"], k["desc"], k["file"], k["w"] // 8 if grid else 0, k["h"] // 8 if grid else 0) for k in sk if k["tab"] == t)
    vids = lambda L: BAR + "<div class='g'>" + "".join(card(f"V-{VID[k]:03d}", t, d, f"files/v_{k}.png", 32, 24) for k, t, d in L) + "</div>"
    songs = "".join(f"<div class='card'><span class='ref'>M-{i + 1:03d}</span> {e(t)}<p>{e(d)}</p><audio controls loop preload='none' src='files/{k}.wav'></audio></div>" for i, (k, t, d) in enumerate(SONGS))
    tabs = [("stages", "Sketches", 8, BAR + f"<div class='g'>{s('stages', True)}</div>"), ("march", "In play", 8, vids(MARCH)), ("powers", "Powers", 6, vids(POWERS)), ("bosses", "Bosses", 8, vids(BOSSES)),
            ("loading", "Loading and title", 2, "<div class='g w'>" + card("L-001", "Loading screen", "The wizard before a red moon, a braid of roots round it and the letters of the logo in an arc. A legal Spectrum screen: 6,912 bytes.", "files/loading.png") + card("L-002", "Title screen", "What the game shows once it has loaded: the same drawing, the keys and the best score.", "files/title.png") + "</div>"), ("wins", "Triumph", 11, "<h2>The end of the game</h2>" + vids(FALLS[2:])[:-6] + card("L-004", "The page of the end", "Vargmark is without an emperor.", "files/ending.png") + card("L-005", "The dawn", "The last picture, after the end: the wizard on the crag against the sun, with the music of the final scene.", "files/dawn.png") + "</div><h2>The end of each stage</h2>" + vids([(k, f"{i + 1}. {n}", "The boss gives up forty souls, the wizard raises his staff and walks away.") for i, (k, n) in enumerate(WINS)])), ("falls", "Death", 3, vids(FALLS[:2]) + "<div class='g w'>" + card("L-003", "The page of the defeat", "The wizard on the ground, and the emperor with his soul in his hand.", "files/defeat.png") + "</div>"), ("music", "Soundtrack", len(SONGS), f"<div class='g'>{songs}</div>"),
            ("sprites", "Sprites", 6, f"<div class='g w'>{s('sprites')}</div>"), ("grid", "Grid", 1, f"<div class='g w'>{s('grid')}</div>")]
    if os.path.exists(os.path.join(G, "files/end_a.png")):                    # drafts to choose from: gone when their pictures are
        draft = [("A", "Against the sun", "The wizard on the crag, black against a huge sun; cape and hair in the wind turn red out of it.", "end_a"), ("B", "The rite", "From behind, arms raised, the staff in one hand and the crown in the other; ruins at both sides.", "end_b"),
                 ("C", "The gaze", "His face, very near, hair and beard in the wind, and the sun that rises before him.", "end_c"), ("NOW", "The one in the game", "For comparison.", "dawn")]
        tabs.insert(0, ("proposals", "Proposals", 3, "<h2>The last picture: choose one</h2><div class='g two'>" + "".join(card(f"P-{r}", t, d, f"files/{f}.png") for r, t, d, f in draft) + "</div>"))
    if os.path.exists(os.path.join(G, "files/promo.png")):
        tabs.append(("promo", "Promo", 2, "<div class='g w'>" + card("A-001", "The advertisement", "Animated PNG, 768 x 432, 38 seconds, silent: the tape loads, the eight stages, the six powers and the eight lords.", "files/promo.png")
                     + "<div class='card'><span class='ref'>A-002</span> The trailer<p>89 seconds with the music of the game. The cuts fall on its bars.</p><video controls preload='metadata' poster='files/promo_poster.png' src='files/promo.mp4' style='width:100%'></video>" + ("<p><a class='btn' href='files/promo.mp4' target='_blank'>Open the video</a> <a class='btn' href='files/promo.mp4' download='seidr-trailer.mp4'>Download (MP4, 1080p, 15 MB)</a></p>" if local else "") + "</div></div>"))
    if local:
        tabs.append(("try", "Play", "", "<div class='bar'><a class='btn' href='files/seidr.tap' download>Tape (.tap)</a></div><p class='meta'>Press the play button to start, with sound. Any key leaves the loading screen, and 1 or 2 begins, easy or normal. Move: Q, A, O, P. Fire: Space. Powers: 1 to 6. The light fades: gather the souls of the fallen. Emulator: JSSpeccy 3 (GPL-3.0).</p><iframe id='emu' title='Emulator' data-src='play.html?f=files/game.sna'></iframe>"))
    tabs.append(("design", "Design document", "", "<iframe title='Design document' data-src='design.html'></iframe>"))
    nav = "".join(f"<a href='#{i}'>{n}{f'<span>{k}</span>' if k else ''}</a>" for i, n, k, _ in tabs)
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Seiðr: gallery</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><style>{CSS}</style></head><body><header><h1>Seiðr: gallery</h1>
<div class="meta">ZX Spectrum 128K. Every item has a reference, such as B-003 or V-001, to ask for changes.</div></header>
<nav>{nav}</nav><main>{"".join(f"<section id='{i}'>{b}</section>" for i, _, _, b in tabs)}</main><script>{JS}</script></body></html>"""
open(os.path.join(G, "index.html"), "w").write(page(True)); open(os.path.join(G, "publish.html"), "w").write(page(False))
open(os.path.join(G, "play.html"), "w").write("""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Try it</title><script src="emu/jsspeccy/jsspeccy.js"></script>
<style>body{background:#111;margin:0;padding:.8em}</style></head><body><div id="j"></div><script>
const f=(new URLSearchParams(location.search).get('f')||'').replace(/[^A-Za-z0-9._/-]/g,'');
if(f)JSSpeccy(document.getElementById('j'),{machine:128,openUrl:f,zoom:Math.max(1,Math.min(3,Math.floor(Math.min(innerWidth/320,(innerHeight-60)/290)))),autoStart:false});   // browsers keep the sound off unless a click starts it
</script></body></html>""")
