# oilpaint

Paints a rendered shot in oils. Strokes are seeded on surfaces (in each object's rest-pose coordinates) and stay there
while the camera, the object or a skinned mesh moves.

## Use

```
blender -b scene.blend --python blender_passes.py -- passes/ --size 1920x1080
python3 paint.py passes/ painted.mp4                 # or a folder, for PNG frames
```

Needs Python with numpy, scipy and OpenCV, a C compiler (`splat.c` is built on first run) and ffmpeg for mp4.
Options: `--size 1920x1080`, `--frames 1-240`, `--workers 6`, `--tags tags.json`, `--fps 30`.

Paint one shot, or a few, per call. Memory and temporary disk grow with frames times strokes (about 25,000 strokes at
1080p for a simple room, 32 bytes each per frame) and with 6 MB a frame while an mp4 is being made.

At 1080p the painter takes about 1 CPU second a frame (30 a second of video) for a room of this kind; about a minute of
wall time for an 8 s shot on 6 workers. Planting strokes is done in one process.

## Tags

Set the custom property `paint` on an object, or on a collection it is in. Untagged is `set`.
Sizes are shares of the picture's height, so strokes look the same size at any resolution.

| tag | for | first stroke (length x width) | render left showing | character |
| --- | --- | --- | --- | --- |
| `ground` | walls, floor, sky | .135 x .046 | 0 | broad, quiet, low contrast, no outline |
| `set` | furniture, structure | .056 x .018 | 0 | medium, smaller strokes where there is detail |
| `subject` | what matters | .024 x .0085 | .28 | small, brighter, outlined |
| `read` | dials, signs, lettering | .016 x .0060 | .72 | the render with a skin of paint |
| `skin` | faces, hands | .026 x .0105 | .22 | soft, low contrast |
| `cloth` | clothes | .034 x .011 | .08 | follows the form |
| `hair` | hair meshes | .040 x .0048 | .10 | long, thin, along the object's z |

`paint_flow` (optional) sets the stroke direction in the object's own axes: `form` (level lines round the z axis),
`sweep` (the same, wandering more), `along:x|y|z`, `around:x|y|z` (rings about that axis through the origin).
Where the picture has a clear grain, `set` and `subject` strokes follow it instead.

`--tags` overrides without touching the scene:

```json
{"styles": {"ground": {"relief": 0.3}, "mine": {"keep": 0.5}},
 "objects": {"Poster": {"tag": "read"}, "Table": {"flow": "along:x"}}}
```

A new style name starts as a copy of `set`. The keys of a style are those of `TAGS` in `paint.py`.

## Cuts

Camera markers on the Blender timeline become cuts, as does `scene["paint_cuts"] = [first frames]`. Strokes start
fresh at a cut. A frame where most of the picture and objects change at once is also taken as one.

## Passes folder, for other renderers

```
scene.json      {"fps": 30, "cuts": [49], "objects": {"1": {"name": "", "tag": "", "flow": "", "box": [[x,y,z],[x,y,z]]}}}
color/0001.png  the picture, sRGB, 8 or 16 bit, no motion blur
data/0001.npz   id    (H, W) uint16, 0 is background
                rest  (H, W, 3) rest-pose object-space position: float32, or uint16 packed in `lo`/`hi` (per id, in the npz)
```

The data pass is one sample a pixel, no filtering, ideally 4/3 the output size so edges come out smooth.

## Traps

- **Lettering must be tagged `read`**, on the object that carries it (the text and the board behind it). A texture on a
  wall tagged `ground` will be painted away.
- **Motion blur off** in the colour pass. The painter blurs fast things itself. `blender_passes.py` turns it off.
- **Depth of field** stays in the colour pass but is off in the data pass. A strongly blurred object will have hard
  painted edges.
- **Transparency, alpha cut-outs, volumes, displacement in materials** are lost in the data pass, which replaces every
  material. Glass reports itself, not what is behind it.
- **Instances** (collection instances, particles, geometry-nodes copies) are not listed or share one number; their
  strokes cannot tell them apart. Make them real first.
- **Curve hair** (`Curves` objects) has no rest position under deformation. Use a mesh for hair that moves.
- **A mesh whose topology changes** between frames (remesh, fluid) has no stable rest coordinates.
- Reflections and moving shadows are picked up as colour changes; the strokes under them do not move.
- Two places on one object with the same rest coordinates (a mirror modifier with mirrored coordinates) confuse tracking.
