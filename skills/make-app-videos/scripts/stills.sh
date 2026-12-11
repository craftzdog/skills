#!/bin/zsh
# Renders stills of a talk overlay, lays each over the matching frame of a 1080p preview of the
# cut, and tiles them three wide into one sheet.
# usage: stills.sh <composition> <preview.mp4> <work-dir> <sheet.jpg> <second> [<second> ...]
# Run from the root of the Remotion project. Set PORT when a render is already using 3927.
set -e
composition=${1:?}
preview=${2:?}
work=${3:?}
sheet=${4:?}
shift 4
port=${PORT:-3927}
fps=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$preview")

inputs=()
for second in "$@"; do
  frame=$(python3 -I -c "from fractions import Fraction; print(round($second * Fraction('$fps')))")
  npx remotion still "$composition" "$work/overlay-$second.png" \
    --frame="$frame" --port="$port" >/dev/null
  ffmpeg -v error -y -ss "$second" -i "$preview" -i "$work/overlay-$second.png" \
    -filter_complex "[0:v][1:v]overlay,scale=960:-1" -frames:v 1 "$work/still-$second.jpg"
  inputs+=(-i "$work/still-$second.jpg")
done

count=${#}
rows=$(( (count + 2) / 3 ))
ffmpeg -v error -y "${inputs[@]}" \
  -filter_complex "concat=n=${count}:v=1:a=0,tile=3x${rows}" -frames:v 1 "$sheet"
echo "$sheet"
