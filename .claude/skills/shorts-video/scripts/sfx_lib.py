#!/usr/bin/env python3
"""Procedural SFX kit for shorts (no downloads). Import, build a timeline with put(), then save().
   from sfx_lib import Bed; b = Bed(dur); b.put(1.2, b.boom(), 0.8); b.save('out/<slug>/sfx.wav')
Sounds: boom, whoosh, thud, rip, snap, splash, tick, ping, stamp, reel, click, glitch, beep, pop, zap, roar, riser, crack, crowd."""
import wave, numpy as np
SR = 44100
class Bed:
    def __init__(self, dur, seed=7): self.N = int(SR * dur); self.x = np.zeros(self.N); self.rng = np.random.default_rng(seed)
    def put(self, st, sig, amp=1.0):
        i0 = int(st * SR); n = min(len(sig), self.N - i0)
        if n > 0 and i0 >= 0: self.x[i0:i0 + n] += amp * sig[:n]
    def save(self, path):
        y = self.x / max(1e-9, np.abs(self.x).max()) * 0.9
        with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
    # --- building blocks ---
    def tt(self, d): return np.arange(int(d * SR)) / SR
    def noise(self, n): return self.rng.standard_normal(n)
    @staticmethod
    def lp(s, a):
        y = np.empty_like(s); v = 0.0
        for i, z in enumerate(s): v += a * (z - v); y[i] = v
        return y
    # --- sounds ---
    def boom(self, d=3.0, dark=0.02, sub=45):
        t = self.tt(d); n = self.lp(self.noise(len(t)), dark) * 8; s = np.sin(2 * np.pi * np.cumsum(sub + 60 * np.exp(-t * 8)) / SR)
        return np.tanh((n + 1.2 * s) * (1 - np.exp(-t * 300)) * np.exp(-t * 1.6) * 1.6)
    def whoosh(self, d=0.5, a=0.15): t = self.tt(d); return self.lp(self.noise(len(t)), a) * np.sin(np.pi * t / d) ** 2 * 3
    def thud(self): t = self.tt(0.4); return np.sin(2 * np.pi * np.cumsum(70 + 80 * np.exp(-t * 25)) / SR) * np.exp(-t * 12) + self.lp(self.noise(len(t)), 0.1) * np.exp(-t * 30)
    def rip(self, d=0.7):
        t = self.tt(d); n = self.noise(len(t)) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 37 * t + 3 * np.sin(9 * t)))); return (n - self.lp(n, 0.2)) * np.exp(-t * 3) * (1 - np.exp(-t * 80))
    def snap(self): t = self.tt(0.25); n = self.noise(len(t)); return (n - self.lp(n, 0.3)) * np.exp(-t * 40) * 1.4 + np.sin(2 * np.pi * 900 * t) * np.exp(-t * 50) * 0.4
    def splash(self, d=0.9): t = self.tt(d); n = self.noise(len(t)); return (self.lp(n, 0.25) * 2 + (n - self.lp(n, 0.5)) * 0.4) * (1 - np.exp(-t * 60)) * np.exp(-t * 4.5)
    def tick(self, f=2400): t = self.tt(0.05); return np.sin(2 * np.pi * f * t) * np.exp(-t * 120)
    def ping(self, f=1400, d=0.8): t = self.tt(d); return np.sin(2 * np.pi * f * t) * np.exp(-t * 6)
    def stamp(self):  # heavy rubber-stamp slam: low thump + paper slap + short room
        t = self.tt(0.9); body = np.sin(2 * np.pi * np.cumsum(55 + 120 * np.exp(-t * 30)) / SR) * np.exp(-t * 9); n = self.noise(len(t))
        return np.tanh(1.6 * body + (n - self.lp(n, 0.35)) * np.exp(-t * 45) * 1.2 + self.lp(n, 0.05) * np.exp(-t * 6) * 2)
    def click(self, f=3200): t = self.tt(0.03); return (np.sin(2 * np.pi * f * t) + self.noise(len(t)) * 0.4) * np.exp(-t * 300)
    def reel(self, d=1.8, f0=24, f1=4):  # slot-machine reel: clicks slowing down
        out = np.zeros(int(d * SR)); ph = 0.0; t = 0.0
        while t < d:
            out_i = int(t * SR); c = self.click(2600 + self.rng.random() * 800); n = min(len(c), len(out) - out_i)
            if n > 0: out[out_i:out_i + n] += c[:n]
            k = t / d; t += 1 / (f0 + (f1 - f0) * k)
        return out
    def ding(self, f=1760): t = self.tt(1.0); return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t * 4)) * np.exp(-t * 3.5)
    def glitch(self, d=0.5):  # digital stutter
        t = self.tt(d); sq = np.sign(np.sin(2 * np.pi * (300 + 900 * (self.rng.random(len(t)) > 0.97).cumsum() % 5 * 120) * t)); gate = (np.sin(2 * np.pi * 23 * t) > 0)
        return sq * gate * 0.5 * np.exp(-t * 2) + (self.noise(len(t)) - self.lp(self.noise(len(t)), 0.3)) * 0.3 * gate
    def beep(self, f=1200, d=0.12): t = self.tt(d); return np.sin(2 * np.pi * f * t) * np.minimum(1, (d - t) * 60) * np.minimum(1, t * 400)
    def buzz(self, d=0.45, f=110): t = self.tt(d); return np.tanh(3 * np.sign(np.sin(2 * np.pi * f * t)) * 0.5 + np.sin(2 * np.pi * f * 2 * t)) * np.minimum(1, (d - t) * 30)
    def pop(self): t = self.tt(0.12); return np.sin(2 * np.pi * np.cumsum(500 + 900 * np.exp(-t * 60)) / SR) * np.exp(-t * 35)
    def zap(self, d=0.6): t = self.tt(d); f = 2000 * np.exp(-t * 5) + 200; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4) + (self.noise(len(t)) - self.lp(self.noise(len(t)), 0.4)) * 0.2 * np.exp(-t * 8)
    def riser(self, d=1.5): t = self.tt(d); n = self.noise(len(t)); a = 0.02 + 0.3 * (t / d) ** 2; return (self.lp(n, 0.2) * 2) * (t / d) ** 2 + np.sin(2 * np.pi * np.cumsum(200 + 800 * (t / d) ** 2) / SR) * 0.3 * (t / d)
    def roar(self, d=3.0):  # rocket engine: low rumble + crackle
        t = self.tt(d); n = self.noise(len(t)); crack = (self.rng.random(len(t)) > 0.995) * self.noise(len(t)) * 3
        return np.tanh((self.lp(n, 0.03) * 9 + self.lp(crack, 0.5) * 2) * np.minimum(1, t * 3) * np.minimum(1, (d - t) * 1.5))
    def crack(self): t = self.tt(0.5); n = self.noise(len(t)); return (n - self.lp(n, 0.5)) * np.exp(-t * 18) * 1.5 + np.sin(2 * np.pi * 180 * t) * np.exp(-t * 25) + self.lp(n, 0.1) * np.exp(-t * 8)
    def crowd(self, d=3.0, a=0.05):  # murmur/clamour bed
        t = self.tt(d); n = self.noise(len(t)); s = sum(self.lp(n * (0.5 + 0.5 * np.sin(2 * np.pi * (3 + k) * t + k)), a * (1 + k * 0.4)) for k in range(4))
        return s * 4 * np.minimum(1, t * 3) * np.minimum(1, (d - t) * 2)
