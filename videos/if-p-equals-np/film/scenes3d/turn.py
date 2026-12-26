"""Clay and noir looks at the head from several sides."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
a = sys.argv[sys.argv.index('--') + 1:]
noir = 'noir' in a; clay = 'clay' in a
fresh((700, 800) if not noir else (900, 1000), 64)
head(CM, gaze=(0, -4), clay=clay, who=a[0])
views = {'f': 0, 'q': 38, 's': 90, 'k': -38}
if noir: area((-.9, -.55, .35), (0, 0, 0), .25, 9, COLD); area((.7, .5, .2), (0, 0, 0), .2, 9, WARM)
else: area((-.8, -1.2, 1.0), (0, 0, 0), .5, 26, (1, .95, .9)); area((1.4, -.6, .1), (0, 0, 0), 1, 5, (.8, .9, 1)); area((.3, 1.3, .8), (0, 0, 0), .6, 14)
for k in views:
    t = math.radians(views[k]); cam = camera((1.25 * math.sin(t), -1.25 * math.cos(t), -.01), (0, .015, -.02), 125)
    save(f'prev/{"n" if noir else "h"}-{k}.png')
