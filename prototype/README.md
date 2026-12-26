# Engine test

Vertical scroll (2 px per update), double buffer (banks 5 and 7), 16 x 16
masked sprites, colour by attributes with light around the wizard. It is a
technical test for the proposals: no rules, collisions or sprite clipping.

Uses the `reliquia-dev` Docker image of indypinball. From this directory:

    docker run --rm --network none -u $(id -u):$(id -g) -e HOME=/tmp -v $PWD:/work reliquia-dev \
      sh -c './tools/build.sh A1 24 20 0 1 4000 crowd 0 768 A && python3 tools/capture.py A1 14'

- `tools/build.sh NAME COLS ROWS XOFF LIGHT ISR_T SCENE [STACKCOPY CAM0 PANEL]`
- `tools/measure_t.py NAME [counts]`: T-states an update (emulator's counter).
- `tools/measure.py NAME [counts]`: the same from interrupts; it cross-checks
  the other one (112,566 against 112,783 T for 24 x 20).
- `snapshots/*.sna`: 128K, keys QAOP. A light, B wide, C narrow; 1 crowd, 2 boss.
- `measures.txt`: results. The interrupt burns 4,000 T in place of the music.
- STACKCOPY=1 (POP/PUSH copy) was no faster than LDI: discarded.

# Second version (current)

`src/engine12.asm`, `tools/art12.py`: 12 x 16 figures in eight directions with
a walk cycle, 256 x 176 window, HUD in a 3 x 5 font. Same container:

    ./tools/build12.sh A1 22 1 4000 crowd 384 A 12 && python3 tools/capture.py A1 12
    python3 tools/measure12.py A1 0 8 16        # T-states an update
    python3 tools/test_keys.py                  # Q A O P, eight directions

`build12.sh NAME ROWS LIGHT ISR_T SCENE CAM0 HUD NSPR`; scenes: crowd, boss,
goat, child or a figure (infantry, horse...). The snapshots are of this version.
