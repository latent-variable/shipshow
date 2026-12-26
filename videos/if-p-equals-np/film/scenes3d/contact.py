import cv2, numpy as np, sys
def sheet(pat, out, w, gray=False, cols=2):
    im = [cv2.resize(cv2.imread(pat % i), (w, w * 9 // 16), interpolation=cv2.INTER_AREA) if cv2.imread(pat % i) is not None else np.zeros((w * 9 // 16, w, 3), np.uint8) for i in range(1, 7)]
    if gray: im = [cv2.cvtColor(cv2.cvtColor(i, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR) for i in im]
    im = [cv2.copyMakeBorder(i, 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=(60, 60, 60)) for i in im]
    cv2.imwrite(out, np.vstack([np.hstack(im[r * cols:r * cols + cols]) for r in range(6 // cols)]))
if __name__ == '__main__': sheet(sys.argv[1], sys.argv[2], int(sys.argv[3]), 'gray' in sys.argv)
