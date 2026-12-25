#!/bin/sh
# Makes voice lines the same loudness, a little above the music.  Use: tools/voice.sh in.wav [more.wav]
# Each result goes to assets/voice/<same name>.mp3
for f in "$@"; do
  n=$(basename "${f%.*}")
  ev="acompressor=threshold=-22dB:ratio=3:attack=4:release=90"
  l=$(ffmpeg -hide_banner -i "$f" -af "$ev,apad=whole_dur=3,ebur128" -f null - 2>&1 | awk '/ I:/{v=$2} END{print -15.5-v}')
  ffmpeg -v error -y -i "$f" -af "$ev,volume=${l}dB,alimiter=limit=0.63:level=0" -ac 1 -ar 44100 -b:a 128k "$(dirname "$0")/../assets/voice/$n.mp3"
done
