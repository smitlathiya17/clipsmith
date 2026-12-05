# clipsmith (repo instructions for Claude)

This repo is a Claude Code plugin. The whole workflow lives in `skills/clipsmith/SKILL.md`. When a user in this repo asks to clip / cut / make shorts from a video, read that file and follow it, with `SKILL_DIR=skills/clipsmith`.

Layout:
- `skills/clipsmith/scripts/`: download, transcribe, analyse, render, check (run `doctor.sh` first)
- `skills/clipsmith/references/`: setup, choosing clips, layouts, reels.json format, captions/posting, troubleshooting
- `skills/clipsmith/templates/`: starting reels.json files, posts.md, project.md
- `commands/clip.md`: the `/clipsmith:clip` slash command
- `.claude-plugin/`: plugin + marketplace manifests

When changing a script, keep it runnable standalone (stdlib, or PEP 723 deps via `uv run`) and update the matching reference doc.
