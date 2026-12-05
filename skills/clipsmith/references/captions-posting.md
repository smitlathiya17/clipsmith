# Post captions & scheduling

## Caption formula
```
[What happens, payoff first + 1 emoji] ["the funniest quoted line"]

[Either/or question that invites a comment] 👇

🎥 <Creator name> (@handle)

#Topic #Game #Creator #Format #specific
```
Example:
```
He robbed a jewelry store with $3 and a dream 💎 "Bro, the cops are SLOW"

Would you have run or stayed? 👇

🎥 MrBeast Gaming (@mrbeast)

#GTA6 #GTAVI #MrBeast #GTA6Gameplay #heist
```
- First line ≤ 125 characters (what shows before "more").
- Always credit the creator.
- 3–5 hashtags. Hashtags don't drive reach much; relevance matters more than count.
- Series clips (avoid if possible): pinned comment "Part 2 is on my profile 👆" and post part 2 within 24 h.

## posts.md (one section per clip)
```
## 03_world_slowest_cops.mp4: STANDALONE
- Source: 12:04.2 – 12:49.8
- Hook: WORLD'S SLOWEST COPS
- Caption: ...
- Hashtags: ...
```

## Scheduling
Only when the user asks, and only after they say yes to the exact captions and times.
1. If a social posting connector/MCP is available, list connected accounts and the existing queue first. **Check for duplicates** (same clip or same theme already queued or recently posted).
2. Propose times. A good default is 2–3 posts a day, ≥ 3–6 h apart, alternating sources/themes, same minute each slot so the user can recognise them.
3. Show the table (clip, local time, platforms, caption) and wait for **yes**.
4. Upload the files **as rendered** (full quality). Large uploads: use chunked/multipart upload sessions if the connector offers them, and retry failed parts.
5. Create the posts, save the returned post/media IDs in `shorts/schedule.json`.
6. "Created" ≠ "published": report the real status after the slot time.
7. Media libraries often have storage caps. Delete media of already-published posts when space runs out (ask first).

No connector? Give the user the files + posts.md for manual upload. Instagram: Reel, cover = a frame with the hook. TikTok: post directly, add the caption, and link the original video if the platform allows.
