"""glide, with bad frames of the clip replaced by what lies between their neighbours. args: as glide, and mend [frame, ...]"""
import numpy as np
from shots import glide


class Shot(glide.Shot):
    def src(self, k):
        if k not in self.a["mend"]: return super().src(k)
        a, b = super().src(k - 1), super().src(k + 1); return ((a.astype("f4") + b.astype("f4")) / 2).astype("u1")
