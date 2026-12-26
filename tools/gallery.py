#!/usr/bin/env python3
"""Builds gallery/index.html (served at :8081) and gallery/publish.html, the
same page without the emulator. Every item keeps a fixed reference."""
import html, json, os
G = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "gallery")
sk = json.load(open(os.path.join(G, "sketches.json"))); e = html.escape
# fixed references; B-012 and B-013 (the old narrow windows) are retired
REF = {"files/troops.png": 9, "files/bosses.png": 10, "files/grid.png": 11, "files/roses.png": 14, "files/tiles.png": 15, **{f"files/stage{n}.png": n for n in range(1, 9)}}
for s in sk: s["ref"] = f"B-{REF[s['file']]:03d}"
MARCH = [("march", "The march", "Eight-way movement, solid terrain, guards behind parapets, traps and food.")]
POWERS = [("fire", "1. Ring of fire", "Eight flames leave the wizard and burn every shot in the air."), ("death", "2. Sudden death", "Kills every trooper in view; a boss loses a large part of its life."), ("dragon", "3. Dragon", "Flies over the field and burns every row it crosses."),
          ("frost", "4. Frost", "Troops, guards and bosses stand still for about five seconds."), ("poison", "5. Poison cloud", "Stays two tiles ahead and kills whoever remains inside."), ("double", "6. Double", "Mirrors the wizard, fires with him and draws half of the attacks.")]
FOES = [("infantry", "Lancer", "Rushes at the wizard or throws the spear."), ("archer", "Archer", "Straight arrow, the fastest shot."), ("mage", "Rival mage", "An orb that turns after the wizard."), ("horse", "Rider", "Long gallop and a spinning axe."), ("catapult", "Catapult", "A boulder over the troops; a mark shows where it will fall.")]
BOSSES = [("garmr", "Garmr", "Fan of three flames and a charge."), ("starkadr", "Starkaðr", "Rings of axes and bursts of spears."), ("julebukk", "Julebukk", "Charges, then two orbs that close in from both sides."), ("gullveig", "Gullveig", "Rain and spiral of fire."),
          ("jormungandr", "Jörmungandr", "Fan of five and a wall of venom with one gap."), ("volundr", "Völundr", "A hammer that returns and boulders."), ("baldr", "Baldr", "Rings and spirals of stars."), ("emperor", "The emperor", "Bursts of spears, paired orbs and a charge.")]
