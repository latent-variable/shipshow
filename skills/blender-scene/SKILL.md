---
name: blender-scene
description: >
  Draw a scene of a video in Blender, from a script beside the video, timed to the voice and cut in with the page
  scenes. Load when a scene needs a real space, an object that opens, or light and depth to explain its point, when
  someone asks for 3D or Blender in a video, or when changing a `data-blender` scene or `kit/blender/`.
---

# A scene in Blender

> **Needs a clone of the ShipShow repo**, set up with `npm install`, and Blender 5 or newer (`npm run doctor` says
> whether it is found). Everything runs headless: no window opens and none of the person's add-ons load.

## Does it earn its place?

Say in one sentence what the viewer learns from the 3D that a page scene could not show as well. No sentence, no scene.

| In Blender | On the page |
|---|---|
| A place the viewer moves through: how far, how many, what is behind what | A list, a comparison, a flow with arrows |
| A thing that opens, turns or fits, where the parts have depth | Code, a quote, a real screen |
| Light doing the telling: a room that wakes, a door that opens | Numbers and charts, always: 3D bends lengths |
| A place that comes back later, so the viewer knows where they are | Anything made of words |

Two to four in a video is usually plenty. Cutting between the kinds is what gives each its weight.

## Make one

1. **Write the script and voice it first.** A shot's length and beats come from `timing.json`. A drawing is redone when a
   beat moves, so keep to stills and drafts until the voice is final.
2. **Place it** in `scenes.html`. A beat is a name and a spoken word, as in `data-cue` (`word#2`, `+1.5`):

   ```html
   <figure class="ss-blender" data-blender="blender/pins.py" data-beats="open: inside; key: key; turn: turns"></figure>
   <div class="ss-pin" data-pin="lid"><div class="tag" data-cue="inside" data-anim="fade">the lid</div></div>
   ```

   **Every word, label and number stays in the page**, over the picture, on a solid card. `data-pin` follows a thing on
   screen; `ss-pin-below` hangs the label under it. `data-blender-last="<scene>"` brings a shot's last frame back, still,
   under new labels.
3. **Write `blender/<shot>.py`.** Start with a line saying what the shot explains.

   ```python
   """02-pins. The key lifts each pin to its own height, and only then does the barrel turn."""
   from ss3d import *                      # kit/blender/ss3d.py: read it, it is short

   def build(shot):
       lid = box((2, 2, 0.2), (0, 0, 1), metal("brass"))
       softbox((-4, -4, 5), level=1); world(shot.color("bg"), 0.5)
       cam, opened = camera(50, blur=0.1), shot.after("open", 1.2)     # 0 before the word, 1 when 1.2 s have passed
       shot.pin("lid", lid)
       def frame(t):
           lid.location.z = 1 + opened(t)
           look(cam, (5, -7, 4), (0, 0, 0.5))
       shot.animate(frame)
   ```

   Everything that moves is set in `frame(t)`, from `t` alone. A module beside it (`place.py`) holds what several shots
   share. `ENGINE = "CYCLES"` and `SAMPLES = 96` at the top of the script change the renderer.
4. **Look at stills before any movement.** `npm run blender -- <video> <scene>` draws one after every beat, in seconds,
   and names one sheet to open. `--at 2.5,7` picks times. **Open the sheet and look**, fix, draw again. Expect three to
   six rounds. Ask of each still:
   - Is the thing being said the brightest, sharpest, most central thing?
   - Would someone who has not read the script know what this is?
   - Is there a calm place for the labels, and is the bottom 200 px quiet for the captions?
   - Is anything floating, poking through, blown out to white or lost in black?
5. **Then the movement**: `npm run make -- <video> --draft` (960 by 540, 15 frames a second). Watch the beats against
   the voice.
6. **Then the final**: `npm run make -- <video>` draws at 1080p. A `render` refuses a page that still holds a draft.
   A stopped drawing goes on from its last whole second.

## Setting out a shot

- **One idea, one move.** Decide where the eye should be at the first beat and at the last, then move the camera between
  them once, slowly. A camera that is always arriving is hard to read.
- **Hold still while a label is up**, and hold the last frame for a second.
- **Light from three sides**: a warm key, a cooler fill at a third of it, a rim behind to cut the subject from the
  background. Give levels, not watts: `level=1` is a full key at any distance.
- **Draw stills on the real voice before you call a shot done.** Two beats that read well apart in the script can be under two
  seconds apart when spoken, and two figures then walk into each other. Give each thing that travels its own time.
- **Show only what is known.** A handle that vanishes says somebody took it; if nobody ever found one, draw a door without it.
- **Metal shows what it reflects.** A flat polished face mirrors what is behind the camera, so put a large, weak panel there
  (`seen=0.8`); without it brass is black.
- **Real edges are round.** `box` and `cylinder` come bevelled; keep it. `grain` and `vary` stop a surface looking like
  plastic.
- **Take the theme's colours** for whatever carries meaning (`shot.color("accent")`), so the page's gold and the shot's
  gold are the same gold.
- **Make the mechanism true.** Compute the motion from the shape (pins riding the key's own edge), never pose it to look
  right: a viewer pauses the video.

## What it costs

Measured 2026-12-24 on an M5 Max, a full corridor and a lock cut in half.

| | per second of video | |
|---|---|---|
| Stills | a second or two each | the loop you live in |
| Draft | 2 s | 960 by 540, 16 samples, 15 frames a second |
| Final, Eevee (the default) | about 30 s | 1080p, 64 samples, 30 frames a second |
| Final, Cycles | 45 to 65 s | truer metal, bounced light and corners |
| Final, Cycles with `haze` | about four times Cycles | use Eevee for fog and beams |

The first Cycles drawing after installing or updating Blender compiles for about six minutes, and the first with haze for
six more; then never again. Memory stayed under 2 GB. One drawing runs at a time on a machine; others wait. Keep a shot
under 20 seconds: longer is dearer to redo than to split.

## Traps

- **Look at stills with `--final` before a final.** A draft draws a quarter of the pixels and hides what only full size shows:
  with many lamps Eevee can run out of shadow memory and draw hard, wrong patches. The command says so when it does.
- **Two faces in the same place flash.** Where a wall's end and a door frame share a plane, another one wins in every frame:
  stripes that jump while the camera moves. End one short, or set it in front by about a hundredth of the part's size. A still shows
  at most a striped patch, so look at the clip's neighbouring frames too, wherever something opens or the camera passes close:
  `ffmpeg -ss 9 -i clip.mp4 -vf "scale=480:-1,tile=5x3" -frames:v 1 frames.png` is half a second on one sheet.
- **Hiding a group does not hide what is in it**: set `hide_render` on each of its `.children`.
- **Boolean cuts want closed shapes**: `mesh`, `lathe` and the rest close theirs. Cut first, `soften` after.
- **A flat face shaded in triangles** was smoothed: `cut` and `keep` guard against it; `smooth(o)` on a cut object undoes it.
- **A shiny door mirrors the lamp as a bright square.** `softbox(..., seen=0)` lights without being reflected.
- **An open door shows its back, not its room**, when hinged on the far side.
- **Orange-peel walls**: `grain` counts per unit, so in centimetres a wall wants 0.2, not 5.
- **A blown-out doorway** is a glow over level 4 or so. White has no detail and no colour.
- **Nothing outside.** No downloaded model, texture or add-on without the person's yes and its licence in `sources.md`.
  No likeness of a real person, no logo, nothing from a film or a game.
