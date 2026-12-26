"""notepass.py FRAMES WxH SAMPLES OUT : light, and on every pixel where on which coin it is."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *; from split import exr; import s4
A = sys.argv[sys.argv.index('--') + 1:]; rng, _, st = A[0].partition('/'); a, _, b = rng.partition('-'); size = tuple(int(v) for v in A[1].split('x')); out = os.path.join(HERE, 'pass', A[3]); os.makedirs(out, exist_ok=True)
s = fresh(size, int(A[2]), look='None'); s4.build(); r = s.render; r.use_persistent_data = True; L = bpy.context.view_layer; x = L.aovs.add(); x.name = 'flat'; x.type = 'COLOR'; L.use_pass_position = L.use_pass_normal = L.use_pass_z = True; s.cycles.max_bounces = 3
im = r.image_settings; im.media_type = 'MULTI_LAYER_IMAGE'; im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32'; tmp = os.path.join(out, 'part%s.exr' % a); r.filepath = tmp
for f in range(int(a), int(b or a) + 1, int(st or 1)):
    s4.pose(f / 30); s.frame_current = f; r.resolution_x, r.resolution_y = size; s.cycles.samples = int(A[2]); s.cycles.use_denoising = True; s.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'; s.cycles.filter_width = 1.5; bpy.ops.render.render(write_still=True); e = exr(tmp)
    def g(p, c): return next(v for k, v in e.items() if p in k and k.endswith('.' + c))
    lum = g('Combined', 'R').astype(np.float16)
    r.resolution_x, r.resolution_y = size[0] * 2, size[1] * 2; s.cycles.samples = 1; s.cycles.use_denoising = False; s.cycles.pixel_filter_type = 'BOX'; s.cycles.filter_width = .01; bpy.ops.render.render(write_still=True); e = exr(tmp)
    fl = np.stack([next(v for k, v in e.items() if 'flat' in k and k.endswith('.' + c)) for c in 'RGB'], -1); pos = np.stack([g('Position', c) for c in 'XYZ'], -1); z = next(v for k, v in e.items() if 'Depth' in k)
    np.savez(os.path.join(out, f'{f:04d}.npz'), lum=lum, flat=fl.astype(np.float32), pos=pos[..., :2].astype(np.float32), z=np.minimum(z, 1e5).astype(np.float32), nz=(g('Normal', 'Z') * 127).astype(np.int8), cam=np.array(s.camera.matrix_world), lens=s.camera.data.lens)
print('SS note passes done', flush=True)
