#!/bin/sh
# build.sh NAME COLS ROWS XOFF LIGHT ISR_T SCENE [STACKCOPY CAM0 PANEL] -> build/NAME/engine.sna
set -e
D=build/$1; mkdir -p $D
python3 tools/art.py $D $2 $3 $7 ${10:-none} $4
case $7 in boss) B=71;; goat) B=66;; child) B=70;; *) B=0;; esac
sjasmplus --nologo -DBOSSCOL=$B --msg=war -I$D -DWCOLS=$2 -DWROWS=$3 -DXOFF=$4 -DLIGHT=$5 -DISR_T=$6 -DSTACKCOPY=${8:-0} -DCAM0=${9:-0} -DSNAFILE=\"$D/engine.sna\" --sym=$D/engine.sym src/engine.asm
