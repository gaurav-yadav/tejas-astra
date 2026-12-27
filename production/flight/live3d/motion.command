#!/bin/zsh
# Build a synchronized four-camera review from real Blender frames.
set -eu
cd "${0:A:h}/../../.."
src=.research/phase4/film
dest=production/evidence/mac-live-04
for camera in trailing canopy main bay; do
  for i in {000..192}; do
    test -s "$src/$camera-frame$i.jpg" || { echo "Missing $camera frame $i" >&2; exit 1; }
  done
done
ffmpeg -hide_banner -loglevel error -n \
  -framerate 24 -i "$src/trailing-frame%03d.jpg" \
  -framerate 24 -i "$src/canopy-frame%03d.jpg" \
  -framerate 24 -i "$src/main-frame%03d.jpg" \
  -framerate 24 -i "$src/bay-frame%03d.jpg" \
  -filter_complex '[0:v][1:v][2:v][3:v]xstack=inputs=4:layout=0_0|640_0|0_360|640_360,format=yuv420p' \
  -an -c:v libx264 -crf 16 -movflags +faststart "$dest/motion.mp4"
