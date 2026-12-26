#!/bin/sh
# build.sh CLIPS OUT: promo.png, promo.mkv (lossless, small) and promo.mp4 (1920 x 1080, for YouTube). ffmpeg from a container.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); CLIPS=$1; OUT=$(cd "$2" && pwd)
ff() { docker run --rm -i --network none -u "$(id -u):$(id -g)" -e HOME=/tmp -v "$OUT:/o" --entrypoint ffmpeg linuxserver/ffmpeg:latest -hide_banner -loglevel error -y "$@"; }
python3 "$HERE/trailer.py" apng "$CLIPS" "$OUT/promo.png" &
python3 "$HERE/trailer.py" audio "$OUT/promo.wav"
python3 "$HERE/trailer.py" video "$CLIPS" | ff -f rawvideo -pix_fmt gbrp -s 384x216 -r 50 -i - -i /o/promo.wav -c:v ffv1 -c:a flac /o/promo.mkv
gain=$(docker run --rm --network none -v "$OUT:/o" --entrypoint ffmpeg linuxserver/ffmpeg:latest -hide_banner -nostats -i /o/promo.wav -af ebur128 -f null - 2>&1 | awk '/Summary/ {s = 1} s && /I:/ {print -14 - $2; exit}')
ff -nostdin -i /o/promo.wav -af "volume=${gain}dB,aresample=48000:resampler=soxr,alimiter=limit=0.84:level=0" -ac 2 -c:a aac -b:a 320k /o/promo.m4a       # -14 LUFS, what YouTube plays at
ff -nostdin -i /o/promo.mkv -i /o/promo.m4a -map 0:v -map 1:a -vf "scale=1920:1080:flags=neighbor:out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -crf 18 -g 100 -bf 2 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -movflags +faststart /o/promo.mp4
wait
