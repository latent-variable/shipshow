# HARVEST: the film's source

The code for the 21 minute film, third cut. The words are in `direct.txt`, the first cut's scene notes in `../harvest-script.md`: every cut, every drawn shot, the sound, the
subtitles and the credits. Nothing here is audio, footage or a render. How this kind of film is made is
in `docs/agent/crosscut-format.md`, and why this one is the way it is in `../decisions.md`.

## What is what

| File | Job |
|---|---|
| `cut.toml`, `01-number.toml` ... `05-december.toml` | The six sections: each shot starts on a word the narrator says |
| `build.py`, `build.sh` | Draw the shots that changed, cut them to the voice, mix, subtitle: `./build.sh 02-page.toml final` |
| `shots/` | One file per kind of shot. `kit/` holds the light, film finish, lettering and captions they share |
| `sound.py`, `mix2.py`, `sounds/` | The mix and every sound effect, made in code. `mix2.py` holds the darker voice chain used by `sound.py` |
| `subs.py`, `srt_join.py` | Subtitles as a separate file, timed to the voice. Nothing is burned into the picture |
| `flash.py` | Counts flashes in a finished section, never more than three in any second: `python3 flash.py 02-page.toml out/02-page.mp4` |
| `credits.py` | What each shot is made from and what lets us use it. A source with no entry stops the build |
| `flicker.py` | Finds single wrong frames that sampled stills miss: `python3 flicker.py 02-page.toml out/02-page.mp4` |
| `preview.py`, `peek.py`, `peek1.py`, `sheet.py`, `strip.py`, `gaps.py` | Look at stills, contact sheets and silences before a build |
| `direct.txt`, `direct.py` | The performance, phrase by phrase: an intention, the words, the silence after, and `quick` where he hurries. `direct.py jobs` writes the list for ShipShow's `bin/drama.py`; `direct.py join` lays the takes together |
| `endings.py` | Puts back the word endings the voice step trimmed off this film's takes, with no word or picture moved |
| `join.sh` | Joins finished sections: `sh join.sh harvest cold-open 01-number 02-page 03-doors 04-robbery 05-december` |
| `scenes3d/` | The Blender scenes (corridor, hall, car, racks, snow) and the passes that ink or paint them. The shell files are the batches as they were run |

Naming shot ids after a section redraws only those shots and does not rebuild the section.

## What you need to bring

A copy of the repo will not rebuild the film on its own. `build.sh` reads an `env.sh` you write beside it:

    export HARVEST_GEN=...       # generated clips and their manifest.json; data/clips.json is that record
    export HARVEST_FOOTAGE=...   # public-domain archive clips
    export HARVEST_MUSIC=...     # the first cut's score
    export HARVEST_CUES=...      # the score, one file per scene
    export HARVEST_NOIR=...      # the rendered Blender scenes
    export HARVEST_ROB=...       # stills for the robbery, before they are inked (`shots/robink.py`)
    export HARVEST_ROBCLIP=...   # and its clips

`direct.py` reads the voice from `SHIPSHOW_LOCAL`. Put these in `data/`:

- `python3 fetch_stills.py` fetches the three photographs; `data/stills.json` is their rights record.
- `block.bin`: bitcoin block 743451, raw. `data/block.json` names the block and the transaction.
- `nsa-1699.jpg`, `ven1699-377.png`, `filing-02.png`: scans of US government pages. Their addresses are in
  `credits.py`.

Fonts are under the SIL Open Font License, each with its licence beside it.
