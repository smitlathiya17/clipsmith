# Troubleshooting

| Symptom | Fix |
|---|---|
| yt-dlp downloads at ~1× realtime | The JS challenge isn't solved. Install node (or deno) and keep `--js-runtimes node --remote-components ejs:github` (download.sh adds it when node exists). `uv tool upgrade yt-dlp`. |
| "Sign in to confirm you're not a bot" | Use browser cookies: be logged in to YouTube in that browser; `CLIPSMITH_BROWSER=firefox` etc. Lower parallelism (max 3). Wait 15–30 min if blocked. |
| `certificate verify failed` during section download | `export SSL_CERT_FILE=/etc/ssl/cert.pem` (static ffmpeg builds on macOS). download.sh sets it if unset. |
| Cookies can't be read (macOS keychain prompt / Chrome locked) | Close Chrome or allow the keychain prompt, or try `CLIPSMITH_BROWSER=safari`/`firefox`, or `none` for public videos. |
| `transcribe.py`: "No solution found… onnxruntime… cp315" | The newest Python has no wheels yet. The script pins `<3.14`. Keep that pin; `uv python install 3.12` if uv can't fetch one. |
| faster-whisper decode errors (PyAV) | transcribe.py decodes with ffmpeg already. Make sure ffmpeg is on PATH. |
| Transcription slow | `--model small`, close other apps, or transcribe only the needed section (download a section). Long jobs: run in background. |
| `fix keys match no word` | The key must equal a word's start rounded to 2 decimals; copy it from `words.py` output. |
| Captions show boxes / missing glyphs | Font lacks the characters (emoji!). Remove emoji or set `font` to an installed family. |
| `No such filter: 'ass'` / `loudnorm` | ffmpeg built without libass. Install a full build (brew ffmpeg, apt ffmpeg, gyan.dev full). |
| Render killed / out of memory | Render one clip at a time; fewer `windows`/`shots`; close other apps. |
| Faces duplicated in the game panel | Game crop overlaps the facecam. Move `game`/`game_x` right of it. |
| Stretched / squashed panels | Crop aspect doesn't match the panel (see layouts.md). |
| Black frames at start/end | Source load screen or fade. Move the range by 0.5–2 s; check with check_reel.py. |
| Loudness far from -14 | Very quiet source or long silence. Loudnorm caps gain; trim silence, or accept and tell the user. |
| peaks.txt empty | Run peaks.py by hand on the file (it silently wrote nothing once inside a batch script). |
