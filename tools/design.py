#!/usr/bin/env python3
"""Writes gallery/design.html, the design document of the game."""
import os
G = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "gallery")
CSS = """:root{color-scheme:dark;--bg:#050406;--ink:#ece8f0;--dim:#a9a2b3;--mag:#e85be8;--cya:#4fdede;--yel:#e9e04a;--line:#352c3d}
*{box-sizing:border-box;min-width:0}html{scroll-padding-top:20px}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 "Alegreya Sans",system-ui,sans-serif;overflow-x:clip}
.band{padding:clamp(28px,4vw,60px) max(5vw,16px)}.band>*{max-width:1240px;margin-inline:auto}
.v{background:#1d0c26}.r{background:#2a0710}
h1,h2,h3{font-family:"Grenze Gotisch",Georgia,serif;font-weight:600;line-height:1.05;margin:0 auto .5em}
h1{font-size:clamp(38px,6vw,52px)}h2{font-size:38px}h3{font-size:27px}p{max-width:70ch;margin:0 0 .8em}
img{display:block;width:100%;image-rendering:pixelated;background:#000}
.two{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:clamp(20px,4vw,56px);align-items:center}
.three{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:28px}
figure{margin:0}figcaption{color:var(--dim);font-size:15px;padding-top:8px}
ul{padding-left:1.1em;margin:0}li{margin-bottom:.35em}
table{width:100%;border-collapse:collapse}th,td{text-align:left;vertical-align:top;padding:9px 14px 9px 0;border-bottom:1px solid var(--line)}th{color:var(--dim);font-weight:700}
td:first-child{font-weight:700}a{color:var(--cya)}code{font-size:.9em;overflow-wrap:anywhere}
.bar{display:grid;grid-template-columns:190px minmax(0,1fr);gap:4px 16px;align-items:center;margin-bottom:12px}
.t{position:relative;background:#120c17;height:30px}.t i{display:block;height:100%;background:var(--mag)}.t b{position:absolute;left:10px;top:2px;color:#fff;text-shadow:0 0 4px #000}
.t s{position:absolute;top:0;bottom:0;width:2px;background:var(--yel)}
@media(max-width:760px){.two,.three{grid-template-columns:minmax(0,1fr)}.bar{grid-template-columns:minmax(0,1fr)}}
@media(max-width:600px){.stack thead{display:none}.stack tr{display:grid;padding-block:10px;border-bottom:1px solid var(--line)}.stack td{display:block;border:0;padding:2px 0}}"""
def table(head, rows): return "<table class='stack'><thead><tr>" + "".join(f"<th>{h}</th>" for h in head) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table>"
def fig(f, c): return f"<figure><img src='files/{f}.png' alt='{c}'><figcaption>{c}</figcaption></figure>"
def bar(n, v): return f"<div>{n}</div><div class='t'><i style='width:{v / 4 * 100:.1f}%'></i><b>{v:.2f}</b><s style='left:75%'></s></div>"
def band(title, body, cls=""): return f"<section class='band {cls}'><h2>{title}</h2>{body}</section>"
def ul(*items): return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"
P = "<p style='margin-top:1em'>"
BODY = f"<section class='band v'><div class='two'>{fig('loading', 'Loading screen')}<div><h1>Seiðr</h1><p>A renegade wizard flees the emperor of Norway through eight stages of vertical scroll. The light around the wizard fades with time and is fed with the souls of the fallen.</p><p>Platform: ZX Spectrum 128K. Language: English.</p></div></div></section>"
BODY += band("Controls", table(("Key", "Action"), [("Q, A, O, P", "Movement in eight directions"), ("Space", "Fire in the direction faced"), ("1 to 6", "Invoke a power, if a charge remains")]))
BODY += band("Terrain", f"<div class='two'>{fig('v_march', 'Engine running, test level')}<div>" + ul(
    "<b>Solid:</b> trees, graves, water, walls, parapets and stakes stop the wizard and the troops. Trees and walls also stop shots.",
    "<b>Parapets:</b> a lancer, an archer or a rival mage crouches behind each one, rises, shoots and crouches again. A crouched guard cannot be wounded.",
    "<b>Spikes:</b> wound whoever steps on them.", "<b>Dart plate:</b> two arrows, one from each side. Works once.", "<b>Snare:</b> a slight wound and about one second without movement. Works once.",
    "<b>Food:</b> the horn of mead restores 8 points of 37 and the apple of Idunn 16.") + P + "The map generator verifies that a route free of traps exists from the start to the end of the level.</p></div></div>", "v")
