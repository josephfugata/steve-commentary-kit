# How the edit is made
The bar is `src/d61r/`. Its numbers: 3:44 long, 107 shots, half of them under 2 s, clips playing 19% of the time, 7 to 13 sounds per 10 s, -14 LUFS.
**Before drawing, look at it:** `docs/look/` has a picture of each of its 82 drawn shots, named by shot id. With the episodes here you can see all of it: `bash tools/ep_stills.sh Day61r out/look 1 3 6 9 12 15 18 21 24 27 30 33`. Open the sheets and read the matching entries in `src/d61r/Scenes.tsx`. Copy its density, not its jokes.

## The four files of a video
| File | What it decides |
|---|---|
| `timeline.py` | the order: `C` a clip with its own sound, `V` a line of Steve, `G` a pause or an action, and on which spoken word each shot starts |
| `Scenes.tsx` | `SH`: one drawing per shot id |
| `sfx.py` | every sound, tied to a shot (`S['eye']`), a word (`at('a2', 'rolling')`) or a mark (`M['honk']`) |
| `lib.tsx`, `Kit.tsx`, `Shots.tsx` | your own copy of the kit: Steve, footage and captions; camera, sets and props; ready-made shot pieces. Add this video's props to `Kit.tsx` |

Nothing is timed in guessed seconds. A new take moves every shot and sound with it.

## A shot
```tsx
wall: ({t, q, u}) => <><Bg c="#05060a" />
  <Cam z={mix(5, 1, u01(q, 0, 1.3))}><Svg> ...the set... </Svg></Cam>
  <Svg> ...what stays still in front: Steve, a word... </Svg></>,
```
`t` = video time, `q` = seconds since this cut, `u` = 0 to 1 through the shot. The world is 1920x1080; the floor is `G` (905). Everything eases, nothing moves at a constant speed except slow drifts.

| Piece | What it does |
|---|---|
| `Cam z x y r` | the camera: zoom, the point it looks at, roll. Two `Cam` layers at different zooms give depth |
| `Whip q` | a blurred whip pan at the start of a cut |
| `Direk` | Steve as the director, red cap. `k` = keys `[time, x, gesture]`: he walks when x changes. `faces` = `[time, face, look]`. `mega` = megaphone, `hand` = reach for a point |
| gestures (`GE`) | idle hip point up shrug grab think both wide fly low crouch hold cross hush, or your own angles `{lean, tilt, aS, aE, bS, bE}` |
| faces (`FACE`) | neutral happy joy shock worry tired dizzy smug focus, or your own `{eyes, mouth, brows}` |
| `Mini` | anyone else, drawn. `you` gives the viewer round glasses |
| `Pic d n` with `foot(t)` | the running footage in a white frame; `view={[zoom, x, y]}` pushes in |
| `Blur` | the same frame, blurred and dark, as a background |
| `Stamp Card Txt Clapper Rec Finder Vig Flash` | words and camera graphics |
| `Studio BigCam Lens HomeCam Bus Bangka PhoneP Eye Pig Palm` | sets and props from the example |
| `Room Sofa Wall TV Script Name Gate Lantern Back` | more sets (`Shots.tsx`) |
| `Clip` | a clip with Steve beside it: `<Clip {...p} view={[[1, .5, .5], [1.2, .6, .4]]} steve={<Direk ... />} />`, m = Steve on the left |
| `Full` | a clip over the whole screen, no Steve |
| `sm(u, a, b)` `lo` `sn(q, a, b, seconds, start)` | from a to b: smooth over the shot, constant, or a snap right after the cut |
| `a0('a2', 'rolling', 1)` | the time a word is said (1 = its second time) |

**Props worth knowing.** Places are pixels in the 1920x1080 world, turns are degrees, times are seconds of video time (`t`), so "0.3 s into the shot" is `t - q + .3`.
| Piece | Props |
|---|---|
| `Direk`, `Steve` | `id` (unique in the shot), `t`, `f` 1 faces right, -1 left, `s` size (1.8 is about 650 px tall, 3.5 a close-up), `ground` the y of his feet, `k`, `faces` (its last number, 0 to 1, is how far his eyes turn that way), `hands={['point', 'open']}` from none open point fist, `hand={[{which: 'a', to: [x, y], k: 1}]}`, `sit`, `mute`, `cap={false}`, `front={(j) => ...}` draws on him (`j.head`, `j.hA`, `j.hB`) |
| arm angles | `aS` `bS` shoulder (0 hangs down, 90 straight ahead, 180 up), `aE` `bE` elbow, `lean` body, `tilt` head |
| `Mini` | `x`, `g` ground, `s`, `f`, `p` (angles), `face`, `look`, `sit`, `you` |
| `PhoneP` | centre `x y`, `s`, `r`, `sx` (-1 to 1, turns it over), `fill`. Children are drawn inside, 392 wide and 752 tall around 0,0 |
| `Stamp` | `t`, `a` when it lands, `out`, `x y`, `word`, `size`, `rot`, `color` |
| `Card` | the same, with `w h fill` and children around 0,0 |
| `Clapper` | `open` 1 to 0, `a` big text, `b` small text |
| `Pic` | `d` day, `n` frame, centre `x y`, `w`, `view`, `r`, `edge={0}` for no frame. It is HTML: put it beside an `Svg`, never inside one |

