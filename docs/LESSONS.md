# Lessons
Each one cost us a fix. Read before you start; add new ones on top. **Caught by** says what stops it from happening again.

## Story and script
| Lesson | Caught by |
|---|---|
| Steve is the star. In the first cut more than half the video was clips playing: it felt like watching the show with someone in the corner | `critic_gate.py` |
| A long life lesson feels off. Viewers came for PBB: one short line, then back to the house | `critic_gate.py` (12 words, only on lines tagged ANALOGY, so tag them) |
| Never another update. Write the video in one sentence without naming the day or listing events. If you can't, start over | the brief |
| Read the days before the episode. Day 61's reveal was planted on Day 59 | by hand |
| Check every claim (day counts, who was where, exact words) against captions and frames before the critic sees it. Our first brief had three wrong | by hand |
| A mystery is paid only when the answer is on screen, not when Steve says it | the critic |
| A script with a twist and almost no jokes fails. Something funny at least every 30 s | the critic |
| Show the landing before joking about a fall | by eye |
| A critic who rewrote a line is not a fresh judge of it. Use a new one | by hand |

## Voice
| Lesson | Caught by |
|---|---|
| Voices read digits in deep Tagalog: "24 hours" became "dalawampu't apat na oras". Send normalized text only | `script_check.py`, `voice_text.py` |
| Names: websites are wrong. Listen to the housemate on Day 1, then to Kuya. "Jeo" is JE-yo, not "Jo" | `script_check.py` needs the name in the say list |
| One spelling, two stresses: KA-ya (can) and ka-YA (that's why). A transcript can't tell them apart. Rewrite the line, or write the accent (káya) in a `SAY` rule and test that one line | `script_check.py` lists them; `tools/stress.py` measures a take |
| Listen back to every take with a transcript. A word two listeners hear wrong gets a new spelling, not the same call again | by hand |
| Transcribers write "erpat" as "airpod", also when the housemate says it. Test the word in the show before recording again | by hand |
| One speed for the whole file kills the pacing. Each line's tag sets its own speed and pauses | `listen_copy.py` |

## Picture
| Lesson | Caught by |
|---|---|
| Look at everyone in a shot before freezing it, at full size. A hand behind the speaker once looked like a rude gesture | by eye |
| A clip that starts a few frames early shows the wrong picture, and once gave away the reveal. Read the first and last half second at 30 fps: `ffmpeg -ss T-0.3 -i FILE -t 0.8 -vf fps=30,scale=320:-1,tile=8x3 -frames:v 1 out/join.png` | by eye |
| No shot under a quarter second unless it is a planned flash | `plan.py` prints the shortest |
| No five seconds without Steve or a caption | the critic |
| A caption names the speaker only when the picture shows who is talking | by eye |
| A shot cued to a word needs that word: ("si", 1) means the second "si" | `plan.py` |

## Sound and render
| Lesson | Caught by |
|---|---|
| Too many effects is as bad as too few: 7 to 13 per 10 s | `mix_ep.py` counts; the last lines of `src/d61r/sfx.py` trim the quietest |
| Quiet housemate lines drown. Every captioned line is lifted to one level | `mix_ep.py` |
| A planned silence keeps a barely-there bed at about -45 dB, or it sounds like a broken file | `mix_ep.py`, `check_video.py` |
| Transcribe the final mix in parts of about 25 s, then count every caption. A long run once skipped 38 seconds, with the best moment in it | by hand |
| Peaks rise after the AAC encode. Measure the finished file, not the mix | `check_video.py` |
| Render in parts: a fix re-renders only the 25 seconds it touches | `ep_render.sh` |
| `preflight.sh \| tail` hides its BLOCK. Join with `&&` only | by hand |
