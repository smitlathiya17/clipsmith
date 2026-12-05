# Setup

Required: **ffmpeg + ffprobe** (with libass and loudnorm), **uv**, **yt-dlp**, **python3**. Recommended: **node** (or deno) for YouTube's JS challenge.
Check: `bash scripts/doctor.sh`

## macOS
```bash
# Homebrew route
brew install ffmpeg uv node
uv tool install yt-dlp

# No-Homebrew route (everything in ~/.local)
curl -LsSf https://astral.sh/uv/install.sh | sh          # uv -> ~/.local/bin
uv tool install yt-dlp
# ffmpeg: download a static arm64/x86_64 build (e.g. evermeet.cx or martin-riedl.de), put ffmpeg + ffprobe in ~/.local/bin
# node: download the LTS tarball from nodejs.org, extract to ~/.local/opt/node, symlink bin/node into ~/.local/bin
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
echo 'export SSL_CERT_FILE=/etc/ssl/cert.pem' >> ~/.zshrc   # static ffmpeg builds need this, or section downloads fail: "certificate verify failed"
```

## Linux (Debian/Ubuntu)
```bash
sudo apt install ffmpeg nodejs fonts-dejavu
curl -LsSf https://astral.sh/uv/install.sh | sh
uv tool install yt-dlp
```
Helvetica isn't installed on Linux. Set `"font": "DejaVu Sans"` (or install a bold sans such as Montserrat) in reels.json.

## Windows
```powershell
winget install Gyan.FFmpeg astral-sh.uv OpenJS.NodeJS.LTS
uv tool install yt-dlp
```
Run the `.sh` scripts in Git Bash or WSL. Set `"font": "Arial"` in reels.json.

## Whisper
`scripts/transcribe.py` installs faster-whisper itself through uv the first time (about 200 MB, plus the model download: small ≈ 500 MB, medium ≈ 1.5 GB, large-v3 ≈ 3 GB). It's pinned to Python < 3.14 because the onnxruntime/ctranslate2 wheels lag the newest Python. uv downloads a matching interpreter automatically.

Model choice: `small` is the default (fast, good for gaming chatter). Use `medium` or `large-v3` for accents, music-heavy audio or names. Captions are fixed per word in reels.json anyway.

## Fonts
Captions are burned with libass using the `font` family from reels.json (default Helvetica, bold). It must be installed and must cover every character you burn: **no emoji**.
