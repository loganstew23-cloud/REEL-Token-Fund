#!/usr/bin/env python3
# SFX bed for "what if all animals attacked humans" -> sfx.wav. Times = scenes.js T (voice word stamps).
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../scripts')); from sfx_lib import Bed, SR
import numpy as np
D = 51.0; b = Bed(D, seed=11); tt = b.tt; nz = b.noise; lp = Bed.lp
def env(t, a, r): return np.minimum(1, t / a) * np.exp(-t * r)
def purr(d): t = tt(d); return lp(nz(len(t)), 0.05) * (0.6 + 0.4 * np.sin(2 * np.pi * 24 * t)) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.9 * t) ** 2) * 2.5 * np.minimum(1, t * 4)
def hiss(d=0.7): t = tt(d); n = nz(len(t)); return (n - lp(n, 0.6)) * np.minimum(1, t * 40) * np.exp(-t * 2.2) * 1.4
def growl(d=0.6, f=95): t = tt(d); return np.tanh(2.5 * np.sin(2 * np.pi * f * t * (1 + 0.1 * np.sin(2 * np.pi * 11 * t))) * (0.6 + lp(nz(len(t)), 0.02) * 2)) * env(t, 0.03, 3)
def bark(f=420): t = tt(0.22); fr = f * (1 + 0.6 * np.exp(-t * 30)); return np.tanh(3 * np.sin(2 * np.pi * np.cumsum(fr) / SR) + lp(nz(len(t)), 0.3)) * env(t, 0.005, 16)
def cluck(f=700): t = tt(0.12); return np.sin(2 * np.pi * np.cumsum(f * (1.4 - t * 4)) / SR) * env(t, 0.004, 28) * (1 + 0.5 * np.sign(np.sin(2 * np.pi * 60 * t)))
def moo(d=1.1): t = tt(d); f = 140 - 30 * t / d; return np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * t / d) ** 0.6
def lion(d=1.4): t = tt(d); f = 120 + 60 * np.sin(np.pi * t / d); return np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 3 * lp(nz(len(t)), 0.03))) * np.sin(np.pi * t / d) ** 0.5
def squeak(f=3200): t = tt(0.09); return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.3 * np.sin(2 * np.pi * 30 * t))) / SR) * env(t, 0.005, 25)
def crawl(d): t = tt(d); n = nz(len(t)); return (n - lp(n, 0.7)) * (np.abs(nz(len(t))) > 2.4) * 1.0 + (n - lp(n, 0.4)) * 0.05
def whine(d, f=560, a=1.0): t = tt(d); fr = f * (1 + 0.04 * np.sin(2 * np.pi * 5 * t) + 0.02 * nz(len(t)) * 0); return (np.sin(2 * np.pi * np.cumsum(fr) / SR) + 0.4 * np.sin(4 * np.pi * np.cumsum(fr) / SR)) * a
def creak(d=0.8): t = tt(d); return np.sign(np.sin(2 * np.pi * np.cumsum(60 + 40 * np.sin(2 * np.pi * 1.5 * t)) / SR)) * lp(nz(len(t)), 0.05) * 3 * np.sin(np.pi * t / d)
def hum(d, f=60): t = tt(d); return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t)) * 0.5
# iris whooshes on every cut
for c in [3.15, 4.8, 8.7, 11.3, 12.95, 14.2, 16.9, 19.6, 24.5, 29.7, 33.7, 38.55, 40.1, 41.6, 43.1, 46.1, 49.8]: b.put(c - 0.2, b.whoosh(0.5, 0.18), 0.28)
# 1 hook: purr -> slit (tick) -> HISS + boom, black, eyes open (pings) in the void
b.put(0.0, purr(1.9), 0.5); b.put(1.88, b.tick(1800), 0.35); b.put(2.4, hiss(0.75), 0.9); b.put(2.45, growl(0.6, 140), 0.4); b.put(2.5, b.boom(2.0, 0.02, 40), 0.7)
for k in range(14): b.put(3.25 + k * 0.1 + np.random.default_rng(k).random() * 0.05, b.ping(900 + k * 120, 0.3), 0.06)
b.put(3.2, b.roar(1.6), 0.1)
# 2 dogs: footsteps, collars jingle, turn growl, bark x many, leash snap, owners yelp + run
for k in range(16): b.put(4.85 + k * 0.18, b.thud(), 0.08)
for k in range(6): b.put(5.0 + k * 0.45, b.ping(3800 + k * 200, 0.15), 0.03)
b.put(7.7, growl(0.5, 90), 0.5); b.put(7.75, growl(0.45, 110), 0.35)
for k, f in enumerate([420, 380, 460, 520, 400, 440, 480]): b.put(7.95 + k * 0.13, bark(f), 0.45)
b.put(8.2, b.snap(), 0.6); b.put(8.22, b.snap(), 0.4)
for k in range(10): b.put(8.3 + k * 0.1, b.thud(), 0.15)
# 3 farm: barn doors burst, clucking flood, flapping, bull snort + stampede, fence smash, cow moo, dino roar
b.put(9.3, b.whoosh(0.3, 0.3), 0.3); b.put(9.39, b.crack(), 0.8); b.put(9.42, b.thud(), 0.8)
rng = np.random.default_rng(3)
for k in range(70): b.put(9.5 + rng.random() * 4.6, cluck(550 + rng.random() * 400), 0.14)
for k in range(14): b.put(10.3 + k * 0.28, b.rip(0.2), 0.05)
b.put(10.95, growl(0.4, 70), 0.35); b.put(11.0, b.lp(nz(SR // 3), 0.1) * 2, 0.25)
for k in range(10): b.put(10.95 + k * 0.14, b.thud(), 0.35)
b.put(12.25, b.crack(), 1.0); b.put(12.27, b.thud(), 0.9); b.put(12.3, b.rip(0.6), 0.4); b.put(12.6, b.thud(), 0.3); b.put(12.8, b.thud(), 0.2)
b.put(11.5, moo(1.0), 0.25); b.put(13.15, b.zap(0.3), 0.2); b.put(13.2, lion(0.9), 0.35)
# 4 savanna: wind, lions galloping + roar, crowd reveal swell, cheer, skid dust
b.put(14.2, b.crowd(5.4, 0.015) * 0 + lp(nz(int(SR * 5.4)), 0.02) * 3, 0.06)
for k in range(22): b.put(14.3 + k * 0.15, b.thud(), 0.12 + k * 0.008)
b.put(15.0, lion(1.4), 0.5); b.put(16.9, b.riser(0.6), 0.3); b.put(17.0, b.crowd(2.6, 0.06), 0.6); b.put(17.4, b.crowd(2.2, 0.08), 0.5)
b.put(17.6, b.rip(0.9), 0.3); b.put(17.8, lion(0.8), 0.25)
# 5 scale: hum, load slams, creak tip, ding
b.put(19.6, hum(4.9, 55), 0.05); b.put(20.5, b.stamp(), 0.6); b.put(21.1, b.stamp(), 0.35); b.put(21.9, creak(0.9), 0.3); b.put(22.16, b.thud(), 0.5); b.put(22.3, b.ding(1320), 0.3)
# 6 we'd win: crowd roar, flex pop
b.put(24.6, b.crowd(2.6, 0.05), 0.5); b.put(25.86, b.pop(), 0.4); b.put(25.9, b.crowd(1.2, 0.09), 0.4)
# 7 BUT: record stop + silence-ish low drone, tiny ant ticks
b.put(27.17, b.glitch(0.35), 0.35); b.put(27.17, b.boom(2.4, 0.015, 38), 0.5); b.put(27.3, hum(2.4, 41), 0.08)
for k in range(10): b.put(28.2 + k * 0.12, b.tick(5200), 0.05)
# 8 ants: skittering builds
for k in range(8): b.put(29.7 + k * 0.5, crawl(0.6), 0.04 + k * 0.012)
b.put(31.68, b.riser(1.4), 0.2); b.put(32.4, b.whoosh(0.4, 0.2), 0.2)
# 9 mosquito cloud: whine swells, crowd screams + running
b.put(33.7, whine(4.8, 560, 1) * np.minimum(1, tt(4.8) / 2.5), 0.06); b.put(33.7, whine(4.8, 610, 1) * np.minimum(1, tt(4.8) / 2.0), 0.04); b.put(34.3, b.lp(nz(int(SR * 4.2)), 0.04) * 2, 0.1)
b.put(34.4, b.crowd(4.0, 0.08), 0.5)
for k in range(20): b.put(35.0 + k * 0.17, b.thud(), 0.12)
b.put(35.2, whine(2.4, 640, 1) * np.sin(np.pi * tt(2.4) / 2.4) ** 2, 0.2)
# 10 rats chew: gnaw clicks, squeaks, sparks, snap; termites crunch, house groan + collapse; city power-down
for k in range(16): b.put(38.6 + k * 0.065, b.click(1500 + (k % 3) * 300), 0.25)
b.put(38.8, squeak(), 0.25); b.put(39.3, squeak(3600), 0.2)
for k in range(8): b.put(39.0 + k * 0.08, b.zap(0.15), 0.12)
b.put(39.62, b.zap(0.7), 0.5); b.put(39.62, b.snap(), 0.6); b.put(39.65, b.buzz(0.4, 60), 0.3)
b.put(40.1, crawl(1.5), 0.08); b.put(40.5, creak(0.8), 0.45); b.put(41.15, b.crack(), 0.8); b.put(41.2, b.boom(1.6, 0.03, 50), 0.6)
for k in range(8): b.put(41.25 + k * 0.05, b.thud(), 0.3)
b.put(41.6, hum(1.3, 60), 0.12); b.put(41.85, b.zap(0.4), 0.25)
for k in range(6): b.put(41.9 + k * 0.12, b.click(800), 0.35)
b.put(42.4, b.boom(1.8, 0.02, 42), 0.5)
# 11 bunker: hatch slam, room tone, bulb creak, breathing
b.put(43.3, b.stamp(), 0.9); b.put(43.32, b.boom(1.8, 0.02, 45), 0.6); b.put(43.6, creak(0.9), 0.15)
b.put(43.1, lp(nz(int(SR * 6.7)), 0.01) * 4, 0.05)
for k in range(3): b.put(44.0 + k * 1.3, lp(nz(int(SR * 0.9)), 0.08) * np.sin(np.pi * tt(0.9) / 0.9), 0.05)
# 12 one tiny buzz: a single whine circles (pan-ish via amplitude), lands, silence, flicker clicks, out
b.put(46.0, whine(2.6, 600, 1) * (0.3 + 0.7 * np.sin(2 * np.pi * 0.8 * tt(2.6)) ** 2) * np.minimum(1, tt(2.6) * 2), 0.12)
b.put(48.58, b.tick(4000), 0.2)
for k in range(5): b.put(49.35 + k * 0.07, b.click(2200), 0.3)
b.put(49.6, b.buzz(0.2, 120), 0.2)
# loop: cat eyes open + soft hiss
b.put(50.05, b.ping(700, 0.6), 0.15); b.put(50.3, hiss(0.6), 0.25)
b.save(os.path.join(os.path.dirname(__file__), 'sfx.wav'))
