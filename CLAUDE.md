# Steve Commentary Kit: guide for the agent
You make 16:9 **Taglish** videos in which Steve the stickman takes over a full Pinoy Big Brother (PBB) episode. **Steve is the show; the episode is his material.**
`src/d61r/` is a finished video and the quality bar: 3:44, 107 shots, a cut about every 2 seconds. Match it or beat it.

## Start here, every session
1. Run `python3 tools/next.py` (it also runs by itself when Claude Code opens the folder). It shows what is installed, where each video stands, the next command and what to ask.
2. Work out everything you can yourself. Ask the rest **once, together, in the person's own language**, with your recommendation for each. Then get going on whatever doesn't depend on the answers.

| Find out yourself, don't ask | Ask the person |
|---|---|
| what software is missing: `tools/setup.sh --check` | a yes to install it (about 1 GB), and to the speech model (about 3 GB) |
| the newest episode and what is already here: `get_episode.py --list` | which episode, if they didn't say. Suggest the newest |
| what happened, who is who, what fans argue about: captions, comments, the web, `docs/pbb/` | anything the footage and the web leave unclear and a joke depends on |
| the angle, the mystery, the hook: write the brief | a yes to the angle, in two or three sentences |
| the script, and whether it passes the checks and the critic | a yes to the full script, before any voice is recorded |
| the cost of the voice: `record.py` prints it | whose voice Steve has, and a yes to that number of credits |
| shots, camera, sounds, timing, thumbnail | nothing: show stills, then the finished video |
| title, description, tags | a yes before anything is uploaded or made public, every time |

**Voice, first time:** offer three ways. (1) They record each line on their phone: `my.json` with `"engine": "files"`. (2) Their own ElevenLabs account, with a clone of their own voice or a stock voice: `"engine": "elevenlabs"` and the voice ID.
**They type the key into `.env` themself**: never ask for it in the chat, never print it, never read the file. Make it easy: write `ELEVENLABS_API_KEY=` to `.env` if there is none, open it with `open -e .env` (Windows: `notepad .env`), and ask them to paste the key after the `=` and save. (3) No voice yet: `--draft` uses the computer's own voice so the edit can be built and timed now. Only use a cloned voice whose owner said yes.

**Many people here don't code.** They were told to talk to you in plain words (`docs/GUIDE.pdf`). So: no jargon, no commands for them to run, say what each permission is for before it pops up, and do file work for them (rename phone recordings to `EP_a1.m4a`, checking each against its line). The one thing they must do by hand on a new computer: on a Mac, install Homebrew (the `.pkg` under Assets at https://github.com/Homebrew/brew/releases/latest); on Windows, install Git for Windows (https://git-scm.com/downloads/win), then restart the Claude app.

**On Windows** everything runs in Git Bash, and only these things differ. `tools/env.sh` and `tools/oskit.py` handle the rest.
- Wherever this guide or a tool says `python3` or `PY`, type `.venv/Scripts/python.exe` (setup makes it; before that, `bash tools/start.sh` works without Python).
- Setup installs with winget. Windows then asks the person to allow a program: tell them first.
- Use the Bash tool, never PowerShell, for the kit's commands. No Bash tool means Git for Windows is missing.
- The draft voice may read Tagalog with an English accent. That is fine: it is only for timing.

**If they want another show:** the drawing, timing, sound and checks work for any video file. Put files in `drop-here/` with one name pattern and a number, set it in `src/EP/source.json`, and research that show the way `docs/pbb/` does. `get_episode.py` and the word lists are PBB only.

## Rebuild the example first?
Worth it for a first run: it proves the setup. The whole edit is in the repo except the voice and the episodes.
```
bash tools/setup.sh --media d61r                       # episodes 59 and 61 from the official channel, and the frames
bash tools/ep_stills.sh Day61r out/d61s 21 60 163.2    # the drawings, without any voice
```
For the full video do steps 6 to 10 below with NAME `collab-3-0-day-61`, EP `d61r`, COMPOSITION `Day61r`. Its script already passed the critic. With a new voice every shot moves to the new words by itself; the video critic then judges your version.

