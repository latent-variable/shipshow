import cv2,numpy as np,sys
n=sys.argv[1]; cv2.imwrite(f'prev/{n}.png',np.hstack([cv2.imread(f'prev/{n}-{k}.png') for k in sys.argv[2]]))
