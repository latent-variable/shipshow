"""The darker voice chain and a score that breathes: loud in the rests, under him when he speaks. Used by the audition first."""
import numpy as np
from scipy.signal import butter, sosfiltfilt, sosfilt
from sound import R, db, bp, lp, hp, level, load, room, fade, limit
rng = np.random.default_rng(7)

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

def score(m, v, rest=-20., under=-28.):
    """m at 'rest' LUFS where nobody talks, eased to 'under' while he does; a hole at the voice's own pitch range while he speaks."""
    m = level(m, rest); e = env(v, 3); t = np.clip((20 * np.log10(e) + 46) / 14, 0, 1)
    t = sosfiltfilt(butter(1, .7, "low", fs=R, output="sos"), t).clip(0, 1)[:, None]
    return (m - .45 * t * bp(m, 400, 3200)) * db((under - rest) * t)

def talk(v):
    """0 where he rests, 1 where he speaks, eased: down in a third of a second, back up slowly."""
    t = np.clip((20 * np.log10(env(v, 3)) + 46) / 14, 0, 1)
    k = R // 100; q = t[::k].copy(); a, b = np.exp(-1 / 30.), np.exp(-1 / 110.); y = q[0]
    for i, z in enumerate(q):
        y = z + (y - z) * (a if z > y else b); q[i] = y
    return np.interp(np.arange(len(t)), np.arange(len(q)) * k, q)[:, None]

def blend(v, m, e, rest=-20., under=-30., fx_under=-9.):
    """One thing at a time under him. The score gives way to a loud effect; both give way to the voice, most of all in his own range."""
    t = talk(v); m = level(m, rest)
    le = env(e, 1.5); lm = env(m, 1.5); busy = np.clip((20 * np.log10(le / lm) + 9) / 12, 0, 1)
    busy = sosfiltfilt(butter(1, .8, "low", fs=R, output="sos"), busy).clip(0, 1)[:, None]
    m = m * db(-11 * busy) * db((under - rest) * t); m = m - .6 * t * bp(m, 250, 3800)
    e = e * db(fx_under * t); e = e - .6 * t * bp(e, 250, 3800)
    return m, e
