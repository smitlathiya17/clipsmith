# clipsmith

**Turn long videos into vertical, captioned clips: Claude does the watching, picking, cutting and captioning.**

A [Claude Code](https://claude.com/claude-code) plugin. Give Claude a YouTube link (a gaming video, a 24-hour livestream, a podcast) and it hands back finished 1080×1920 Reels / TikToks / Shorts plus ready-to-paste post captions.

```
YouTube link ─▶ download ─▶ transcribe (local Whisper) ─▶ find moments (transcript + loudness peaks + frames)
            ─▶ you approve the clip list ─▶ render 9:16 ─▶ self-check every reel ─▶ captions ─▶ (optional) schedule
```

## What you get
- **Facecam-over-gameplay** stacked layout, plus full-screen 9:16 and blurred-background shots, switched per moment
- **Burned-in captions**: ALL CAPS, 2–4 words at a time, word-timed from Whisper, with per-word fixes
- **Hook title** in the first 2 seconds
- **Loudness normalised** to -14 LUFS / -1.5 dBTP (what IG/TikTok/YouTube expect)
- **Self-check** filmstrip at every cut and layout switch, black-frame and loudness report
- **posts.md** with caption, hook, hashtags and credit for every clip
- Free and local: no paid APIs. Whisper runs on your machine.

Built from a real clips account: ~50 reels cut from MrBeast Gaming and IShowSpeed videos, with the lessons on what performs baked into the skill.

## Install

**1. Tools** (ffmpeg with libass, uv, yt-dlp, node):

| OS | Command |
|---|---|
| macOS | `brew install ffmpeg uv node && uv tool install yt-dlp` |
| Ubuntu/Debian | `sudo apt install ffmpeg nodejs fonts-dejavu && curl -LsSf https://astral.sh/uv/install.sh \| sh && uv tool install yt-dlp` |
| Windows | `winget install Gyan.FFmpeg astral-sh.uv OpenJS.NodeJS.LTS` then `uv tool install yt-dlp` (use Git Bash or WSL) |

No-Homebrew macOS setup and details: [skills/clipsmith/references/setup.md](skills/clipsmith/references/setup.md)

**2. Plugin**, inside Claude Code:
```
/plugin marketplace add smitlathiya17/clipsmith
/plugin install clipsmith@clipsmith
```
Restart Claude Code if asked.

**Or as a plain skill** (no plugin system):
```bash
git clone https://github.com/smitlathiya17/clipsmith ~/clipsmith
ln -s ~/clipsmith/skills/clipsmith ~/.claude/skills/clipsmith
```

## Use
```
/clipsmith:clip https://youtu.be/VIDEO_ID 6 clips, credit @creator
```
or just say: *"Make 6 TikToks from https://youtu.be/VIDEO_ID"*

Claude will check your tools, ask anything missing, download, transcribe, show you a clip list to approve, render, check each reel, and give you the files plus `posts.md`. It never posts anything without your yes. If you have a social-scheduling MCP connected, it can schedule the posts for you.

Files end up in `~/clipsmith-projects/<name>/shorts/`.

## Repo layout
```
.claude-plugin/        plugin.json + marketplace.json
commands/clip.md       /clipsmith:clip
skills/clipsmith/
  SKILL.md             the workflow Claude follows
  scripts/             doctor.sh, download.sh, fetch_stream_parts.sh, transcribe.py, pack.py,
                       peaks.py, sheet.py, scenes.py, words.py, render_stack.py, render_cutout.py, check_reel.py
  references/          setup, choosing-clips, layouts, reels-json, captions-posting, troubleshooting
  templates/           reels.stack.json, reels.cutout.json, posts.md, project.md
```

## Use the scripts without Claude
```bash
S=skills/clipsmith/scripts
bash $S/download.sh "https://youtu.be/ID" proj/source.mp4
uv run $S/transcribe.py proj/source.mp4 proj/edit/transcript.json --language en
python3 $S/pack.py proj/edit/transcript.json proj/edit/transcript.md
uv run $S/peaks.py proj/source.mp4 40
cp skills/clipsmith/templates/reels.cutout.json proj/edit/reels.json   # edit ranges, crops, titles
python3 $S/render_cutout.py proj/edit/reels.json 01_example proj/shorts/01_example.mp4
python3 $S/check_reel.py   proj/edit/reels.json 01_example proj/shorts/01_example.mp4 proj/edit/qc.jpg
```
Config format: [references/reels-json.md](skills/clipsmith/references/reels-json.md)

## Be fair to creators
Clip only content you have the right to use (your own, licensed, or where the creator allows clipping), always credit the creator, and follow each platform's rules.

## License
MIT
