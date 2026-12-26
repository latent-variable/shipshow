"""python3 strip.py out.jpg frames width clip...   an even strip of frames from each clip, with its times"""
import sys, cv2, numpy as np
o, n, W = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); R = []
for p in sys.argv[4:]:
    v = cv2.VideoCapture(p); N = int(v.get(7)); print(p, N, v.get(5), int(v.get(3)), int(v.get(4))); r = []
    for k in range(n):
        i = int(k * (N - 2) / max(1, n - 1)); v.set(1, i); f = v.read()[1]
        f = cv2.resize(f, (W, W * 9 // 16), interpolation=3); cv2.putText(f, f"{i / v.get(5):.1f}", (5, 15), 0, .45, (0, 255, 255), 1); r.append(f)
    R.append(np.hstack(r))
cv2.imwrite(o, np.vstack(R))