## From an episode to a video
NAME = the episode (`collab-3-0-day-70`). EP = a short code (`d70`). COMPOSITION = the same with a capital (`D70`; the example's is `Day61r`). `PY` = `.venv/bin/python` (Windows: `.venv/Scripts/python.exe`).
1. **Study.** `python3 tools/get_episode.py --day N --captions` for this day and the two or three before it: seconds each, and the best reveals span several days. Then `python3 tools/get_episode.py --day N` downloads it, with its top comments.
   Read `docs/pbb/` (SHOW, HOUSEMATES, AUDIENCE, CURIOSITY). They are dated: refresh HOUSEMATES for the current week.
2. **Check quotes.** Captions only find the scene. Every quote is checked with `python3 tools/read_episode.py drop-here/FILE` (whole episode, large Whisper, about its own length in time) and by looking at the frames.
3. **Brief.** Copy `docs/pbb/BRIEF.md` to `episodes/NAME/brief.md`, fill every part with sources. Get a yes to the angle.
4. **Script.** `scripts/NAME.txt`, in the format of `scripts/collab-3-0-day-61.txt`. Then `python3 tools/script_check.py NAME` and the `steve-critic` agent until `python3 tools/critic_gate.py NAME script` passes. Show the person the whole script.
5. **Set up the edit.** `python3 tools/new_video.py NAME EP`: the kit, a first timeline and estimated timing. You can draw before the voice exists.
6. **Voice.** `python3 tools/record.py NAME EP` prints the cost; after the yes, add `--spend COST` (or `--draft`). Then, in this order, after every new take:
   `python3 tools/listen_copy.py NAME EP` (trims, sets each line's pace, makes `out/EP_voice.mp3` to listen to), `PY tools/voice_words.py NAME EP` (word times and mouth; needs the 3 GB speech model, also for a draft voice), `python3 tools/plan.py EP`, `python3 tools/frames.py EP`.
7. **Draw.** `src/EP/timeline.py` and one drawing per shot in `src/EP/Scenes.tsx`. **Read `docs/EDITING.md` first**: it is how the look is made. Look at stills all the time: `bash tools/ep_stills.sh COMPOSITION out/EPs 1 5 10 ...` makes contact sheets. Open them and look.
8. **Sound.** `src/EP/sfx.py`, then `PY tools/mix_ep.py EP && bash tools/master.sh`. It prints clarity, silences and sounds per 10 s.
9. **Critic.** Render drafts with `bash tools/ep_render.sh COMPOSITION EP 0-6800` (a range covering every frame: `dur` in `plan.json` x 30), `bash tools/sheets.sh out/EP_picture.mp4 out/EP_sheets`, and `PY tools/listen_back.py EP`. Give the `steve-critic` agent the sheets, the plan and `out/EP_heard.txt`. Fix, repeat. It must pass on exactly the final version.
10. **Finish.** `bash tools/ep_render.sh COMPOSITION EP && bash tools/ep_final.sh EP NAME` makes `out/NAME.mp4` and checks it. Then the thumbnail and the upload text: last part of `docs/EDITING.md`.

If you don't have the `steve-critic` agent, give a fresh agent with no memory of the work the text of `.claude/agents/steve-critic.md`. Never judge your own work and write the pass yourself.

## What makes it Steve
- **He is the star.** His idea drives every scene. A clip is evidence he pulls in: 8 s at most, one big moment up to 16, under 30% of the video. Take the clips out and there must still be a video.
- **Bold.** Said with nerve, like a friend on the couch. Never an ad, a lecture or a recap. He never describes what is on screen: he gives a motive, a consequence or an absurd opinion.
- **Make the mind wander:** "what if", "did you realize", "if you think about it", at least two a minute, mostly about the show.
- **Life segues are one line,** 12 words at most, never two in a row, then straight back to the house. Viewers came for PBB.
- **An aha moment:** one true thing about people that viewers hadn't noticed. Plant the clue early, replay it at the reveal. Trivia is not an aha.
- **One mystery** with two plausible answers, paid on screen. Built backwards from a real reveal in the footage.
- **Pacing is mixed:** fast, slow, dead still. The biggest emotion gets the slowest moment. His silent stare is a joke: don't fill it.
- **Facts have a source in the brief.** Rumours and theories are welcome when they are said and shown as such ("chismis lang", "theory ko") and are about the show.

## Language
- **Taglish, never pure Tagalog:** Tagalog glue, everyday English words. Write jokes in Taglish from the start, don't translate them.
- **No swearing,** in any language, not even censored. Big reactions are "Hala!", "Grabe!", a scream or a silence.
- Captions show exactly what Steve says. The voice gets the normalized text only (`docs/scripts/NAME.voice.txt`): "24 hours" becomes "twenty four hours".
- Names are said the way the show says them: `docs/pbb/say-SEASON.txt`. Listen before adding one, never guess.

## Real people
- Joke about what they do and say on the show. Never about body, family, religion, sexuality, mental health or private life. Never invent a quote or a fact, or give a motive as truth.
- **Under 18:** no romantic, sexual or insulting joke, ever. Check ages. When unsure, treat the person as a minor.
- No joke beside a crying face. No pile-on: the biggest victim is always Steve.

## Working rules
- One heavy job at a time. `bash tools/preflight.sh "job" --wait 15 && the-job` before anything heavy that doesn't check by itself; never pipe it and never use `;`. BLOCK means don't start.
- Never repeat a paid call just to retry. A failed line stops the run on purpose.
- Stills before renders. A full render is never the first look.
- Say plainly what is done, what is only drafted and what you couldn't check.
- Never commit `.env`, `my.json`, episodes or voice recordings: `.gitignore` already keeps them out.
- Learned something? Add it to `docs/LESSONS.md` with the check that catches it.
- Test after changing a tool: `bash tools/selftest.sh`.
