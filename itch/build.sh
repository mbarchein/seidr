#!/bin/sh
# Writes itch/build: html5 (the browser version), tape (tape and manual), cover.png and shots
set -eu
cd "$(dirname "$0")"; P=../site/public
rm -rf build; mkdir -p build/html5 build/tape build/shots
cp -r index.html $P/game.sna $P/jsspeccy build/html5/
convert "$P/img/loading.png[0]" build/html5/loading.png
convert build/html5/loading.png -filter point -resize 200% -background black -gravity center -extent 630x500 build/cover.png
n=1; for s in title stage1-still boss1-still stage3-still stage5-still; do
  convert "$P/img/$s.png[0]" -filter point -resize 400% "build/shots/$n-$s.png"; n=$((n + 1)); done
cp $P/seidr.tap build/tape/
sed "s/@REL@/$(cat ../prototype/VERSION)/" manual.html > build/manual.html; cp build/html5/loading.png build/; google-chrome --headless --disable-gpu --no-pdf-header-footer --print-to-pdf=build/tape/manual.pdf "file://$PWD/build/manual.html" 2>/dev/null
rm build/manual.html build/loading.png
