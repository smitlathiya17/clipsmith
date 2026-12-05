# Layouts & crops

Output is always 1080×1920. A crop is `[w, h, x, y]` in **source pixels** (top-left origin). Read coordinates off `sheet.py <video> t t 1 grid.jpg --grid`.

## Which renderer?

| Source looks like | Renderer | Template |
|---|---|---|
| Streamer: a **rectangular facecam overlay** in a corner + full-screen gameplay | `render_stack.py` | `templates/reels.stack.json` |
| YouTube edit: **cut-out hosts** (no box, or a coloured box) bottom-left over gameplay, plus studio/IRL shots | `render_cutout.py` | `templates/reels.cutout.json` |
| No facecam at all (pure gameplay, IRL, podcast single cam) | `render_cutout.py` with every stretch as an `fs` shot (set the clip's whole range as one `fs` shot) or `blur` | `reels.cutout.json` |

## render_stack.py
- `stack` (default): top 1080×640 = `face` crop, bottom 1080×1280 = `game` crop.
- `flip`: top 1080×640 = `game_top`, bottom 1080×1280 = `face_big`. For IRL moments / big reactions where the face matters more.
- window `fs`: one 9:16 crop full screen (`crop` with w:h ≈ 9:16, e.g. `[608,1080,x,0]`).
- Aspect: the face crop should be ≈ 1080:640 (1.69:1), the game crop ≈ 1080:1280 (0.84:1), or the image stretches. Ex: face `[380,225,5,471]`, game `[785,930,470,70]`.
- The game crop must **not include the facecam overlay**, or the face shows twice.

## render_cutout.py
- `stack` (default): top 760 px = `face` crop (≈ 1.42:1), bottom = 1006×1080 gameplay column starting at `game_x` (`game_x2` pans smoothly across the shot).
- `fs`: 608×1080 full-height 9:16 crop at `x` (pan with `x2`). Use it for studio shots, zoomed facecam, or when the facecam disappears.
- `blur`: blurred zoomed background + the full 16:9 frame centred. Use it when the important thing is wide (scoreboards, maps, two people far apart).
- `counter`: `[x,y,w,h]` of an on-screen element (money counter, timer) to re-pin top-right of the game panel. `null` if none.
- Cut-out hosts change width (1 host vs 2–3 hosts): per-clip `face` override, and `game_x` right of the widest host.
- When the facecam box comes and goes, find the switch times with `scenes.py` and frames (whip-blurs are often the real switch, not the detected cut). Add `fs` shots for those stretches.

## Placement
- Hook title: centre, `title_y` (stack ≈ 820, cutout ≈ 930), first 2 s.
- Captions: on the seam between panels (stack y=640) or `cap_y` (cutout default 1260). In `fs` windows they move low automatically (≈ 1420–1480). Override per clip / shot with `cap_y` when they cover the action or an on-screen banner.

## Common tradeoffs (say them to the user)
- Action crosses the facecam region → choose: cut part of the action, or show half a face for a moment. Or use `fs`/`blur` for that stretch.
- Source opens without a facecam for a second → `fs` shot for those frames.
