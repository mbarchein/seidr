# The game

Everything runs in the `reliquia-dev` image (sjasmplus, ZEsarUX, ZX0, Python):

    docker run --rm --network none -u $(id -u):$(id -g) -e HOME=/tmp -v $PWD:/work reliquia-dev sh -c "..."

    ./tools/build.sh                     # build/game/game.sna, and engine.sna for the tests
    python3 tools/mktape.py              # build/game/seidr.tap (--best packs tighter, slowly)

Tests, against the emulator (independent of each other, they can run at once):

    python3 tools/test_rules.py powers|tiles|guards
    python3 tools/test_flow.py start|deaths|souls|stages [FIRST LAST]
    python3 tools/test_attacks.py [ENEMY or BOSS...]
    python3 tools/test_memory.py STAGE [SECONDS] [arena]   # 0 to 7
    python3 tools/test_music.py title|stageK|bossK|winK [fire]   # K 0 to 7
    python3 tools/test_keys.py
    python3 tools/test_tape.py
    python3 tools/measure.py STAGE       # frames an update
    python3 tools/profile.py STAGE       # T-states of the fight; hot.py STAGE [march] tells where they go
    python3 tools/bot.py STAGE PART      # an automatic player, to balance the difficulty

`tools/stages.py` holds the eight stages: tiles, maps, guards, enemies, difficulty.
`tools/game.py` packs everything. `tools/capture.py` records the gallery.
`python3 tools/music.py wav OUT.wav stage0` renders a song without the emulator.

Memory: bank 5 screen, data of the stage, code that runs seldom, music; bank 2
engine and background ring; banks 0, 1, 3, 4, 6 graphics; bank 7 second screen and
graphics above it. The stages, bosses and tunes, packed, fill what is left of the banks;
bank 4 also holds `src/front.asm`: title, stage pages, ends, start of a stage.
`src/engine.asm` describes the objects and the shots.
