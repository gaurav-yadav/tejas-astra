#!/bin/zsh
# Build a synchronized four-camera review from real Blender frames.
set -eu
cd "${0:A:h}/../../.."
# Read existing captures and leave the reviewed movie in Git untouched.
if (( $# > 1 )) || { (( $# == 1 )) && [[ ! "$1" =~ '^[a-zA-Z0-9_-]+$' ]]; }; then
  echo "Usage: motion.command [capture-tag]" >&2
  exit 2
fi
dest=.research/phase4
if (( $# )); then dest="$dest/$1"; fi
src="$dest/film"
if [[ ! -d "$src" || "${src:A}" != "${PWD:A}/$src" ]]; then
  echo "Expected local film frames in $src" >&2
  exit 1
fi
if [[ -e "$dest/motion.mp4" || -L "$dest/motion.mp4" ]]; then
  echo "Keep the existing clip in $dest. Use a fresh capture tag." >&2
  exit 1
fi
for camera in trailing canopy main bay; do
  for i in {000..192}; do
    frame="$src/$camera-frame$i.jpg"
    if [[ ! -f "$frame" || ! -s "$frame" || -L "$frame" ]]; then
      echo "Missing or invalid $camera frame $i" >&2
      exit 1
    fi
  done
done
ffmpeg -hide_banner -loglevel error -n \
  -framerate 24 -i "$src/trailing-frame%03d.jpg" \
  -framerate 24 -i "$src/canopy-frame%03d.jpg" \
  -framerate 24 -i "$src/main-frame%03d.jpg" \
  -framerate 24 -i "$src/bay-frame%03d.jpg" \
  -filter_complex '[0:v][1:v][2:v][3:v]xstack=inputs=4:layout=0_0|640_0|0_360|640_360,format=yuv420p' \
  -an -c:v libx264 -crf 16 -movflags +faststart "$dest/motion.mp4"
