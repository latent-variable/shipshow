import cv2, numpy as np, sys, glob
f = sorted(glob.glob(sys.argv[1] + '/*.png')); c = int(sys.argv[3]); w = int(sys.argv[4]); im = [cv2.resize(cv2.imread(x), (w, w * 9 // 16), interpolation=cv2.INTER_AREA) for x in f]
while len(im) % c: im.append(im[0] * 0)
cv2.imwrite(sys.argv[2], np.vstack([np.hstack(im[i:i + c]) for i in range(0, len(im), c)]))
