#!/usr/bin/env bash
# Download a YouTube video (or a time section of it) as 1080p mp4.
# Usage: download.sh <url> <out.mp4> [START-END]      e.g. download.sh https://youtu.be/ID source.mp4
#                                                         download.sh https://youtu.be/ID part01.mp4 0:30:00-2:30:00
# Uses the browser's YouTube cookies + a JS runtime for the signature challenge (much faster, fewer bot blocks).
# Override with CLIPSMITH_BROWSER=firefox|safari|edge|brave|none and CLIPSMITH_JS=node|deno|bun.
set -euo pipefail
URL="$1"; OUT="$2"; SEC="${3:-}"
BROWSER="${CLIPSMITH_BROWSER:-chrome}"; JS="${CLIPSMITH_JS:-node}"
OPTS=(-f "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/bv*[height<=1080]+ba/b" --merge-output-format mp4 --no-playlist)
command -v "$JS" >/dev/null && OPTS+=(--js-runtimes "$JS" --remote-components ejs:github)
[[ "$BROWSER" != none ]] && OPTS+=(--cookies-from-browser "$BROWSER")
[[ -n "$SEC" ]] && OPTS+=(--download-sections "*$SEC")
[[ -f /etc/ssl/cert.pem && -z "${SSL_CERT_FILE:-}" ]] && export SSL_CERT_FILE=/etc/ssl/cert.pem   # static ffmpeg builds on macOS
yt-dlp "${OPTS[@]}" -o "$OUT" "$URL"
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate:format=duration -of default=nw=1 "$OUT"
