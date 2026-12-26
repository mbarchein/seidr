#!/bin/sh
# build12.sh NAME ROWS LIGHT ISR_T SCENE CAM0 HUD NSPR -> build/NAME/engine.sna
set -e
D=build/$1; mkdir -p $D
python3 tools/art12.py $D $2 $5 $7
case $5 in boss) B=71;; goat) B=66;; child) B=70;; *) B=0;; esac
sjasmplus --nologo --msg=war -I$D -DWROWS=$2 -DLIGHT=$3 -DISR_T=$4 -DBOSSCOL=$B -DCAM0=$6 -DNSPR=$8 \
  -DSNAFILE=\"$D/engine.sna\" --sym=$D/engine.sym src/engine12.asm
