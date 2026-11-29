#!/usr/bin/env bash
# 120프레임 렌더링 후 흰 배경에 합성해 5초 mp4로 만든다.  사용법: ./render.sh [작업폴더] [blender-python]
set -euo pipefail
OUT=${1:-frames}; PY=${2:-python}
HERE=$(cd "$(dirname "$0")" && pwd)
"$PY" "$HERE/honey_scene.py" "$OUT" --res 720 --samples 32 --frames 1-120
ffmpeg -v error -y -framerate 24 -i "$OUT/f%04d.png" -f lavfi -i color=white:s=720x1280:r=24 \
  -filter_complex "[1][0]overlay=shortest=1,format=yuv420p" -c:v libx264 -crf 16 -preset slow \
  -movflags +faststart "$HERE/honey_on_stone_5s.mp4"
