#!/usr/bin/env python3
"""Quiet lo-fi music bed (Am-F-C-G, 92 bpm: EP chords, bass, kick/snare/hats, plucks) with a beat-drop gap and swells,
then mixes it under a loudness-normalised voice with sidechain ducking (~-30 dB under speech, rises to ~-20 dB in pauses so gaps never sound like drop-outs).
usage: music_bed.py <outdir> <duration> [--drop a b] [--swell s e ...] [--voice voice.wav] [--mood ominous]
--mood ominous: slow dark bed (Dm-Bb-Gm-A, 70 bpm): detuned pads, low drone, heartbeat kick, clock tick, sparse bell.
--mood eerie: creepy-intriguing bed (Am-F-Dm-E, 64 bpm): wobbly detuned music box, glassy beating high drone,
  reversed swells into each phrase, sub pulse, soft heartbeat, long reverb tail.
Writes outdir/music.wav and, with --voice, outdir/mix.wav (pass mix.wav to render.mjs as the audio)."""
import sys, wave, subprocess, numpy as np
a = sys.argv[1:]; out, DUR = a[0], float(a[1])
def opt(n, k):
    if n not in a: return []
    i = a.index(n) + 1; v = []
    while i < len(a) and not a[i].startswith('--'): v.append(a[i]); i += 1
    return v
drop = [float(x) for x in opt('--drop', 2)] or [-1, -1]; sw = [float(x) for x in opt('--swell', 0)]; swell = list(zip(sw[0::2], sw[1::2])); voice = (opt('--voice', 1) or [None])[0]
mood = (opt('--mood', 1) or ['lofi'])[0]
SR = 44100; N = int(SR * DUR); m = np.zeros(N); rng = np.random.default_rng(3); beat = 60 / {'ominous': 70, 'eerie': 64}.get(mood, 92); bar = 4 * beat
def note(f, st, d, amp, kind='ep'):
    i0 = int(st * SR)
    if i0 >= N: return
    n = min(int(d * SR), N - i0); tt = np.arange(n) / SR
    if kind == 'ep': w = np.sin(2*np.pi*f*tt) + .35*np.sin(4*np.pi*f*tt)*np.exp(-tt*6) + .1*np.sin(6*np.pi*f*tt); env = np.exp(-tt*1.6)*(1-np.exp(-tt*200))
    elif kind == 'bass': w = np.tanh(1.5*np.sin(2*np.pi*f*tt)); env = np.exp(-tt*3)*(1-np.exp(-tt*300))
    elif kind == 'pad':  # detuned saw-ish stack, slow attack/release, soft
        w = sum(np.sin(2*np.pi*f*dt*tt + ph) + .3*np.sin(4*np.pi*f*dt*tt + ph) for dt, ph in ((1, 0), (1.004, 1.3), (.996, 2.1))) / 3
        env = np.minimum(1, tt/1.2) * np.minimum(1, (n/SR - tt)/1.0) * (0.85 + .15*np.sin(2*np.pi*.25*tt))
    elif kind == 'drone': w = np.sin(2*np.pi*f*tt) + .5*np.sin(2*np.pi*f*1.5*tt + .4) + .25*np.sin(2*np.pi*f*.5*tt); env = np.minimum(1, tt/2)*np.minimum(1, (n/SR - tt)/2)
    elif kind == 'bell': w = np.sin(2*np.pi*f*tt) + .4*np.sin(2*np.pi*f*2.76*tt)*np.exp(-tt*3) + .2*np.sin(2*np.pi*f*5.4*tt)*np.exp(-tt*6); env = np.exp(-tt*1.4)*(1-np.exp(-tt*400))
    else: w = np.sign(np.sin(2*np.pi*f*tt))*.3 + np.sin(2*np.pi*f*tt); env = np.exp(-tt*9)
    m[i0:i0+n] += amp*w*env
def hit(st, kind):
    i0 = int(st*SR); n = min(int({'k': .35, 's': .2, 'h': .06}[kind]*SR), N-i0)
    if n <= 0: return
    tt = np.arange(n)/SR
    if kind == 'k': f = 50+90*np.exp(-tt*30); m[i0:i0+n] += .9*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*9)
    elif kind == 's': m[i0:i0+n] += (.3*rng.standard_normal(n)+.3*np.sin(2*np.pi*190*tt))*np.exp(-tt*18)
    else: x = np.diff(rng.standard_normal(n), prepend=0); m[i0:i0+n] += .1*x*np.exp(-tt*70)
mf = lambda k: 440*2**((k-69)/12); chords = [[57,60,64],[53,57,60],[48,52,55],[55,59,62]]; bassn = [45,41,48,43]
b, tb = 0, 0.0
if mood == 'ominous':
    chords = [[50, 53, 57], [46, 50, 53], [43, 46, 50], [45, 49, 52]]; bassn = [38, 34, 31, 33]
    note(mf(26), 0, DUR, .22, 'drone')
    while tb < DUR:
        c = b % 4
        for k in chords[c]: note(mf(k), tb, bar + .9, .09, 'pad')
        note(mf(bassn[c]), tb, bar, .16, 'drone')
        for q in range(4):
            st = tb + q*beat
            if drop[0] <= st < drop[1]: continue
            if q == 0 or q == 2: hit(st, 'k'); hit(st + beat*.32, 'k')   # heartbeat
            hit(st, 'h'); hit(st + beat/2, 'h')                            # clock tick
        if b % 2 == 1: note(mf(chords[c][2] + 24), tb + beat*1.5, 3, .05, 'bell'); note(mf(chords[c][0] + 24), tb + beat*3, 3, .035, 'bell')
        b += 1; tb += bar