`Bg Cam Pic Blur Whip Vig Flash` are HTML layers. Everything else is drawn inside `<Svg>`.
Any example shot can be pasted into your `Scenes.tsx`. `photo2`, `photo3` and `text` also need the small helpers at the bottom of the example's file.

His mouth, blinks and small hops on SHOUTED words come by themselves. `mute` keeps his mouth shut.

## What makes it feel alive
1. **A new angle about every 2 seconds,** never over 3.5 unless it is a planned still (`!` after the id).
2. **Never the same camera move twice in a row,** and each move has a reason: push in for a thought, crash zoom for a shock, roll for something wrong, pull out for loneliness, a whip for speed.
3. **Draw the idea, not the sentence.** "24 hours of camera" is a dive out of a wall of 1,440 screens (`wall`). Traffic is a boat stuck on EDSA (`edsa`). A secret is a door that opens a crack (`door`).
4. **Match cuts:** the REC light becomes the house's eye, bus windows become TV screens, a dark door becomes a lens.
5. **Two layers of action:** Steve does something while the set does something else.
6. **Go still on purpose.** After a fast run, one shot with no move, no music, one sound (`floor`, `whisper`, `tap`). That is where the big line goes.
7. **Three acts of speed:** a fast opening, one long breathless run, then one long brake into the biggest moment at 60 to 80%.
8. **The family gets the full screen:** no Steve, no effects, no joke over tears (`Full` in the example).
9. **The end is a cut, not a goodbye.** The last joke lands and the picture goes black.

| To see how it is done | Look at |
|---|---|
| hook in 1 second | `slate`, `eye` |
| fast list of four | `eat`, `cry`, `sleep`, `rolling` |
| a sudden stop | `floor`, `brake` |
| a clip with Steve beside it | `clipL`, `clipG` |
| facts on screen | `wall`, `off`, `map`, `dutch` |
| a labelled rumour, theory or what-if | `chismis`, `door`, `night` |
| dolly zoom | `dolly` |
| we are the camera | `camcorder`, `cover` |
| lights going out one by one | `lights`, `whisper`, `lightsoff`, `silhouette` |
| talking to the viewer | `box`, `fave`, `deserve`, `text`, `stare`, `palm` |

## Checking the picture
- Contact sheets of every shot, at its start, middle and end (`tools/sheets.sh` for a rendered part). Look for: a face cut at the edge, a word covered by Steve, a caption over a face, an empty half of the screen, a hand not touching what it holds.
- Then a few at full size: `SCALE=1 bash tools/ep_stills.sh COMPOSITION out/full 12 47.5`.
- Clip joins at 30 fps (see `LESSONS.md`).

## Sound
- `F` entries are `(time, file, loudest level dB, max seconds, start offset)`. Names and uses: `SOUNDS.md`. A cut gets a soft whoosh (-19 to -29 dB), a landing gets a hit (-9 to -17), small moves get a squeak or a pop (-24 to -31).
- Every visible action has a sound. Every sound has a visible reason.
- `MUSIC` changes with the mood and **stops** before the big line. The silence is the effect.
- The mix does the rest: words stay at least 10 dB clear, housemates' captioned lines are lifted, music dips under talk.

## Thumbnail and upload text
- Example: `src/Thumb61r.tsx`. One real frame with a clear face, Steve reacting, at most four big words. Never show the reveal. Put the frame's day and second under `"stills"` in `source.json`; `tools/frames.py` cuts it.
- For a new video: copy it to `src/ThumbEP.tsx`, change its picture and words, and add a `Composition` for it in `src/Root.tsx`.
- Export: `Q=95 SCALE=1 bash tools/ep_stills.sh Thumb61r out/thumb 0 && ffmpeg -y -i out/thumb/s_000.jpg -vf scale=1280:720 -q:v 2 out/thumbnail.jpg`. Look at it at phone size too.
- Text: the format of `docs/seo/collab-3-0-day-61.md`. Title hook under 60 characters, then the show. Tags from YouTube's own suggestions that day, under 500 characters. Chapter times measured on the finished file. A pinned question one word can answer. Credit the show's channel with a link to the episode.
