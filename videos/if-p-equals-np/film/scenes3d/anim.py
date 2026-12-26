"""anim.py SCENE FIRST-LAST[/STEP] WxH SAMPLES [OUT]  -- render a moving scene's light and data, a frame at a time, into pass/OUT."""
import sys, os, importlib, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *; from split import exr
A = sys.argv[sys.argv.index('--') + 1:]; name = A[0]; rng, _, st = A[1].partition('/'); a, _, b = rng.partition('-'); size = tuple(int(v) for v in A[2].split('x')); spp = int(A[3]); out = os.path.join(HERE, 'pass', A[4] if len(A) > 4 else name); os.makedirs(out, exist_ok=True)
s = fresh(size, spp); mod = importlib.import_module(name); mod.build(); r = s.render; r.use_persistent_data = True; s.cycles.adaptive_threshold = .04
L = bpy.context.view_layer; L.use_pass_normal = L.use_pass_object_index = L.use_pass_z = True; L.use_pass_position = getattr(mod, 'POSITION', False)
wets = mod.LAYER() if hasattr(mod, 'LAYER') else []
things = [o for o in s.objects if o.type in ('MESH', 'FONT', 'CURVE') and not o.hide_render and o not in wets]
for i, o in enumerate(things): o.pass_index = i + 1
np.savez(os.path.join(out, 'info.npz'), names=np.array([''] + [o.name for o in things]), tags=np.array([''] + [o.get('paint', '') for o in things]), **getattr(mod, 'INFO', {}))
im = r.image_settings; im.media_type = 'MULTI_LAYER_IMAGE'; im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32'; tmp = os.path.join(out, 'part%s.exr' % a); r.filepath = tmp; t0 = time.time(); n = 0
for f in range(int(a), int(b or a) + 1, int(st or 1)):
    (mod.dawn if os.environ.get('DAWN') else mod.pose)(f / 30); state = [(o, o.hide_render) for o in things + wets]
    for o in wets: o.hide_render = True
    bpy.context.view_layer.update(); s.frame_current = f; bpy.ops.render.render(write_still=True); e = exr(tmp)
    def g(p, c): return next(v for k, v in e.items() if p in k and k.endswith('.' + c))
    d = dict(rgb=np.stack([g('Combined', c) for c in 'RGB'], -1).astype(np.float16), z=g('Depth', 'Z').astype(np.float32) if any('Depth.Z' in k for k in e) else next(v for k, v in e.items() if 'Depth' in k).astype(np.float32),
             id=np.rint(next(v for k, v in e.items() if 'Index' in k)).astype(np.uint8), nrm=(np.stack([g('Normal', c) for c in 'XYZ'], -1) * 127).astype(np.int8), cam=np.array(s.camera.matrix_world), lens=s.camera.data.lens)
    if L.use_pass_position: d['pos'] = np.stack([g('Position', c) for c in 'XYZ'], -1).astype(np.float32)
    if wets:                                             # the water by itself
        for o in things: o.hide_render = True
        for o, h in state[len(things):]: o.hide_render = h; o.pass_index = 1
        s.cycles.samples = 1; s.cycles.use_denoising = False; bpy.ops.render.render(write_still=True); e = exr(tmp); s.cycles.samples = spp; s.cycles.use_denoising = True
        d['wid'] = np.rint(next(v for k, v in e.items() if 'Index' in k)).astype(np.uint8); d['wnrm'] = (np.stack([g('Normal', c) for c in 'XYZ'], -1) * 127).astype(np.int8)
        for o, h in state: o.hide_render = h
    if not getattr(mod, 'DATA', True): d.pop('nrm'); d.pop('id')
    np.savez(os.path.join(out, f'{f:04d}.npz'), **d); n += 1
print('SS', name, n, 'frames', round((time.time() - t0) / n, 2), 's each', flush=True)