BODY += band("Powers", table(("Key", "Power", "Effect"), [("1", "Ring of fire", "Eight flames outwards; burns the shots in the air"), ("2", "Sudden death", "Kills every trooper in view; heavy damage to a boss"), ("3", "Dragon", "Crosses the field and burns every row it flies over"),
    ("4", "Frost", "Stops troops, guards and bosses for about five seconds"), ("5", "Poison cloud", "Remains two tiles ahead for about four seconds and kills whoever stays inside"), ("6", "Double", "A mirrored wizard that fires and draws half of the attacks, for about seven seconds")]) + P + "Each rune found adds one charge, up to nine.</p>")
BODY += band("Enemies", table(("Enemy", "Size", "Attack"), [("Lancer", "12×16", "Sporadic rush or thrown spear"), ("Archer", "12×16", "Fast arrow"), ("Rival mage", "12×16", "Slow orb that turns after the wizard"), ("Rider", "16×24", "Long gallop and spinning axe"), ("Catapult", "20×20", "Boulder over the troops, with a mark where it will fall")])
    + P + "Every enemy turns red for a moment before the attack. All shots are aimed at the wizard, or at the double.</p>", "r")
BODY += band("Stages and bosses", table(("Stage", "Setting", "Boss", "Attacks"), [("1", "Fortress dungeons", "Garmr", "Fan of three flames; charge"), ("2", "Burning village", "Starkaðr", "Ring of eight axes; burst of spears"), ("3", "Coven woods", "Julebukk, the he-goat", "Charge; two orbs from both sides"),
    ("4", "Stave church", "Gullveig", "Rain of fire; spiral of fire"), ("5", "Frozen fjord", "Jörmungandr", "Fan of five; wall of venom with one gap"), ("6", "Siege camp", "Völundr", "Returning hammer; boulders"), ("7", "Sanctuary of light", "Baldr, the child", "Ring of stars; spiral of stars"), ("8", "Imperial citadel", "The emperor", "Burst of spears; paired orbs; charge")])
    + f"<div class='three' style='margin-top:28px'>{fig('v_julebukk', 'Julebukk')}{fig('v_baldr', 'Baldr')}{fig('v_jormungandr', 'Jörmungandr')}</div>")
BODY += band("Soundtrack", table(("Piece", "Use", "Content"), [("The rite", "Title", "Frame drums, bronze horns, throat singing and chant"), ("The march", "Stages", "The rite, a black metal section with blast beats and tremolo guitars, and a slow passage with choir"), ("The boss", "Bosses", "Black metal from the first bar, with choir in the half-time section")])
    + P + "The hardware envelope of the AY chip produces the throat singing and the distorted bass. All three pieces are original.</p>", "v")
BODY += band("Measured performance", "<p>Frames of 1/50 s for each update of the screen. The yellow line marks the target: three frames, 16.7 updates a second.</p>" + "<div class='bar'>" + "".join(bar(*x) for x in (("Demo mode", 3.01), ("Continuous scroll", 2.99), ("No scroll", 2.96), ("Dragon", 2.94), ("Boss fight", 3.01))) + "</div>"
    + "<p>Playfield of 256×176 px with six enemies and up to eight shots, music included. The boss fight has the boss, two troopers and up to eleven shots. Measured on the ZEsarUX 13.0 emulator, with a margin of error of about two per cent; no test on real hardware has been carried out.</p><p>The 1985 <i>Commando</i> by Elite updates every four to five frames, measured on the same emulator.</p>")
BODY += band("Memory", "<p>The graphics of the wizard, five enemies, one boss, all shots and the dragon occupy 80 KB in six banks. Compressed with ZX0, the complete test occupies 43 KB of tape, about five minutes of loading.</p><p>The eight stages do not fit in memory at once. One load for each group of stages is proposed.</p>", "v")
BODY += band("References", table(("Game", "Element adopted"), [("Commando (Elite, 1985)", "Short range of fire; eight-way movement"), ("Druid (Firebird, 1986)", "Counter beside the icon of each spell"), ("Who Dares Wins II (Alligata, 1986)", "Scenery that channels the advance"), ("Into the Eagle’s Nest (Pandora, 1987)", "One ink a cell on black")]))
BODY += band("Pending work", ul("Light that fades and is fed with souls: the bar is drawn, the rule is not implemented.", "Lives, end of game, title screen and passage between stages.", "Maps and graphics of the eight stages; the test uses one map.", "Sound effects.", "Balance of damage, charges and attack rates.", "Test on real hardware."), "r")
open(os.path.join(G, "design.html"), "w").write(f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Seiðr: design document</title>
<meta name="claude:search" content="Design document of Seiðr, a ZX Spectrum 128K game: a renegade wizard flees the emperor of Norway through eight vertical stages. Controls, terrain, powers, enemies, bosses, soundtrack, performance, memory and pending work. Black page with Spectrum colours.">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya+Sans:wght@400;700&family=Grenze+Gotisch:wght@600&display=swap">
<style>{CSS}</style></head><body>{BODY}</body></html>""")
