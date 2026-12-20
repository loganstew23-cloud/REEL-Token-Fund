#!/usr/bin/env python3
"""Laser Eyes short: SFX bed. User rule: satisfying + smooth, never annoying or loud. Soft attacks, everything low-passed,
booms are deep and rounded (no crackly highs), the car alarm is only implied (muffled, far, quiet), mixed under the voice.
usage: python3 out/laser-eyes-short-fuse/sfx.py   (times match scenes.js beats; update both when retiming to the voice)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../scripts'))
from sfx_lib import Bed, SR
DUR = 57.6
CUT = [3.4, 11.0, 17.6, 23.6, 31.0, 45.6, 53.6]
B1, B2, B3, B4, SN, POP = 8.95, 16.0, 21.55, 27.6, 44.6, 52.5
b = Bed(DUR, seed=11); T = b.tt; lp = Bed.lp; rng = b.rng
def env(n, a=0.06, r=0.15):  # soft attack/release envelope
    t = np.arange(n) / SR; d = n / SR; return np.minimum(1, t / a) * np.minimum(1, np.maximum(0, (d - t) / r))
def smooth(x, k=0.05): return lp(x, k)
def charge(d):  # rising, gentle hum (eye glow building)
    t = T(d); f = 70 + 150 * (t / d) ** 1.6; s = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.35 * np.sin(2 * np.pi * np.cumsum(f * 2.01) / SR)
    return s * (t / d) ** 1.5 * (0.8 + 0.2 * np.sin(2 * np.pi * 6 * t)) * env(len(t), 0.2, 0.08) * 0.5
def beam(d, w=1.0):  # smooth laser: warm low drone + soft band of air, slight shimmer; no zappy highs
    t = T(d); n = rng.standard_normal(len(t)); air = lp(n, 0.06) - lp(n, 0.012)
    s = np.sin(2 * np.pi * 95 * t) + 0.6 * np.sin(2 * np.pi * 142.5 * t + 0.4 * np.sin(2 * np.pi * 7 * t)) + 0.25 * np.sin(2 * np.pi * 190 * t)
    return (0.6 * s + air * 2.2 * w) * env(len(t), 0.07, 0.18) * (0.85 + 0.15 * np.sin(2 * np.pi * 11 * t))
def boom(d, sub=42, k=1.0):  # deep rounded explosion: sub drop + dark rumble body, soft onset, long smooth tail
    t = T(d); n = rng.standard_normal(len(t)); body = lp(lp(n, 0.02), 0.05) * 9
    s = np.sin(2 * np.pi * np.cumsum(sub + 55 * np.exp(-t * 6)) / SR)
    y = np.tanh((1.3 * s + body) * (1 - np.exp(-t * 90)) * np.exp(-t * (1.4 / k)) * 1.2); return lp(y, 0.12)
def patter(d, n=40, seed=0):  # soft debris landing (muted thocks)
    out = np.zeros(int(d * SR)); r = np.random.default_rng(seed)
    for i in range(n):
        t0 = (r.random() ** 1.6) * (d - 0.2); f = 90 + r.random() * 160; tt = T(0.12); k = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 40) * (0.3 + 0.7 * r.random())
        i0 = int(t0 * SR); out[i0:i0 + len(k)] += k[:len(out) - i0]
    return out * env(len(out), 0.02, 0.5)
def crackle(d):  # distant fire bed: low, soft
    t = T(d); n = rng.standard_normal(len(t)); pops = (rng.random(len(t)) < 0.0009) * rng.standard_normal(len(t)) * 3
    return (lp(n, 0.03) * 1.2 + lp(pops, 0.25)) * env(len(t), 0.6, 1.0)
def caw(d=0.5):  # soft gull call (rounded, short)
    t = T(d); f = 900 - 350 * (t / d) + 60 * np.sin(2 * np.pi * 18 * t); s = np.sin(2 * np.pi * np.cumsum(f) / SR); return lp(np.tanh(s * 2) * np.exp(-t * 4), 0.15) * env(len(t), 0.03, 0.15)
def whoosh(d=0.5): return lp(b.whoosh(d, 0.1), 0.2)
def tick(): t = T(0.06); return np.sin(2 * np.pi * 700 * t) * np.exp(-t * 90)
def motor(d, f=58): t = T(d); return (np.sign(np.sin(2 * np.pi * f * t)) * 0.3 + np.sin(2 * np.pi * f * 2 * t)) * env(len(t), 0.05, 0.1) * 0.5
def alarm(d):  # implied 3 a.m. alarm: muffled two-tone whoop, far away (heavily low-passed, quiet)
    t = T(d); f = 520 + 260 * (np.sin(2 * np.pi * 1.6 * t) > 0) + 120 * ((t * 1.6) % 1); s = np.sin(2 * np.pi * np.cumsum(f) / SR); return lp(lp(s, 0.05), 0.05) * env(len(t), 0.3, 0.3)
def crickets(d): t = T(d); return np.sin(2 * np.pi * 3900 * t) * (np.sin(2 * np.pi * 14 * t) > 0.6) * (np.sin(2 * np.pi * 0.6 * t) > 0) * 0.08
def drone(d, f=55): t = T(d); return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.5 * t + np.sin(t * 0.7))) * env(len(t), 1.0, 1.5) * 0.35
def riser(d): t = T(d); n = rng.standard_normal(len(t)); return (lp(n, 0.04) * 2.2 * (t / d) ** 2 + np.sin(2 * np.pi * np.cumsum(50 + 90 * (t / d) ** 2) / SR) * (t / d) * 0.6) * env(len(t), 0.4, 0.1)
def ting(): t = T(1.2); return (np.sin(2 * np.pi * 1320 * t) + 0.4 * np.sin(2 * np.pi * 1980 * t)) * np.exp(-t * 4) * env(len(t), 0.01, 0.3) * 0.5
# ---------- cuts: gentle air swooshes ----------
for c in CUT: b.put(c - 0.25, whoosh(0.5), 0.18)
# ---------- hook ----------
b.put(1.27, tick(), 0.15); b.put(1.45, tick(), 0.12); b.put(1.7, charge(0.7), 0.35); b.put(2.35, beam(1.1, 1.2), 0.45); b.put(2.45, lp(b.crack(), 0.25), 0.35); b.put(2.45, boom(1.2, 60, 0.5), 0.3)
# ---------- 1: seagull ----------
b.put(5.4, caw(), 0.12); b.put(6.45, whoosh(0.45), 0.25); b.put(6.62, b.pop() * 0.5, 0.15); b.put(7.75, caw(0.4), 0.14)
b.put(7.6, charge(0.85), 0.35); b.put(8.45, beam(0.62), 0.42); b.put(B1, boom(2.6, 50, 0.9), 0.55); b.put(B1 + 0.25, patter(2.0, 30, 1), 0.2); b.put(B1 + 0.4, crackle(CUT[1] - B1 - 0.2), 0.1)
# ---------- 2: vending machine ----------
b.put(11.75, motor(0.45, 70), 0.12); b.put(12.5, motor(0.7, 48), 0.14); b.put(13.2, b.thud() * 0.4, 0.12)
for i in range(6): b.put(13.72 + i * 0.16, b.thud(), 0.13)
b.put(14.6, charge(0.7), 0.38); b.put(15.25, beam(0.85, 1.1), 0.45); b.put(B2, boom(3.0, 46, 1.1), 0.62); b.put(B2 + 0.2, patter(2.4, 46, 2), 0.24); b.put(B2 + 0.85, b.thud() * 0.5, 0.15); b.put(B2 + 0.5, crackle(CUT[2] - B2 - 0.3), 0.12)
# ---------- 3: slow walker ----------
for i in range(10): b.put(17.6 + i * 0.5, b.thud() * 0.25, 0.06)
b.put(20.85, b.thud(), 0.16); b.put(20.95, charge(0.35), 0.38); b.put(21.25, beam(0.4, 1.2), 0.48); b.put(B3, boom(3.4, 42, 1.3), 0.7); b.put(B3 + 0.2, patter(2.0, 70, 3), 0.26); b.put(B3 + 0.5, crackle(CUT[3] - B3 - 0.3), 0.13)
# ---------- 4: 3 a.m. car alarm ----------
b.put(CUT[3] - 0.2, crickets(4.2), 0.5); b.put(CUT[3], alarm(B4 - CUT[3]), 0.16); b.put(24.4, b.thud() * 0.5, 0.12)
for i in range(4): b.put(24.6 + i * 0.42, b.thud(), 0.14)
b.put(26.75, tick(), 0.15); b.put(26.8, charge(0.4), 0.42); b.put(27.15, beam(0.5, 1.4), 0.5); b.put(B4, boom(5.0, 36, 2.0), 0.85); b.put(B4 + 0.15, patter(3.4, 130, 4), 0.3); b.put(B4 + 0.8, crackle(CUT[4] - B4), 0.14)
# ---------- 5: dawn, mirror, guilt -> supernova ----------
b.put(CUT[4], crackle(10.0), 0.06); b.put(CUT[4] - 0.3, drone(10.4, 49), 0.25); b.put(38.3, ting() * 0.6, 0.18)
b.put(41.0, riser(3.6), 0.42); b.put(41.2, drone(3.4, 41), 0.3); b.put(SN, boom(2.0, 55, 0.8), 0.5); b.put(SN, whoosh(1.0), 0.45)
# ---------- 6: space ----------
b.put(CUT[5], drone(8.0, 36), 0.35); b.put(47.0, charge(2.6), 0.38); b.put(49.6, beam(2.95, 1.6), 0.5); b.put(49.9, riser(2.6), 0.3)
b.put(POP, boom(6.0, 32, 2.6), 1.0); b.put(POP + 0.3, patter(4.0, 60, 5), 0.18)
# ---------- 7: the fry ----------
b.put(CUT[6] + 0.3, drone(4.0, 44), 0.14); b.put(54.6, ting(), 0.2); b.put(56.55, tick(), 0.14); b.put(56.72, tick(), 0.12); b.put(56.9, tick(), 0.1)
b.x = lp(b.x, 0.35)  # final gentle top-end roll-off: smooth, never harsh
b.save(os.path.join(os.path.dirname(__file__), 'sfx.wav')); print('sfx.wav', DUR)
