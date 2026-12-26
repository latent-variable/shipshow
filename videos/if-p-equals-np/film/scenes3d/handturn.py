import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *; import json
fresh((800, 560), 48)
n = sys.argv[-1]; sk = mat('skin', vcol=True, rough=.45, spec=.4, sss=.003, bump=.12, bscale=6)
npz('Hand', f'hand-{n}.npz', sk, 'skin', M=CM); ring(json.load(open(HERE + f'/mesh/hand-{n}.json')), CM)
area((.3, .4, .5), (.08, 0, 0), .15, 5); area((-.2, -.5, .1), (.08, 0, 0), .5, 1.5, COLD)
for k, at in dict(a=(.55, -.35, .25), b=(.1, 0, .7), c=(.3, .6, .22), d=(.7, .1, .1)).items():
    camera(at, (.07, 0, -.02), 75); save(f'prev/hd-{k}.png')