SONGS = [("title", "The rite", "Drums of hide, bronze horns, throat singing and chant."), ("stage", "The march", "The rite again, which breaks into blast beats and tremolo guitars, then a slow doom passage with the choir."), ("boss", "The boss", "Black metal from the first bar; the choir enters over the half-time section.")]
VID = {k: i + 1 for i, (k, *_) in enumerate(MARCH + POWERS + FOES + BOSSES)}
CSS = """:root{color-scheme:dark;--bg:#111;--card:#1b1b1b;--line:#333;--fg:#ddd;--dim:#999;--hi:#ff0;--acc:#0ff}
*{box-sizing:border-box;min-width:0}body{background:var(--bg);color:var(--fg);font:15px/1.45 system-ui,sans-serif;margin:0}
header{padding:1em 1.5em .4em}h1{color:var(--hi);margin:0;font-size:1.6em}.meta{color:var(--dim);font-size:13px}
nav{display:flex;gap:.3em;padding:0 1.5em;border-bottom:1px solid var(--line);flex-wrap:wrap}
nav a{padding:.55em 1em;color:var(--fg);text-decoration:none;border:1px solid transparent;border-bottom:none;border-radius:6px 6px 0 0;margin-bottom:-1px}
nav a.on{background:var(--card);border-color:var(--line);color:var(--hi)}nav a span{color:var(--dim);font-size:12px;margin-left:.3em}
main{padding:1.2em 1.5em}section{display:none}section.on{display:block}
.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,400px),1fr));gap:1em}.g.w{grid-template-columns:minmax(0,1100px)}
.card{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:.7em}.card p{margin:.3em 0;color:#bbb}
.ref{font:bold 16px monospace;color:var(--hi)}.pic{position:relative;margin-top:.5em}.pic img{display:block;width:100%;image-rendering:pixelated;background:#000}
.pic i{position:absolute;inset:0;pointer-events:none}
.g8 .pic i{background-image:linear-gradient(#0ff5 1px,transparent 1px),linear-gradient(90deg,#0ff5 1px,transparent 1px);background-size:calc(100%/var(--c)) calc(100%/var(--r))}
.g16 .pic i{background-image:linear-gradient(#f5f9 1px,transparent 1px),linear-gradient(90deg,#f5f9 1px,transparent 1px);background-size:calc(200%/var(--c)) calc(200%/var(--r))}
.bar{margin:0 0 1em;display:flex;gap:.4em;flex-wrap:wrap;align-items:center}button,.btn{background:#234;color:#fff;border:1px solid #456;border-radius:5px;padding:.6em 1em;font:inherit;cursor:pointer;text-decoration:none;display:inline-block}
button[aria-pressed=true]{background:#063;border-color:#2a6}iframe{width:100%;height:82vh;border:1px solid var(--line);background:#000}a:focus-visible,button:focus-visible{outline:2px solid var(--acc)}
audio{width:100%}@media(max-width:600px){header,main{padding-inline:16px}nav{padding-inline:16px}}"""
JS = """{const T=[...document.querySelectorAll('nav a')],show=()=>{let id=location.hash.slice(1);if(!T.some(a=>a.hash==='#'+id))id='stages';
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
    tabs = [("stages", "Stages", 8, BAR + f"<div class='g'>{s('stages', True)}</div>"), ("march", "In play", 1, vids(MARCH)), ("powers", "Powers", 6, vids(POWERS)), ("foes", "Enemies", 5, vids(FOES)), ("bosses", "Bosses", 8, vids(BOSSES)),
            ("loading", "Loading screen", 1, "<div class='g w'>" + card("L-001", "Loading screen", "The logo grows from the roots of a dead tree. A legal Spectrum screen: 6,912 bytes.", "files/loading.png") + "</div>"), ("music", "Soundtrack", 3, f"<div class='g'>{songs}</div>"),
            ("sprites", "Sprites", 4, f"<div class='g w'>{s('sprites')}</div>"), ("grid", "Grid", 1, f"<div class='g w'>{s('grid')}</div>")]
    if local:
        b = "".join(f"<button data-f='{k}' aria-pressed='{str(k == 'march').lower()}'>{e(t)}</button>" for k, t, _ in MARCH + BOSSES)
        tabs.append(("try", "Try it", "", f"<div class='bar'>{b}<a class='btn' href='files/seidr.tap' download>Tape (.tap)</a></div><p class='meta'>Move: Q, A, O, P. Fire: Space. Powers: 1 to 6. Until a key moves the wizard he plays alone. Engine test: life and bosses start again when they run out. Emulator: JSSpeccy 3 (GPL-3.0).</p><iframe id='emu' title='Emulator' data-src='play.html?f=files/march.sna'></iframe>"))
    tabs.append(("design", "Design document", "", "<iframe title='Design document' data-src='design.html'></iframe>"))
    nav = "".join(f"<a href='#{i}'>{n}{f'<span>{k}</span>' if k else ''}</a>" for i, n, k, _ in tabs)
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Seiðr: gallery</title>
<meta name="claude:search" content="Gallery of Seiðr, a new ZX Spectrum 128K game about a renegade wizard: playfields of eight stages, recordings of the engine with its enemies, bosses and six powers, loading screen, soundtrack, sprites and design document. Dark page with tabs.">
<meta name="viewport" content="width=device-width,initial-scale=1"><style>{CSS}</style></head><body><header><h1>Seiðr: gallery</h1>
<div class="meta">ZX Spectrum 128K. Every item has a reference, such as B-003 or V-001, to ask for changes.</div></header>
<nav>{nav}</nav><main>{"".join(f"<section id='{i}'>{b}</section>" for i, _, _, b in tabs)}</main><script>{JS}</script></body></html>"""
open(os.path.join(G, "index.html"), "w").write(page(True)); open(os.path.join(G, "publish.html"), "w").write(page(False))
open(os.path.join(G, "play.html"), "w").write("""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Try it</title><script src="emu/jsspeccy/jsspeccy.js"></script>
<style>body{background:#111;margin:0;padding:.8em}</style></head><body><div id="j"></div><script>
const f=(new URLSearchParams(location.search).get('f')||'').replace(/[^A-Za-z0-9._/-]/g,'');
if(f)JSSpeccy(document.getElementById('j'),{machine:128,openUrl:f,zoom:Math.max(1,Math.min(3,Math.floor(Math.min(innerWidth/320,(innerHeight-60)/290)))),autoStart:true});
</script></body></html>""")
