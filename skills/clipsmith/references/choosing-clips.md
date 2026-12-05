# Choosing clips

Learned from a real clips account (≈ 50 reels, MrBeast Gaming + IShowSpeed GTA 6 / CoD content, Instagram + TikTok).

## What performed
- **Crime / chaos with the payoff in the first 1–2 s**, plus a funny quoted line. Best reels: a jewelry robbery (1.9k IG views) and a burger mugging (2.5k TikTok views) on a new account.
- A **simple premise** you get with zero context ("he stole grandma's scooter", "NPCs robbed the same bank").
- Big creators' **edited videos** (e.g. MrBeast Gaming) beat raw livestream moments: tighter, already funny, clearer audio.
- Reactions where the face *is* the moment (screaming, laughing): keep the facecam big.

## What flopped
- Opinion / talking-head stretches, slow builds, "wait for it" clips.
- **Multi-part series** ("Part 1/2"): part 2 gets a fraction of the views. At most one pair per batch, ideally none.
- Repeating a theme that already flopped.
- Hashtags made no measurable difference. Keep 3–5 relevant ones.

## How to find candidates
1. `peaks.txt`: sustained loudness jumps (yelling, explosions, crowd). Each is a pointer, not a clip; read the transcript around it.
2. `transcript.md`: scan for exclamations, laughter, money amounts, "no way", "bro", quotable one-liners, setups with a payoff within 30 s.
3. `sheet.py` across the candidate: confirm something visual happens (chase, crash, robbery, reveal).

## Shaping a clip
- **Start** at the latest point that still makes sense, ideally on the action or the line. If the setup is long, open with the payoff line as the hook title instead.
- **End** right after the payoff or the reaction to it. Don't trail off.
- 20–60 s. Longer only if it truly holds.
- ≤ 1 internal cut (two `ranges`). Use it to skip a walk, loading or dead air. Put cuts in pauses (`words.py`) or on scene cuts (`scenes.py`).
- **Hook title** (first 2 s, ALL CAPS, ≤ 5 words, no emoji): the premise or the quote. Ex: `STEALING GRANDMA'S SCOOTER`, `"SHE LET ME USE HER BIKE!"`, `THEY ELIMINATED MRBEAST`.
- Watch the edges: black load screens, menus, weapon wheels, sponsor overlays, stream alerts, fades to black.

## Per batch
5–8 clips per source (or per 2 h of stream). Mostly standalone. Name files `NN_short_slug` (`03_world_slowest_cops`). Present the list for approval before rendering.
