# Steve Commentary Kit

**Steve is a stickman who takes over a full Pinoy Big Brother episode and turns it into his own short Taglish video: his idea, his jokes, his camera.** You choose the episode, the voice and what gets published. An AI agent, Claude Code, does the rest with you.

![Nine scenes from the example video: Steve on a couch, with a megaphone, rowing a boat in a living room and on EDSA](docs/look/banner.jpg)

## New to this? Start with the guide

**[Open the picture guide (PDF)](docs/GUIDE.pdf)**. It has 18 pages in plain words, for Mac and Windows, from installing Claude to your first finished video. No coding.

## Quick start

If you already use Claude Code:

1. **Mac:** install [Homebrew](https://brew.sh). **Windows:** install [Git for Windows](https://git-scm.com/downloads/win). Then restart the Claude app.
2. Get this folder: green **Code** button, **Download ZIP**, or

   ```bash
   git clone https://github.com/josephfugata/steve-commentary-kit.git
   ```
3. Open the folder in Claude Code and say one of these:

   > Make a video about the newest episode

   > Rebuild the example

Claude checks what your computer is missing, then asks which episode you want, whether it may install the tools, and whose voice Steve should have.

## What you need

| | |
|---|---|
| **Computer** | **Mac** with an Apple chip (M1 or newer) and macOS 15 or newer, or **Windows 11** (64-bit, x64). 8 GB of memory or more. Without a good graphics chip the final render can take over an hour |
| **Space** | 20 GB free. The tools, the speech model and the episodes take about 10 GB, and heavy work stops when less than 10 GB is left |
| **Claude** | A plan that includes Claude Code |
| **Steve's voice** | Record the lines yourself, or use your own [ElevenLabs](https://elevenlabs.io) account. A free computer voice works for drafts, but not for the final video |

## How a video gets made

| Step | Claude | You |
|---|---|---|
| 1 | Checks the computer and lists what is missing | say yes to installing |
| 2 | Studies the episode, the housemates and what fans argue about | |
| 3 | Writes the idea and the script, and has a separate critic judge them | say yes to both |
| 4 | Prepares the voice and shows the cost first | say yes to the cost, or record it |
| 5 | Draws every shot, adds sounds and music, checks the words are clear | look at the stills |
| 6 | Renders, checks the finished file, makes the thumbnail and upload text | watch it, then decide if it goes online |

The checks can stop the work. There is no final video without the critic's pass, and none with the draft voice.

## The example: "Walang CUT"

A finished video of 3 minutes 44 seconds with 107 shots, about a housemate whose life never stops rolling. Its script, drawings, timing, camera moves and sounds are all here, so Claude can rebuild it or learn from it. When you give Steve a new voice, the shots move to fit the new words.

**Not included:** the voice recordings and the episodes. Claude downloads the episodes it needs to your own computer from the show's official channel.

## What is in the folder

| Folder | What it holds |
|---|---|
| [`CLAUDE.md`](CLAUDE.md) | the instructions Claude follows |
| [`docs/EDITING.md`](docs/EDITING.md) | how the look, the camera and the sound are made |
| [`docs/LESSONS.md`](docs/LESSONS.md) | mistakes already made, and how to avoid them |
| [`docs/pbb/`](docs/pbb) | the show, the housemates and the fans, as of December 24, 2026 |
| [`src/d61r/`](src/d61r) | the example video |
| [`src/stickman/`](src/stickman) | Steve: his body, faces, hands and how he moves |
| [`tools/`](tools) | download, read, check, record, time, mix and render |
| [`public/`](public) | the sounds and music the example uses |
| `drop-here/`, `out/` | episodes go in, finished videos come out |

## Common questions

**Can I use it for another show?** Yes. The drawing, timing and sound work with any video file. The episode downloader and the show notes are only for PBB, so Claude has to research your show first.

**Can Steve speak another language?** The kit is built for Taglish, and its script check expects it. For another language, ask Claude to change the language rules and that check.

**Where do I put my ElevenLabs key?** In a file named `.env` in this folder. Never put it in the chat. Git ignores that file, along with your recordings and episodes.

**It finds no episodes.** YouTube doesn't show the full episodes in every country: a test from the United States found none. If you have an episode file, put it in `drop-here/` and tell Claude.

**It says BLOCK.** The computer is too busy, too full or low on battery for heavy work. The message says which. Plug it in, close other apps or free some space, then try again.

**How do I check that everything works?** Run `bash tools/selftest.sh`, or ask Claude to test the kit.

## House rules

Housemates are real people. Steve jokes about what they do and say on the show, never about their body, family, religion, sexuality or health, and never romantically or insultingly about anyone under 18. He doesn't make up quotes or facts, he says so when something is only a theory, and he doesn't swear.

## Credits

Made by [josephfugata](https://github.com/josephfugata) with Claude Code. Drawn with [Remotion](https://www.remotion.dev). Sound sources are listed in [`docs/SOUNDS.md`](docs/SOUNDS.md).

Clips and quotes come from *Pinoy Big Brother Collab 3.0* on the show's official channel, [Pinoy Big Brother](https://www.youtube.com/@PBBabscbn). This is a fan project, not made or approved by the show.
