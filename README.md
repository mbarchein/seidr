# Seiðr

A new game for the ZX Spectrum 128K, inspired by *Commando*: a renegade wizard
flees the emperor of Vargmark through eight stages of vertical scroll.

Play it at https://mbarchein.itch.io/seidr, or watch the
[trailer](https://www.youtube.com/watch?v=Thgc_ZCcoZ8).

The eight stages can be played from the title to the end, each with its own map,
enemies and boss. `tools/design.py` writes the design document.

    prototype/src     Z80 source (sjasmplus)
    prototype/tools   art, music, tape and tests (Python)
    tools             gallery, sketches and design document
    tools/promo       advertisement and trailer: record.py, then build.sh; the text for YouTube
    gallery           web page, served at http://localhost:8081
    site              web page of the game: build.py writes site/public

`make` lists how to build the page and serve it.

See `prototype/README.md` to build the game. `gallery/emu` holds JSSpeccy 3 (GPL-3.0).
