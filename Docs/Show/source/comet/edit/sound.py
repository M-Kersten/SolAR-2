"""Small tools for sound: numpy and ffmpeg only"""
import subprocess, numpy as np
SR = 48000
def load(path, speed=1.0, chans=2):
    f = [] if abs(speed - 1) < 1e-3 else ["-af", f"asetrate={int(SR * speed)},aresample={SR}"]
    pre = [] if not f else ["-af", f"aresample={SR},asetrate={int(SR * speed)},aresample={SR}"]
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", path, *pre, "-ac", str(chans), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(b, "<f4").reshape(-1, chans).astype("f4")
def save(path, x):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", str(x.shape[1]), "-i", "-", "-c:a", "pcm_s24le", path], input=x.astype("<f4").tobytes(), check=True)
def response(freqs, points):
    """A curve through (Hz, dB) points"""
    f = np.log(np.maximum(freqs, 1)); return 10 ** (np.interp(f, np.log([p[0] for p in points]), [p[1] for p in points]) / 20)
def size(n):
    best = 1 << int(np.ceil(np.log2(n)))
    for a in (3, 5, 9, 15):
        m = a
        while m < n: m *= 2
        best = min(best, m)
    return best
def eq(x, points):
    n = size(len(x) + 4096); X = np.fft.rfft(x, n, axis=0); X *= response(np.fft.rfftfreq(n, 1 / SR), points)[:, None]; return np.fft.irfft(X, n, axis=0)[:len(x)].astype("f4")
def biquad(b, a, w): z = np.exp(-1j * w); return (b[0] + b[1] * z + b[2] * z * z) / (a[0] + a[1] * z + a[2] * z * z)
def weigh(x):
    """The K curve of ITU-R BS.1770: how loud people hear it"""
    n = size(len(x) + 4096); w = 2 * np.pi * np.fft.rfftfreq(n, 1 / SR) / SR
    H = biquad((1.53512485958697, -2.69169618940638, 1.19839281085285), (1, -1.69065929318241, .73248077421585), w) * biquad((1, -2, 1), (1, -1.99004745483398, .99007225036621), w)
    return np.fft.irfft(np.fft.rfft(x, n, axis=0) * H[:, None], n, axis=0)[:len(x)]
def blocks(x, length=.4, step=.1):
    """Loudness in LUFS of pieces of length seconds"""
    y = (weigh(x) ** 2).sum(1); c = np.concatenate([[0], np.cumsum(y, dtype="f8")]); L, S = int(length * SR), int(step * SR); i = np.arange(0, max(len(x) - L, 0) + 1, S); return -.691 + 10 * np.log10(np.maximum((c[np.minimum(i + L, len(x))] - c[i]) / L, 1e-12))
def lufs(x):
    if len(x) < .4 * SR: x = np.pad(x, ((0, int(.4 * SR) - len(x)), (0, 0)))
    b = blocks(x); p = 10 ** (b / 10); k = b > -70
    if not k.any(): return -70.
    k &= b > 10 * np.log10(p[k].mean()) - 10; return float(10 * np.log10(p[k].mean()))
def loudest(x, length=.1): 
    L = int(length * SR); x = np.pad(x, ((0, L), (0, 0))); return float(blocks(x, length, length / 4).max())
def envelope(x, hop=96):
    n = len(x) // hop + 1; y = np.pad(np.abs(x).max(1), (0, n * hop - len(x))).reshape(n, hop); return np.sqrt((y ** 2).mean(1))
def follow(v, up, down):
    """A meter that rises and falls at its own pace; up and down in steps"""
    out = np.empty(len(v)); s = float(v[0]); a, b = np.exp(-1 / up), np.exp(-1 / down)
    for i, q in enumerate(v.tolist()): s = q + (s - q) * (a if q > s else b); out[i] = s
    return out
def compress(x, over=-22, ratio=2.5, up=.004, down=.13, hop=96):
    e = follow(envelope(x, hop), up * SR / hop, down * SR / hop); d = 20 * np.log10(np.maximum(e, 1e-6)); g = -np.maximum(d - over, 0) * (1 - 1 / ratio); return x * (10 ** (np.interp(np.arange(len(x)), np.arange(len(g)) * hop + hop / 2, g) / 20))[:, None].astype("f4")
def fade(x, a, b):
    n = len(x); x = x.copy(); i, o = min(int(a * SR), n), min(int(b * SR), n)
    if i: x[:i] *= (np.sin(np.linspace(0, np.pi / 2, i)) ** 2)[:, None]
    if o: x[-o:] *= (np.cos(np.linspace(0, np.pi / 2, o)) ** 2)[:, None]
    return x
def pan(x, p):
    """-1 = left, 1 = right, as loud everywhere"""
    a = (p + 1) * np.pi / 4; return x * np.array([np.cos(a), np.sin(a)], "f4") * 2 ** .5
def put(bus, x, t):
    i = int(round(t * SR)); j = 0
    if i < 0: j, i = -i, 0
    n = min(len(x) - j, len(bus) - i)
    if n > 0: bus[i:i + n] += x[j:j + n]
def room(x, wet=-20, long=.34, seed=1, low=220, high=5200):
    r = np.random.default_rng(seed); n = int(long * 1.5 * SR); t = np.arange(n) / SR; ir = r.normal(0, 1, (n, 2)) * np.exp(-6.9 * t / long)[:, None]; ir[:int(.007 * SR)] = 0; ir = eq(ir, [(20, -60), (low, 0), (high, 0), (16000, -30)]); ir /= np.sqrt((ir ** 2).sum(0)); m = size(len(x) + n); return np.fft.irfft(np.fft.rfft(x, m, axis=0) * np.fft.rfft(ir, m, axis=0), m, axis=0)[:len(x)].astype("f4") * 10 ** (wet / 20)
def limit(x, top=-1.2, ahead=.004, down=.09):
    """No peak above top dB, also not between the samples (checked at four times the rate)"""
    n = len(x); hop = 32; up = np.zeros(n // hop + 1)
    for s in range(0, n, SR * 20):
        a, b = max(0, s - 256), min(n, s + SR * 20 + 256); y = x[a:b]; m = len(y); Y = np.fft.rfft(y, axis=0); z = np.abs(np.fft.irfft(np.concatenate([Y, np.zeros((m * 2 + 1 - len(Y), y.shape[1]))]), m * 4, axis=0)).max(1) * 4; z = z[(s - a) * 4:(min(n, s + SR * 20) - a) * 4]; k = len(z) // (hop * 4); q = z[:k * hop * 4].reshape(k, -1).max(1); up[s // hop:s // hop + k] = q
        if len(z) % (hop * 4): up[s // hop + k] = z[k * hop * 4:].max()
    need = np.minimum(1, 10 ** (top / 20) / np.maximum(up, 1e-9)); w = int(ahead * SR / hop) + 1; pad = np.pad(need, w, constant_values=1); low = np.min(np.stack([pad[i:i + len(need)] for i in range(2 * w + 1)]), 0)
    g = 1 - follow(1 - low, 1.2, down * SR / hop); g = np.minimum(g, low + (g - low) * .15); g = np.convolve(np.pad(g, 1, mode="edge"), [.25, .5, .25], "valid"); g = np.minimum(g, need); return x * np.interp(np.arange(n), np.arange(len(g)) * hop + hop / 2, g)[:, None].astype("f4"), float(-20 * np.log10(g.min()))
