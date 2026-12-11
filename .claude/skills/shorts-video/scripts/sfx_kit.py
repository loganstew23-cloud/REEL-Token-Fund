"""Procedural SFX kit (numpy/scipy, no samples): build a per-video SFX bed from timed events.
usage (in out/<slug>/sfx.py):
    import sys; sys.path.insert(0, 'scripts'); from sfx_kit import Bed
    b = Bed(54.4); b.bell(2.0); b.rewind(2.6, 4.6); b.coo(52.95); b.save('out/<slug>/sfx.wav')
warp=f maps every event time (Bed(dur, warp=from_json('warp.json'))).
Sounds: hit, click, tick_bed, bell (+reverse), alarm, rewind (tape warble), tape_stop, glitch, whoosh, scribble, plop,
steps, zap, pop, ding, cuckoo, womp, wind, chain, flaps, coo, clank, creak, heartbeat, crumbs, chirps, page, scrape, sparkle.
"""
import wave, numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
def _bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype='band', fs=SR, output='sos'), x)
def _lp(x, f): return sosfilt(butter(2, f, fs=SR, output='sos'), x)
def _hp(x, f): return sosfilt(butter(2, f, btype='high', fs=SR, output='sos'), x)

class Bed:
    def __init__(self, dur, seed=7, warp=None):
        self.warp = warp or (lambda x: x)  # optional time map (e.g. events authored on an older voice take)
        self.N = int(SR * dur); self.s = np.zeros(self.N); self.r = np.random.default_rng(seed); self.t = np.arange(self.N) / SR
    def add(self, at, w, amp=1.0):
        i = int(self.warp(at) * SR)
        if i >= self.N or i + len(w) <= 0: return
        if i < 0: w = w[-i:]; i = 0
        n = min(len(w), self.N - i); self.s[i:i + n] += w[:n] * amp
    def _tt(self, d): return np.arange(int(d * SR)) / SR
    def noise(self, d): return self.r.standard_normal(int(d * SR))
    # --- primitives ---
    def hit(self, at, f0=120, d=0.4, amp=0.8, noise=0.4, decay=10):
        tt = self._tt(d); w = (np.sin(2 * np.pi * f0 * tt * (1 - 0.4 * tt / d)) * (1 - noise) + self.noise(d) * noise) * np.exp(-tt * decay); self.add(at, w, amp)
    def click(self, at, amp=0.5, f=2500):
        tt = self._tt(0.04); self.add(at, _bp(self.noise(0.04), f * 0.6, min(f * 1.6, 20000)) * np.exp(-tt * 160) * 3, amp)
    def tick_bed(self, a, b, every=1.0, amp=0.2, tock=True):
        k = 0; x = a
        while x < b: self.click(x, amp * (1 if k % 2 or not tock else 0.75), 3200 if k % 2 else 2200); x += every; k += 1
    def bell(self, at, f=110, d=4.0, amp=1.0, reverse=False):
        tt = self._tt(d); parts = [(1, 1), (2.0, .5), (2.76, .35), (5.4, .2), (8.9, .1), (0.5, .4)]
        w = sum(a * np.sin(2 * np.pi * f * m * tt) * np.exp(-tt * (0.9 + m * 0.35)) for m, a in parts) * (1 - np.exp(-tt * 600))
        if reverse: w = w[::-1] * np.minimum(1, (d - tt[::-1]) / 0.02)[::-1]
        self.add(at - (d if reverse else 0), w / 2, amp)
    def alarm(self, a, b, amp=0.35):
        tt = self._tt(b - a); w = np.sign(np.sin(2 * np.pi * 2300 * tt)) * 0.3 * (np.sin(2 * np.pi * 22 * tt) > 0) * (np.sin(2 * np.pi * 3 * tt) > -0.3); self.add(a, _bp(w, 1500, 6000), amp)
    def whoosh(self, at, d=0.6, amp=0.5, lo=300, hi=3000, up=True):
        n = self.noise(d); tt = self._tt(d); env = np.sin(np.pi * tt / d) ** 2; k = tt / d if up else 1 - tt / d
        w = _bp(n, lo, hi) * env * (0.6 + 0.8 * k); self.add(at, w, amp)
    def rewind(self, a, b, amp=0.6):
        """VHS rewind: fast chattering gibberish (squeaky formant blips) + tape hiss + rising motor whine."""
        d = b - a; tt = self._tt(d); env = np.minimum(1, tt / 0.15) * np.minimum(1, (d - tt) / 0.2)
        f = 900 + 600 * np.sin(2 * np.pi * 13 * tt) + 400 * np.sin(2 * np.pi * 7.3 * tt + 1); ph = np.cumsum(f) / SR
        chat = np.sin(2 * np.pi * ph) * (0.5 + 0.5 * np.sin(2 * np.pi * 17 * tt)) ** 2
        hiss = _bp(self.noise(d), 3000, 12000) * 0.25; whine = np.sin(2 * np.pi * np.cumsum(1800 + 900 * tt / d) / SR) * 0.12
        self.add(a, (chat * 0.5 + hiss + whine) * env, amp)
    def tape_stop(self, at, d=0.45, f0=220, amp=0.5):
        tt = self._tt(d); f = f0 * (1 - tt / d) ** 2; w = np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * (1 - tt / d); self.add(at, _lp(w, 2000), amp)
    def glitch(self, a, b, amp=0.45):
        d = b - a; n = int(d * SR); w = np.zeros(n); i = 0
        while i < n: L = int(self.r.uniform(0.01, 0.05) * SR); seg = np.sign(np.sin(2 * np.pi * self.r.uniform(200, 3000) * np.arange(L) / SR)) * self.r.uniform(0.2, 1); w[i:i + L] = seg[:max(0, min(L, n - i))]; i += L + int(self.r.uniform(0, 0.03) * SR)
        self.add(a, _lp(w, 6000), amp)
    def scribble(self, a, b, amp=0.25):
        d = b - a; tt = self._tt(d); env = (0.5 + 0.5 * np.sin(2 * np.pi * 7 * tt)) * np.minimum(1, (d - tt) / 0.05); self.add(a, _bp(self.noise(d), 2500, 7000) * env, amp)
    def plop(self, at, amp=0.4, f=180):
        tt = self._tt(0.12); w = np.sin(2 * np.pi * np.cumsum(f * (1 + 2.5 * np.exp(-tt * 40))) / SR) * np.exp(-tt * 30); self.add(at, w, amp)
    def steps(self, a, b, rate=2.0, amp=0.3, heavy=False):
        x = a
        while x < b: self.hit(x, 90 if heavy else 160, 0.12, amp, 0.7, 40); x += 1 / rate
    def zap(self, a, b, amp=0.35):
        d = b - a; tt = self._tt(d); w = np.sign(np.sin(2 * np.pi * 120 * tt)) * 0.4 + _hp(self.noise(d), 3000) * (self.r.random(len(tt)) < 0.3) * 0.6; self.add(a, w * np.minimum(1, (d - tt) / 0.05), amp)
    def pop(self, at, amp=0.7):
        self.hit(at, 400, 0.15, amp, 0.6, 30); self.click(at, amp * 0.6, 1800)
    def ding(self, at, f=1760, amp=0.4):
        tt = self._tt(1.2); w = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 2.7 * tt)) * np.exp(-tt * 3.5); self.add(at, w, amp)
    def cuckoo(self, at, amp=0.4, f=660):
        for k, ff in enumerate((f, f * 0.8)):
            tt = self._tt(0.22); w = (np.sin(2 * np.pi * ff * tt) + 0.2 * np.sin(4 * np.pi * ff * tt)) * np.minimum(1, tt / 0.01) * np.exp(-tt * 6); self.add(at + k * 0.28, w, amp)
    def womp(self, at, amp=0.4):
        for k, f in enumerate((233, 220, 207, 185)):
            d = 0.6 if k == 3 else 0.32; tt = self._tt(d); vib = 1 + (0.02 * np.sin(2 * np.pi * 6 * tt) if k == 3 else 0)
            w = np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(f * vib) / SR)) * np.minimum(1, tt / 0.03) * np.minimum(1, (d - tt) / 0.08); self.add(at + k * 0.33, _lp(w, 1500), amp)
    def wind(self, a, b, amp=0.25):
        d = b - a; tt = self._tt(d); env = np.minimum(1, tt / 0.4) * np.minimum(1, (d - tt) / 0.4) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * tt)); self.add(a, _bp(self.noise(d), 200, 900) * env, amp)
    def chain(self, a, b, amp=0.25):
        x = a
        while x < b: self.click(x, amp * self.r.uniform(0.4, 1), self.r.uniform(2500, 5000)); x += self.r.uniform(0.05, 0.2)
    def flaps(self, a, b, rate=9, amp=0.35):
        x = a
        while x < b: tt = self._tt(0.07); self.add(x, _bp(self.noise(0.07), 300, 2500) * np.sin(np.pi * tt / 0.07), amp); x += 1 / rate
    def coo(self, at, amp=0.7, f=330):
        """pigeon coo: 'hoo-OOO-hoo' throaty tone with formant and vibrato."""
        segs = [(0.0, 0.18, f * 0.95, 0.6), (0.2, 0.45, f * 1.08, 1.0), (0.68, 0.25, f * 0.9, 0.7)]
        for s0, d, ff, a in segs:
            tt = self._tt(d); fr = ff * (1 + 0.03 * np.sin(2 * np.pi * 9 * tt)) * (1 + 0.06 * np.sin(np.pi * tt / d)); ph = np.cumsum(fr) / SR
            w = np.sin(2 * np.pi * ph) + 0.5 * np.sin(4 * np.pi * ph) + 0.25 * np.sin(6 * np.pi * ph); w = _bp(w, 200, 1400) * np.sin(np.pi * tt / d) ** 1.5
            self.add(at + s0, w, amp * a)
    def clank(self, at, amp=0.4, f=380):
        tt = self._tt(0.5); w = sum(np.sin(2 * np.pi * f * m * tt) * np.exp(-tt * (8 + m * 4)) for m in (1, 2.3, 3.9)) + self.noise(0.5) * np.exp(-tt * 40) * 0.5; self.add(at, w / 2, amp)
    def creak(self, a, b, amp=0.3, f=90):
        d = b - a; tt = self._tt(d); pulses = (np.sin(2 * np.pi * (f + 30 * np.sin(2 * np.pi * 1.3 * tt)) * tt) > 0.9).astype(float); self.add(a, _bp(pulses, 300, 3000) * np.minimum(1, tt / 0.1) * np.minimum(1, (d - tt) / 0.1), amp)
    def heartbeat(self, a, b, bpm=90, amp=0.5):
        x = a
        while x < b: self.hit(x, 55, 0.2, amp, 0.1, 18); self.hit(x + 0.18, 50, 0.2, amp * 0.7, 0.1, 18); x += 60 / bpm
    def crumbs(self, at, d=0.6, amp=0.25):
        for _ in range(18): self.click(at + self.r.uniform(0, d), amp * self.r.uniform(0.3, 1), self.r.uniform(3000, 7000))
    def chirps(self, a, b, amp=0.18):
        x = a
        while x < b:
            tt = self._tt(0.09); f0 = self.r.uniform(2800, 4200); w = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.4 * tt / 0.09)) / SR) * np.sin(np.pi * tt / 0.09); self.add(x, w, amp); x += self.r.uniform(0.12, 0.6)
    def page(self, at, amp=0.3): self.whoosh(at, 0.25, amp, 1500, 8000)
    def scrape(self, at, d=0.35, amp=0.35): tt = self._tt(d); self.add(at, _bp(self.noise(d), 400, 1600) * (0.5 + 0.5 * np.sin(2 * np.pi * 40 * tt)) * np.sin(np.pi * tt / d), amp)
    def sparkle(self, at, amp=0.2):
        for k in range(6): self.ding(at + k * 0.05, 2600 + k * 380, amp * 0.5)
    def save(self, path, peak=0.9):
        s = self.s / max(1e-9, np.max(np.abs(self.s))) * peak
        with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((s * 32767).astype(np.int16).tobytes())
        print(path)

def from_json(path):
    """warp.json {new: [...], old: [...]} (anchors per spoken line) -> f(old_time) = new_time"""
    import json; w = json.load(open(path)); return lambda x: float(np.interp(x, w['old'], w['new'], left=x + w['new'][0] - w['old'][0], right=x + w['new'][-1] - w['old'][-1]))
