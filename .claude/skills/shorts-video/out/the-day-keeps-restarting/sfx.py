# SFX bed for "The Day Keeps Restarting" (run from the skill folder): python3 out/the-day-keeps-restarting/sfx.py
import sys; sys.path.insert(0, 'scripts'); from sfx_kit import Bed, from_json
b = Bed(56.27, warp=from_json('out/the-day-keeps-restarting/warp.json'))  # events authored on the first voice take
# hook: clock ticking, 3:07 BONG, freeze (tape stop), VHS rewind
b.tick_bed(0.0, 2.0, 0.5, 0.25); b.bell(2.0, 98, 4.5, 1.0); b.tape_stop(2.05); b.rewind(2.6, 4.55, 0.7); b.whoosh(4.3, 0.5, 0.5)
# alarm, wakes with a jolt
b.alarm(4.6, 5.1); b.hit(5.06, 140, 0.3, 0.6, 0.5, 14); b.whoosh(5.06, 0.4, 0.3, 600, 4000)
# pen on palm, glitch, gone
b.scribble(7.7, 8.85); b.glitch(8.95, 9.4, 0.5); b.whoosh(9.21, 0.35, 0.4, 800, 6000, up=False); b.sparkle(10.0)
# 200 sandwiches stacking (linear, plops get faster), deadpan
for i in range(0, 200, 5): b.plop(12.45 + i / 200 * 2.8, 0.35, 160 + i * 1.2)
b.ding(15.25, 1320, 0.35)
# wandering the street
b.steps(15.95, 17.4, 2.2, 0.2)
# scientist: lever, zap, toast POP
b.clank(17.75, 0.45, 300); b.zap(17.9, 18.55, 0.35); b.pop(18.58, 0.8); b.ding(18.62, 1760, 0.4)
# watch shop: ticking wall, cuckoo chorus
b.tick_bed(19.6, 21.8, 0.25, 0.12, tock=False)
for k in range(8): b.cuckoo(20.8 + k * 0.07, 0.35, 620 + k * 25)
# power plant: wind, chain rattle, sad trombone
b.wind(21.85, 24.6, 0.3); b.chain(21.9, 24.4, 0.18); b.womp(23.2, 0.35)
# clock tower chimes BACKWARDS (reversed bells), feather, a sound before 3:07
for k in range(3): b.bell(26.4 + k * 0.6, 98 * (1, 1.26, 1.5)[k], 1.4, 0.7, reverse=True)
b.sparkle(28.32, 0.25); b.whoosh(28.31, 0.5, 0.2, 1500, 7000)
b.tick_bed(29.8, 32.9, 0.5, 0.2); b.flaps(29.95, 30.5, 9, 0.18); b.coo(31.0, 0.35); b.heartbeat(31.2, 32.9, 80, 0.4)
# skips the sandwich and runs
b.scrape(33.4, 0.4, 0.4); b.whoosh(33.7, 0.5, 0.4); b.steps(33.75, 35.45, 5.4, 0.3)
# tower shaft climb: gears clanking, rungs, heartbeat, loud ticking
b.tick_bed(35.45, 38.4, 0.5, 0.35); b.heartbeat(35.5, 38.4, 120, 0.45)
for k in range(7): b.clank(35.6 + k * 0.42, 0.3, 520 + (k % 2) * 140)
# ledge: wing flaps in, lands on the hand, metal creak + city rewinds, reveal coo
b.wind(38.4, 41.5, 0.25); b.flaps(38.6, 40.0, 9, 0.35); b.hit(40.0, 200, 0.2, 0.5, 0.5, 20); b.creak(40.05, 41.7, 0.4); b.rewind(40.4, 44.9, 0.35)
b.hit(42.16, 70, 0.6, 0.9, 0.3, 6); b.coo(42.3, 0.9)
# breadcrumbs, hop down, hand clicks forward -> 3:08 BONG, celebrate
b.whoosh(44.1, 0.4, 0.3); b.crumbs(44.4, 0.6, 0.3); b.flaps(45.05, 45.5, 10, 0.35)
for k in range(4): b.click(45.15 + k * 0.15, 0.5, 2600)
b.hit(45.75, 120, 0.4, 0.8, 0.3, 10); b.bell(45.8, 131, 4.0, 0.9); b.ding(45.8, 1568, 0.3); b.sparkle(46.0, 0.3)
# brand new day: birds, calendar flip
b.chirps(48.6, 51.1, 0.15); b.page(49.9, 0.35)
# then he hears it: flaps in, lands on the alarm clock, COO, rewind again
b.flaps(51.2, 51.95, 10, 0.35); b.click(51.95, 0.4, 1500); b.coo(52.95, 1.0); b.hit(53.3, 60, 0.8, 0.8, 0.3, 4); b.tape_stop(53.3, 0.4); b.rewind(53.45, 54.4, 0.75)
b.save('out/the-day-keeps-restarting/sfx.wav')
