"""Split a Blender scene into what an illustrator needs: one light at a time, and what each pixel is and which way it faces."""
from bl import *
import OpenImageIO as oiio


def exr(path):
    i = oiio.ImageInput.open(path); out = {}
    while True:
        s = i.spec(); a = i.read_image(i.current_subimage(), 0, 0, s.nchannels, 'float')
        for k, n in enumerate(s.channelnames): out[n if n not in out else n + '_'] = a[..., k]
        if not i.seek_subimage(i.current_subimage() + 1, 0): break
    i.close(); return out


def split(out, sets, size=(1920, 1080), samples=128, hide=(), extra=None):
    """sets: name -> list of lights (objects or emissive things). extra: a second data pass of other objects by name."""
    s = bpy.context.scene; r = s.render; out = os.path.join(HERE, 'pass', out); os.makedirs(out, exist_ok=True)
    im = r.image_settings; tmp = os.path.join(out, 'part.exr'); res = {}
    every = [o for v in sets.values() for o in v]; bg = s.world.node_tree.nodes['Background'].inputs[1]; bgw = bg.default_value
    for o in hide: o.hide_render = True
    r.resolution_x, r.resolution_y = size; s.cycles.samples = samples
    im.media_type = 'IMAGE'; im.file_format = 'OPEN_EXR'; im.color_mode = 'RGB'; im.color_depth = '16'; r.filepath = tmp
    for name, on in sets.items():
        for o in every: o.hide_render = o not in on
        bg.default_value = bgw if name == 'sky' else 0
        bpy.ops.render.render(write_still=True); e = exr(tmp); res['L_' + name] = np.stack([e[c] for c in 'RGB'], -1).astype(np.float16)
    for o in every: o.hide_render = False
    things = [o for o in s.objects if o.type in ('MESH', 'FONT', 'CURVE') and not o.hide_render]
    for i, o in enumerate(things): o.pass_index = i + 1
    L = bpy.context.view_layer; L.use_pass_normal = L.use_pass_object_index = L.use_pass_z = L.use_pass_position = True
    s.cycles.samples = 1; s.cycles.use_denoising = False; s.cycles.use_adaptive_sampling = False; r.filter_size = 0; s.cycles.pixel_filter_type = 'BOX'; s.cycles.filter_width = .01
    im.media_type = 'MULTI_LAYER_IMAGE'; im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32'; r.resolution_x, r.resolution_y = size[0] * 2, size[1] * 2
    dof = s.camera.data.dof.use_dof; s.camera.data.dof.use_dof = False
    def data(tag):
        bpy.ops.render.render(write_still=True); e = exr(tmp)
        def g(p, c): return next(v for k, v in e.items() if p in k and k.endswith('.' + c))
        res['id' + tag] = np.rint(g('Object Index', 'X') if any('Object Index' in k for k in e) else g('IndexOB', 'X')).astype(np.uint16)
        res['nrm' + tag] = np.stack([g('Normal', c) for c in 'XYZ'], -1).astype(np.float16)
        res['pos' + tag] = np.stack([g('Position', c) for c in 'XYZ'], -1).astype(np.float32)
        z = [v for k, v in e.items() if 'Depth' in k]; res['z' + tag] = z[0].astype(np.float32)
    data('')
    if extra:
        for o in things: o.hide_render = True
        ex = [o for o in s.objects if o.name in extra]
        for i, o in enumerate(ex): o.hide_render = False; o.pass_index = i + 1
        data('_x')
    cam = s.camera; mw = np.array(cam.matrix_world)
    res['cam'] = mw; res['names'] = np.array([''] + [o.name for o in things]); res['tags'] = np.array([''] + [o.get('paint', '') for o in things])
    np.savez_compressed(os.path.join(out, 'split.npz'), **res); print('SS split', out, list(res))
