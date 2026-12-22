# Copy-ready DSP recipes (numpy + scipy only)

All snippets assume `SR = 44100`, `x` = float64 numpy array.

## BS.1770-4 integrated loudness (correct: channels SUMMED)

```python
from scipy.signal import lfilter
import numpy as np

def integrated_lufs(L, R, sr=44100):
    b1 = [1.53512485958697, -2.69169618940638, 1.19839281085285]
    a1 = [1.0, -1.69065929318241, 0.73248077421585]
    b2 = [1.0, -2.0, 1.0]
    a2 = [1.0, -1.99004745483398, 0.99007225036621]
    y  = lfilter(b1, a1, lfilter(b2, a2, L))
    y2 = lfilter(b1, a1, lfilter(b2, a2, R))
    blk, step = int(0.400 * sr), int(0.100 * sr)
    n = min(len(y), len(y2))
    ms = [ (np.sum(y[i:i+blk]**2) + np.sum(y2[i:i+blk]**2)) / blk
           for i in range(0, n - blk, step) ]
    z = 10*np.log10(np.array(ms) + 1e-30)
    g1 = z[z > -70.0]
    thr = 10*np.log10(np.mean(10**(g1/10.0))) - 10.0
    g2 = g1[g1 > thr]
    return 10*np.log10(np.mean(10**(g2/10.0))) - 0.691
```

Cross-check against `ffmpeg -i f.wav -af ebur128=peak=true -f null -`: agreement within 0.2 LU
is normal; a 3 dB gap means you averaged instead of summed.

## Vectorised look-ahead limiter (sliding max/min via sparse-table doubling)

```python
def _sliding_extreme(x, w, mode="max"):
    k = max(1, int(w)); fn = np.maximum if mode == "max" else np.minimum
    levels, j = [x], 1
    while (1 << j) <= k:
        prev = levels[-1]; sh = 1 << (j - 1)
        s = np.empty_like(prev); s[:-sh] = prev[sh:]; s[-sh:] = prev[-1]
        levels.append(fn(prev, s)); j += 1
    p = len(levels) - 1; res = levels[p]; q = k - (1 << p)
    if q > 0:
        s = np.empty_like(res); s[:-q] = res[q:]; s[-q:] = res[-1]
        res = fn(res, s)
    return res

def limiter(L, R, ceiling_db=-1.0, lookahead_ms=4.0, release_ms=140.0, sr=44100):
    ceil = 10 ** (ceiling_db / 20.0)
    peak = np.maximum(np.abs(L), np.abs(R))
    la = max(1, int(lookahead_ms * sr / 1000))
    pmax = _sliding_extreme(peak, la, "max")
    r = np.minimum(1.0, ceil / np.maximum(pmax, 1e-12))
    rel = max(2, int(release_ms * sr / 1000))
    g = _sliding_extreme(r[::-1], rel, "min")[::-1]        # hold, then release
    k = max(3, int(0.002 * sr) | 1); ker = np.hanning(k); ker /= ker.sum()
    from scipy.signal import fftconvolve
    g = np.minimum(fftconvolve(g, ker, mode="same"), r)    # smooth, never overshoot
    return L * g, R * g, 20*np.log10(np.min(r) + 1e-12)
```

~2 s for 9.2 M samples. A sample-by-sample Python loop is 100x slower.

## True-peak ceiling: polyphase soft clip

```python
from scipy.signal import upfirdn, firwin
OS = 4
H_UP = firwin(96, 1.0 / (2 * OS), window=("kaiser", 8.0), fs=1.0) * OS
H_DN = firwin(96, 1.0 / (2 * OS), window=("kaiser", 8.0), fs=1.0)
DELAY = 24            # measured net delay of up->down, in original samples

def soft_knee(u):     # linear < 0.5, saturates at 1.5 -> output never exceeds +/-1
    a = np.abs(u)
    return np.where(a <= 0.5, u, np.where(a >= 1.5, np.sign(u),
                    np.sign(u) * (1.0 - 0.5 * (1.5 - a) ** 2)))

def soft_clip_tp(x, tp_dbfs=-1.0):
    ceil = 10 ** (tp_dbfs / 20.0)
    y = soft_knee(upfirdn(H_UP, x, up=OS) / ceil) * ceil
    z = upfirdn(H_DN, y, down=OS)[DELAY:]
    return np.concatenate([z, np.zeros(len(x) - len(z))])[:len(x)]

def true_peak_db(L, R, block=1 << 16, overlap=2048):
    def one(x):
        best = 0.0
        for a in range(0, len(x), block - overlap):
            seg = x[a:a + block]
            if len(seg) < 128: break
            best = max(best, float(np.max(np.abs(upfirdn(H_UP, seg, up=OS)))))
            if a + block >= len(x): break
        return 20 * np.log10(best + 1e-12)
    return max(one(L), one(R))
```

Whole-file FFT zero-padding for the same job took 82 s per call and gigabytes of RAM; the
polyphase version measures the whole track in 0.6 s.

## Glue compressor (one-pole detector, stereo linked)

```python
def compressor(L, R, thr_db=-18.0, ratio=3.5, tau_ms=45.0, makeup_db=6.0, sr=44100):
    a = float(np.exp(-1.0 / (tau_ms * sr / 1000.0)))
    e = np.maximum(lfilter([1.0 - a], [1.0, -a], np.maximum(np.abs(L), np.abs(R))), 1e-9)
    over = np.maximum(e / (10 ** (thr_db / 20.0)), 1.0)
    g = (over ** (1.0 / ratio - 1.0)) * (10 ** (makeup_db / 20.0))   # <-- 1/ratio - 1, NOT 1 - 1/ratio
    return L * g, R * g
```

## Octave-band power tilt (match a reference's spectrum)

```python
BANDS = [(31.5,63),(63,125),(125,250),(250,500),(500,1000),
         (1000,2000),(2000,4000),(4000,8000),(8000,16000)]
nf = 8192; fr = np.fft.rfftfreq(nf, 1/44000); win = np.hanning(nf)
acc = np.zeros(len(fr)); cnt = 0
for i in range(0, len(m) - nf, nf):
    acc += np.abs(np.fft.rfft(m[i:i+nf] * win)) ** 2; cnt += 1
acc /= cnt
db = [10*np.log10(acc[(fr>=lo)&(fr<hi)].sum() + 1e-30) for lo, hi in BANDS]
print([round(v - db[0], 1) for v in db])       # all bands relative to 31.5-63 Hz
```

Then apply `x + g*bandpass(x, fc, Q)` (presence) and `x + g*highpass(x, fc)` (air) and re-measure
until every band is within ~2 dB of the reference.

## Tempo comb (prove the BPM of a finished render)

```python
env = np.abs(sosfilt(butter(4, [40, 110], btype="band", fs=sr, output="sos"), mono))
env = np.convolve(env, np.ones(int(0.005*sr))/int(0.005*sr), mode="same")
for bpm in np.arange(100, 170, 0.05):
    spb = 60.0/bpm
    # coarse offset search, score = mean envelope on the beat grid
```

The winning BPM, not the nominal one, is what goes in the write-up.
