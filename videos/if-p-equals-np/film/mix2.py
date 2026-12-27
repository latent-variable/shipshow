"""The darker voice chain used by the film mix."""
import numpy as np
from scipy.signal import butter, sosfiltfilt
from sound import R, db, bp, hp, level, room

def shelf(x, f, g, high=False):                       # a first-order shelf, by adding or taking the band
    y = sosfiltfilt(butter(1, f, "high" if high else "low", fs=R, output="sos"), x, axis=0)
    return x + (db(g) - 1) * y

def env(x, hz):
    return np.sqrt(sosfiltfilt(butter(1, hz, "low", fs=R, output="sos"), (x ** 2).mean(1)).clip(1e-10))

def dark(x):
    """Close to the microphone: chest up, glare down, soft valve warmth, light levelling, s-sounds held."""
    x = hp(level(x, -20.), 55)
    x = shelf(x, 170, 3.0); x = x - .22 * bp(x, 280, 520) ; x = shelf(x, 5200, -3.0, True)
    s = bp(x, 5000, 9500); e = env(s, 60); x = x - s * (1 - np.minimum(1, db(-38) / e))[:, None] * .7
    e = env(x, 18); x = level(x * np.minimum(1, db(-22) / e)[:, None] ** .33, -20.)
    w = np.tanh(x * 2.2) / 2.2; x = level(.65 * x + .35 * w, -17.)
    return room(x, .28, .055, 2400, 5)
