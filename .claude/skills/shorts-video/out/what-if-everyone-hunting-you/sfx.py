#!/usr/bin/env python3
# SFX bed for the hunting short -> sfx.wav. Times = voice word stamps / scene T.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../scripts')); from sfx_lib import Bed
b = Bed(48.3)
# hook: footsteps on the roof, leap whoosh, freeze (tape stop), stamp slam, landing roll
for k in range(4): b.put(0.05 + k * 0.13, b.thud(), 0.35)
b.put(0.5, b.whoosh(0.5, 0.25), 0.45); b.put(0.85, b.zap(0.5), 0.25); b.put(1.24, b.stamp(), 1.0); b.put(1.95, b.whoosh(0.3, 0.2), 0.3); b.put(2.27, b.thud(), 0.7); b.put(2.4, b.thud(), 0.4)
# inventory: slots slam in, reels spin, land
b.put(3.32, b.stamp(), 0.45); b.put(3.45, b.reel(1.6), 0.35); b.put(5.0, b.ding(1320), 0.25)
# crowd turns, phones, cameras
b.put(6.7, b.crowd(5.2, 0.04), 0.35); b.put(6.9, b.whoosh(0.3, 0.3), 0.3)
for k in range(8): b.put(8.36 + k * 0.09, b.click(4200), 0.25)  # shutter clicks
for k in range(3): b.put(10.2 + k * 0.22, b.click(1800), 0.3)  # camera servo
b.put(10.5, b.beep(1500, 0.1), 0.2)
# item 1: reel + cloak swoosh + shimmer vanish
b.put(12.19, b.reel(0.5, 30, 10), 0.3); b.put(12.7, b.ding(1760), 0.25); b.put(12.4, b.whoosh(0.6, 0.12), 0.4); b.put(13.0, b.whoosh(0.7, 0.08), 0.35)
for k in range(10): b.put(13.8 + k * 0.05, b.ping(2200 + k * 180, 0.4), 0.06)
# drone hum + thermal glitch + lock beeps + crack
b.put(15.9, b.buzz(4.4, 180), 0.08); b.put(16.9, b.glitch(0.45), 0.35)
for k in range(6): b.put(17.3 + k * 0.17, b.beep(1800, 0.06), 0.15)
b.put(18.22, b.beep(2400, 0.5), 0.3); b.put(19.33, b.crack(), 0.7); b.put(19.33, b.buzz(0.4, 90), 0.25)
# item 2: reel, button, charge riser, pops
b.put(20.33, b.reel(0.5, 30, 10), 0.3); b.put(20.85, b.ding(1760), 0.25); b.put(21.45, b.click(900), 0.6); b.put(21.45, b.thud(), 0.4); b.put(21.5, b.riser(0.8), 0.35)
for i in range(50): b.put(22.3 + i * 0.024, b.pop(), 0.18)
b.put(22.3, b.zap(0.6), 0.3); b.put(22.6, b.crowd(4.0, 0.06), 0.4)
# fingerprint scanner beeps, match, turn, crack
for k in range(8): b.put(24.4 + k * 0.27, b.beep(900, 0.08), 0.2)
b.put(26.55, b.ding(1980), 0.45); b.put(26.55, b.stamp(), 0.35); b.put(26.82, b.whoosh(0.3, 0.3), 0.35); b.put(27.3, b.crack(), 0.7); b.put(27.3, b.buzz(0.4, 90), 0.25)
# chase: running feet, crowd stampede
for k in range(28): b.put(28.6 + k * 0.16, b.thud(), 0.22)
b.put(28.5, b.crowd(4.7, 0.03), 0.45)
# item 3: reel, rocket hatch, ignition, liftoff roar
b.put(33.18, b.reel(0.5, 30, 10), 0.3); b.put(33.7, b.ding(1760), 0.25); b.put(34.35, b.thud(), 0.6); b.put(34.55, b.click(700), 0.4)
b.put(34.83, b.boom(2.5, 0.02, 40), 0.9); b.put(34.83, b.roar(2.6), 0.8); b.put(35.3, b.riser(1.2), 0.25)
# space: quiet; BUT stinger; station slides in; crack; respin; final stamp
for k in range(10): b.put(37.7 + k * 0.13, b.tick(3000), 0.12)
b.put(40.16, b.boom(1.2, 0.015, 40), 0.45); b.put(40.3, b.whoosh(1.4, 0.04), 0.3); b.put(41.7, b.ping(880, 1.2), 0.25); b.put(42.2, b.crack(), 0.7)
b.put(44.1, b.reel(1.5), 0.35); b.put(46.8, b.stamp(), 1.0); b.put(46.8, b.zap(0.5), 0.2)
b.save(os.path.join(os.path.dirname(__file__), 'sfx.wav')); print('sfx ok')
