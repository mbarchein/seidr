#!/bin/sh
# build.sh [--best]: build/game/game.sna, the game; and engine.sna, for the tests: no title, straight into STAGE.
set -e
D=build/game; mkdir -p $D; Q=--quick; [ "$1" = --best ] && Q=
python3 tools/game.py $D $Q
python3 tools/music.py asm $D/songs.inc stage boss title
sjasmplus --nologo --msg=war -I$D -Isrc -DQUICK=0 -DSNAFILE=\"$D/game.sna\" --sym=$D/game.sym src/engine.asm >/dev/null
sjasmplus --nologo --msg=war -I$D -Isrc -DQUICK=1 -DSNAFILE=\"$D/engine.sna\" --sym=$D/engine.sym src/engine.asm
