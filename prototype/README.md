# Engine

Everything runs in the `reliquia-dev` image (sjasmplus, ZEsarUX, ZX0, Python):

    docker run --rm --network none -u $(id -u):$(id -g) -e HOME=/tmp -v $PWD:/work reliquia-dev sh -c "..."

    ./tools/build_all.sh                 # every scene -> build/NAME/engine.sna
    ./tools/build.sh k1 crowd 384 6      # NAME SCENE CAMERA ENEMIES
    python3 tools/mktape.py k1           # build/k1/seidr.tap (--best packs tighter, slowly)

Tests, against the emulator (independent of each other, they can run at once):

    python3 tools/test_rules.py powers|tiles|guards
    python3 tools/test_attacks.py [SCENE...]
    python3 tools/test_memory.py k1 6 30
    python3 tools/test_music.py k1 stage
    python3 tools/test_keys.py
    python3 tools/test_tape.py k1
    python3 tools/measure.py k1 6        # frames an update

`python3 tools/music.py wav OUT.wav stage` renders a song without the emulator.

Memory: bank 5 screen, map, tiles, code that runs seldom and music; bank 2 engine
and the background ring; banks 0, 1, 3, 4, 6 graphics; bank 7 second screen and
graphics above it. `src/engine.asm` describes the objects and the shots.
