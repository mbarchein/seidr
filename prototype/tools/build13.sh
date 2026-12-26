#!/bin/sh
# build13.sh NAME SCENE CAM0 NSPR [ISR_T] -> build/NAME/engine.sna
# SCENE: crowd, a figure (infantry, archer, mage, horse, catapult) or a boss
# (garmr starkadr julebukk gullveig jormungandr volundr baldr emperor).
set -e
D=build/$1; mkdir -p $D
python3 tools/art12.py $D 22 $2 A
sjasmplus --nologo --msg=war -I$D -DWROWS=22 -DISR_T=${5:-4000} -DCAM0=$3 -DNSPR=$4 \
  -DSNAFILE=\"$D/engine.sna\" --sym=$D/engine.sym src/engine13.asm
