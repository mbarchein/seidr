# Seiðr

A new game for the ZX Spectrum 128K, inspired by *Commando*: a renegade wizard
flees the emperor of Norway through eight stages of vertical scroll.

This is an engine test: movement, terrain, enemies, bosses, powers, music and
tape loading work; the game around them (lives, title, eight maps) does not
exist yet. `tools/design.py` writes the design document.

    prototype/src     Z80 source (sjasmplus)
    prototype/tools   art, music, tape and tests (Python)
    tools             gallery, sketches and design document
    gallery           web page, served at http://localhost:8081

See `prototype/README.md` to build. `gallery/emu` holds JSSpeccy 3 (GPL-3.0).
