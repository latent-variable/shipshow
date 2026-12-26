"""oilpass.py SHOT FRAMES WxH SAMPLES OUT [EXPOSURE]: colour and data passes for the painter."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *; import s2, blender_passes as bp
A = sys.argv[sys.argv.index('--') + 1:]; size = tuple(int(v) for v in A[2].split('x')); a, _, b = A[1].partition('-'); b, _, st = (b or a).partition('/')
s = fresh(size, int(A[3]), float(A[5]) if len(A) > 5 else 0); s2.BUILD[A[0]](); s.render.use_persistent_data = True; s.cycles.adaptive_threshold = .04; pose = s2.POSE[A[0]]
def on(sc, *_): pose(sc.frame_current / 30)
bpy.app.handlers.frame_change_pre.append(on); out_ = os.path.join(HERE, 'pass', A[4]); bp.render(out_, range(int(a), int(b) + 1, int(st or 1)), size, (size[0] * 4 // 3, size[1] * 4 // 3)); print('SS', A[0], 'passes done', flush=True)