if mood == 'eerie':
    def mbox(f, st, d, amp, rev=False):  # music box tine with tape wobble, optionally reversed (swell into the beat)
        i0 = int(st*SR); n = min(int(d*SR), N - i0)
        if n <= 0 or i0 < 0: return
        tt = np.arange(n)/SR; ph = 2*np.pi*np.cumsum(f*(1 + .006*np.sin(2*np.pi*.7*tt + st)))/SR
        w = np.sin(ph) + .45*np.sin(ph*3.01)*np.exp(-tt*4) + .2*np.sin(ph*5.98)*np.exp(-tt*7); env = np.exp(-tt*2.2)*(1-np.exp(-tt*600))
        x = w*env
        if rev: x = x[::-1]
        m[i0:i0+n] += amp*x
    chords = [[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]]; bassn = [33, 29, 26, 28]
    mel = [[76, 72, 71, 72], [77, 76, 72, 69], [74, 77, 76, 74], [75, 71, 68, 71]]   # leans on the tritone/raised 7th
    note(mf(93), 0, DUR, .018, 'drone'); note(mf(93.6), 0, DUR, .018, 'drone')         # glassy beating shimmer (≈ quarter-tone apart)
    while tb < DUR:
        c = b % 4
        for k in chords[c]: note(mf(k - 12), tb, bar + 1.2, .06, 'pad')
        note(mf(bassn[c]), tb, bar, .2, 'drone')
        if b >= 1 and not (drop[0] <= tb < drop[1]):
            for q, k in enumerate(mel[c]):
                if (b + q) % 5 == 4: continue                                       # gaps make it unsettling
                mbox(mf(k) * (1.012 if q == 3 else 1), tb + q*beat + (.04 if q % 2 else 0), 2.2, .07)
        mbox(mf(chords[c][0] + 24), tb + bar - 1.6, 1.6, .05, rev=True)               # reversed swell into the next bar
        for q in (0, 2):
            st = tb + q*beat
            if drop[0] <= st < drop[1] or b < 2: continue
            hit(st, 'k'); hit(st + beat*.3, 'k')                                       # soft heartbeat
        b += 1; tb += bar
while mood not in ('ominous', 'eerie') and tb < DUR:
    c = b % 4
    for k in chords[c]: note(mf(k), tb, bar, .10)
    note(mf(bassn[c]), tb, beat*1.5, .28, 'bass'); note(mf(bassn[c]), tb+beat*2.5, beat, .22, 'bass')
    for q in range(4):
        st = tb + q*beat
        if drop[0] <= st < drop[1]: continue
        hit(st, 'k' if q in (0, 2) else 's'); hit(st+beat/2, 'h'); hit(st, 'h')
    for q, k in enumerate([chords[c][2]+12, chords[c][1]+12, chords[c][0]+12, chords[c][1]+12]): note(mf(k), tb+q*beat+beat*.5, beat*.5, .05, 'pluck')
    b += 1; tb += bar
m = np.convolve(m, np.ones(10 if mood == 'ominous' else 6)/(10 if mood == 'ominous' else 6), 'same'); g = np.ones(N)
if mood == 'eerie':  # long feedback-comb reverb tail
    r = np.zeros(N)
    for dl, fb in ((.0297, .78), (.0371, .76), (.0411, .74), (.0437, .72)):
        d = int(dl*SR); y = m.copy()
        for k in range(1, 30):
            o = d*k
            if o >= N: break
            y[o:] += m[:N-o]*fb**k
        r += y
    m = .55*m + .45*r/4
def ramp(x, y, v0, v1): i, j = int(x*SR), int(y*SR); g[i:j] = np.linspace(v0, v1, max(0, j-i))
if drop[0] >= 0: g[int(drop[0]*SR):int(drop[1]*SR)] = .5; ramp(drop[0]-.15, drop[0], 1, .5); ramp(drop[1], drop[1]+.1, .5, 1)  # dip, never dead air
for s, e in swell: ramp(s, s+.6, 1, 1.8); g[int((s+.6)*SR):int((e-.6)*SR)] = 1.8; ramp(e-.6, e, 1.8, 1)
ramp(0, .4, 0, 1); ramp(DUR-.35, DUR, 1, 0); m *= g; m = m/np.abs(m).max()*.95
w = wave.open(f'{out}/music.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m*32767).astype(np.int16).tobytes()); w.close()
if voice:
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', voice, '-i', f'{out}/music.wav', '-filter_complex',
        f'[0:a]loudnorm=I=-14:TP=-1.5,aresample=44100,apad,atrim=0:{DUR},asplit[v][sc];[1:a]volume={-9 if mood == "eerie" else -11}dB,aresample=44100[m0];[m0][sc]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=200:makeup=1[m];[v][m]amix=inputs=2:normalize=0:duration=longest[a]',  # music ducks under speech, fills pauses (never dead air)
        '-map', '[a]', '-ac', '2', f'{out}/mix.wav'], check=True)
print('ok')
