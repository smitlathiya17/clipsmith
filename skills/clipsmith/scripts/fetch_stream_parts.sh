#!/usr/bin/env bash
# Download a long livestream in 2-hour parts, each as six 20-minute sections (3 in parallel), joined losslessly.
# Usage: fetch_stream_parts.sh <url> <project_dir> <first_part_start_s> <N> [N...]
#   part N covers  first_part_start_s + (N-1)*7200  ..  +7200      -> <project_dir>/partNN/partNN.mp4
# Never run more than 3 downloads at once: 6 parallel requests triggered a YouTube bot block.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
URL="$1"; DIR="$2"; START="$3"; shift 3
hms() { printf "%d:%02d:%02d" $(($1/3600)) $(($1%3600/60)) $(($1%60)); }
for N in "$@"; do
  P=$(printf "part%02d" "$N"); D="$DIR/$P"; mkdir -p "$D/pieces" "$D/edit" "$D/shorts"
  [[ -f "$D/$P.mp4" ]] && { echo "$P exists"; continue; }
  base=$((START + (N-1)*7200))
  dl() { local i=$1 s=$((base+1200*$1)); local e=$((s+1200))
         for try in 1 2 3; do
           "$HERE/download.sh" "$URL" "$D/pieces/p$i.mp4" "$(hms $s)-$(hms $e)" > "$D/pieces/p$i.log" 2>&1 && return 0; sleep 30
         done; return 1; }
  for i in 0 1 2; do dl $i & sleep 5; done; wait
  for i in 3 4 5; do dl $i & sleep 5; done; wait
  ok=1; for i in 0 1 2 3 4 5; do [[ -f "$D/pieces/p$i.mp4" ]] || ok=0; done
  (( ok )) || { echo "$P: missing pieces (see $D/pieces/*.log)"; continue; }
  printf "file 'p%d.mp4'\n" 0 1 2 3 4 5 > "$D/pieces/list.txt"
  ffmpeg -nostdin -v error -f concat -safe 0 -i "$D/pieces/list.txt" -c copy -movflags +faststart "$D/$P.tmp.mp4" && mv "$D/$P.tmp.mp4" "$D/$P.mp4"
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$D/$P.mp4"); echo "$P done: ${dur}s"
  [[ ${dur%.*} -ge 7190 ]] && rm -rf "$D/pieces"
done
