#!/usr/bin/env bash
# Check that every tool clipsmith needs is installed. Prints OK / MISSING with a fix for each.
ok=1
chk() { if command -v "$1" >/dev/null 2>&1; then echo "OK       $1  ($("$1" $2 2>&1 | head -1))"; else echo "MISSING  $1  -> $3"; ok=0; fi; }
chk ffmpeg  -version "macOS: brew install ffmpeg | Linux: apt install ffmpeg | Windows: winget install Gyan.FFmpeg"
chk ffprobe -version "comes with ffmpeg"
chk uv      --version "curl -LsSf https://astral.sh/uv/install.sh | sh   (Windows: winget install astral-sh.uv)"
chk yt-dlp  --version "uv tool install yt-dlp"
chk python3 --version "install Python 3.10+"
chk node    --version "optional but recommended (YouTube JS challenge): https://nodejs.org  or set CLIPSMITH_JS=deno"
if command -v ffmpeg >/dev/null; then
  for f in ass loudnorm; do ffmpeg -hide_banner -filters 2>/dev/null | grep -qE "^ [^ ]+ $f " && echo "OK       ffmpeg filter: $f" || { echo "MISSING  ffmpeg filter: $f -> use a full ffmpeg build (with libass)"; ok=0; }; done
fi
(( ok )) && echo "All good." || echo "Fix the MISSING items, then run again."
