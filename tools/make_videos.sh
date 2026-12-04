#!/usr/bin/env bash
# 무빙 포스터 영상 3개를 다시 만든다. 사용: bash tools/make_videos.sh [float|rush|wave ...]  (인자가 없으면 셋 다)
# 결과: 사이트용 영상(float.mp4 등, 저장소 맨 위)과 고화질 원본(tools/out/*_poster_1190x1684.mp4)
set -e
cd "$(dirname "$0")"
kinds=${@:-float rush wave}
mkdir -p out
for k in $kinds; do
  rm -rf "out/frames_$k"
  if [ "$k" = float ]; then
    python3 render_float.py "out/frames_$k" --fg layers/float_fg.png --part 0/2 & python3 render_float.py "out/frames_$k" --fg layers/float_fg.png --part 1/2; wait
  else
    python3 render_rw.py "$k" "out/frames_$k" --fg "layers/${k}_fg.png" --part 0/2 & python3 render_rw.py "$k" "out/frames_$k" --fg "layers/${k}_fg.png" --part 1/2; wait
  fi
  ffmpeg -loglevel error -y -framerate 30 -i "out/frames_$k/f%04d.png" -c:v libx264 -pix_fmt yuv420p -crf 24 -preset veryfast -movflags +faststart -an "out/${k}_poster_1190x1684.mp4"
  ffmpeg -loglevel error -y -framerate 30 -i "out/frames_$k/f%04d.png" -c:v libx264 -pix_fmt yuv420p -crf 30 -preset veryfast -movflags +faststart -an "../$k.mp4"
  echo "done: $k"
done
