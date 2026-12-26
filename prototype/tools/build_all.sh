#!/bin/sh
# Every scene: the march, one for each enemy and one for each boss.
set -e
b() { ./tools/build.sh "$@" | grep -iv "sprite bytes\|free" || true; }
b k1 crowd 384 6 & b k2 garmr 640 3 & wait
i=0
for s in infantry archer mage horse catapult; do b $s $s 420 3 & done; wait
for s in "garmr 640" "starkadr 860" "julebukk 480" "gullveig 100"; do b ${s% *} $s 3 & done; wait
for s in "jormungandr 400" "volundr 640" "baldr 130" "emperor 20"; do b ${s% *} $s 3 & done; wait
ls build/*/engine.sna | wc -l
