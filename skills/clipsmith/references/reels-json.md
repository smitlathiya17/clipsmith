# reels.json reference

One file per project (or per stream part). All times are **seconds in `source`**. Relative paths are resolved from the json file's folder.

## Top level
| key | used by | meaning |
|---|---|---|
| `source` | both | video file |
| `transcript` | both | `transcribe.py` output |
| `fps` | both | output fps as a string, match the source (`"60"`, `"30"`) |
| `font` | both | caption font family (default `Helvetica`; Linux `DejaVu Sans`, Windows `Arial`) |
| `global_fix` | both | `{"mishear": "REPLACEMENT"}` applied to every word (case-insensitive in cutout, exact in stack) |
| `face`, `game` | stack | default crops `[w,h,x,y]` for stack layout |
| `face_big`, `game_top` | stack | crops for flip layout |
| `face`, `game_x` | cutout | face crop and gameplay column x |
| `counter` | cutout | `[x,y,w,h]` overlay box or `null` |
| `cap_y` | cutout | default caption y (1260) |
| `stream_offset_s` | notes only | where this file starts in the full stream, for writing timestamps in posts.md |

## Per clip (`clips.<name>`)
| key | meaning |
|---|---|
| `title` | hook title, ALL CAPS, `\\N` = line break, no emoji |
| `ranges` | `[[start, end], ...]`: 1 range = no cut, 2 = one internal cut |
| `fix` | `{"<word start, 2 decimals>": "REPLACEMENT"}`; `""` deletes the word. Get keys from `words.py`. A key that matches no word stops the render (on purpose). |
| `face`, `game`, `game_x`, `layout` | per-clip overrides of the defaults |
| `title_y`, `cap_y` | text positions |
| `windows` (stack) | `[{"a":s,"b":e,"mode":"fs","crop":[w,h,x,y]}]` or `{"mode":"flip"\|"stack", "face":..,"game":..}` for that stretch |
| `shots` (cutout) | `[{"a":s,"b":e,"mode":"fs","x":656,"x2":700}]`, `{"mode":"blur"}`, `{"mode":"stack","game_x":..,"cap_y":..}` |

## Example (stack)
```json
{
  "source": "../part01.mp4", "transcript": "transcript.json", "fps": "60",
  "face": [380,225,5,471], "game": [785,930,470,70],
  "face_big": [190,225,100,471], "game_top": [1350,800,450,120],
  "global_fix": {"gt86": "GTA 6", "core": "CAR"},
  "clips": {
    "01_scooter_heist": {
      "title": "STEALING GRANDMA'S SCOOTER",
      "ranges": [[4014.9, 4069.95]],
      "windows": [{"a": 4050.0, "b": 4054.5, "mode": "flip"}],
      "fix": {"4021.36": "GTA 6", "4040.10": ""}
    }
  }
}
```

## Example (cutout)
```json
{
  "source": "../source.mp4", "transcript": "transcript.json", "fps": "60",
  "face": [480,338,30,330], "game_x": 560, "counter": null,
  "clips": {
    "04_eliminated_mrbeast": {
      "title": "THEY ELIMINATED\\NMRBEAST",
      "ranges": [[705.3, 748.9]],
      "shots": [{"a": 705.3, "b": 707.28, "mode": "fs", "x": 656},
                {"a": 735.43, "b": 742.18, "mode": "blur"}]
    }
  }
}
```

## What the renderers do
Per range: extract with the layout filter graph, 30 ms audio fades, libx264 CRF 18 → concat (stream copy) → burn ASS hook title + captions (captions = transcript words in range, after fixes; numbers like "$3" ",000" glued; phrases broken at punctuation/pauses ≥ 0.3 s; 2–4 words per chunk; ≥ 0.35 s on screen) → two-pass loudnorm to -14 LUFS / -1.5 dBTP, AAC 192k 48 kHz, faststart. Work files go in `shorts/<clip>_work/` (`cues.txt` lists every caption with times).
