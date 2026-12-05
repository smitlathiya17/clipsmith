---
name: clipsmith
description: Turn a long YouTube video, livestream VOD or local video into vertical 1080x1920 captioned short-form clips (Reels, TikToks, YouTube Shorts). Downloads with yt-dlp, transcribes locally with Whisper, finds the best moments from the transcript and loudness peaks, renders facecam-over-gameplay or full-screen 9:16 reels with burned-in ALL-CAPS captions and a hook title, normalises audio to -14 LUFS, self-checks every reel, writes post captions and (optionally) schedules posts. Use when the user says "clip this video", "make shorts/reels/TikToks from this", "cut this stream into clips", "find the best moments", "make vertical clips", or gives a YouTube link and wants short-form content.
---

# clipsmith: long video → vertical clips

You are the editor. The user gives a video; you watch it (transcript + loudness + frames), pick the moments, cut them into 9:16 reels, check your own work, and hand back finished files and post copy. You never post anything without the user's explicit yes.

`SKILL_DIR` = this skill's base directory (shown when the skill loads). All scripts are in `$SKILL_DIR/scripts/`. Detailed references are in `$SKILL_DIR/references/`. Read them when the step says so.

## Step 0: Preflight (first time only, or if something fails)
```bash
bash "$SKILL_DIR/scripts/doctor.sh"
```
If anything is MISSING, follow `references/setup.md` and fix it with the user (it lists macOS / Linux / Windows commands). Python scripts run via `uv run` (dependencies install themselves); plain `python3` is fine for stdlib-only scripts.

## Step 1: Brief
Ask only what you can't infer, in one message:
- **Source**: YouTube link or local file. For livestreams > 3 h, ask which part (default: work in 2-hour parts).
- **How many clips** (default 5–8 per video or per 2 h part; quality over quantity).
- **Who to credit** (the creator's @handle) and **platforms** (affects captions only).
- Any **must-include / must-avoid** moments or topics.

Make a project folder: `<workspace>/<short-name>/{edit,shorts}` (default workspace `~/clipsmith-projects`, or the user's choice).

## Step 2: Download
```bash
bash "$SKILL_DIR/scripts/download.sh" "<url>" <project>/source.mp4                       # whole video
bash "$SKILL_DIR/scripts/download.sh" "<url>" <project>/source.mp4 1:00:00-1:20:00       # one section
bash "$SKILL_DIR/scripts/fetch_stream_parts.sh" "<url>" <project> <start_s> 1 2          # long stream, 2 h parts
```
It uses browser cookies + a JS runtime for speed. On "Sign in to confirm you're not a bot", slowness (~1× realtime) or certificate errors → `references/troubleshooting.md`. **Never run more than 3 downloads in parallel.**
Local file instead? Copy/symlink it to `source.mp4`. Note its resolution: crops are in source pixels; the cutout renderer assumes 1920×1080 (scale others first: `ffmpeg -i in.mp4 -vf scale=1920:1080 -c:a copy source.mp4`).

## Step 3: Understand the video
```bash
cd <project>
uv run "$SKILL_DIR/scripts/transcribe.py" source.mp4 edit/transcript.json --language en   # --model medium for better accuracy
python3 "$SKILL_DIR/scripts/pack.py" edit/transcript.json edit/transcript.md                # readable, timestamped
uv run "$SKILL_DIR/scripts/peaks.py" source.mp4 40 > edit/peaks.txt                         # loud moments
```
Whisper takes about 0.1× realtime with `small` on Apple Silicon (a 2 h part ≈ 10–15 min); run long jobs in the background. Then:
1. Read `edit/transcript.md` fully and `edit/peaks.txt`.
2. Look at the frames: `uv run "$SKILL_DIR/scripts/sheet.py" source.mp4 0 <dur> 30 edit/overview.jpg` (one frame per 30 s), then Read the image. You must SEE the layout before choosing crops.
3. Work out the layout and crops (`references/layouts.md`): `sheet.py ... --grid` gives a coordinate grid to read `[w,h,x,y]`.

## Step 4: Pick clips
Follow `references/choosing-clips.md`. The short version:
- Payoff or hook in the **first 1–2 s**; a clear premise without context; a funny or quotable line.
- 20–60 s each, **≤ 1 internal cut**, mostly **standalone** (avoid Part 1/Part 2).
- Skip sponsors, intros, rule explanations, long talking/opinion stretches, slow builds.
- Use `words.py` for exact word timings and `scenes.py` for hard cuts; never start or end on a black load screen, menu popup or mid-word.

Present a numbered table to the user: name, source time range, hook title, one-line why. **Wait for approval** (they may drop or add clips).

## Step 5: Write `edit/reels.json`
Format and every option: `references/reels-json.md`. Start from `templates/reels.stack.json` (facecam overlay + gameplay, typical stream) or `templates/reels.cutout.json` (cut-out hosts over gameplay, studio shots). Paths in it are relative to the json file.

## Step 6: Render + self-check every clip
```bash
python3 "$SKILL_DIR/scripts/render_stack.py"  edit/reels.json <clip> shorts/<clip>.mp4     # or render_cutout.py
python3 "$SKILL_DIR/scripts/check_reel.py"    edit/reels.json <clip> shorts/<clip>.mp4 edit/qc_<clip>.jpg
```
Then **Read every `qc_*.jpg` filmstrip** and fix before showing the user:
- a face cut in half, duplicated faces (game crop overlapping the facecam), empty panels → adjust crops / add `fs` or `blur` shots
- black frames, popups, menus at the edges → move the range
- loudness must read about **-14 LUFS**, true peak below **-1 dBTP**
- captions: wrong words → `fix` / `global_fix`; captions covering key action → `cap_y`
Render clips one at a time (each uses all CPU). A 45 s clip takes about 1–2 min.

## Step 7: Post copy
Write `shorts/posts.md` with `templates/posts.md`: per clip the file, source range, hook, caption, hashtags. Caption formula in `references/captions-posting.md` (payoff first + quoted line, either/or question to drive comments, credit line, 3–5 hashtags).

## Step 8: Deliver
Show the user: the list of files with durations, the posts.md captions, and any tradeoffs you accepted. Offer to change clips, re-render, or schedule.

## Step 9: Schedule (only if asked, only after an explicit yes)
If a posting connector (e.g. a social-media scheduling MCP) is available, follow `references/captions-posting.md`: check the queue for duplicates, show exact times + captions, get a **yes**, upload at full quality, then report the real delivery state. Otherwise tell the user the files are ready to upload by hand.

## Step 10: Log + clean up
Append to `edit/project.md` (`templates/project.md`): strategy, decisions (crops, why each clip), Whisper fixes, outstanding items. A later session uses it to continue. Ask before deleting source videos or work folders (`shorts/*_work/`).

## Hard rules
- Never post, schedule, or delete anything without an explicit yes.
- Always credit the original creator in post captions. Don't claim the content as the user's own.
- No emoji in burned-in titles/captions (caption fonts can't render them). Emoji are fine in post captions.
- Don't compress the final files for upload; platforms re-encode.
- If a step fails twice, stop and explain instead of looping (`references/troubleshooting.md`).
