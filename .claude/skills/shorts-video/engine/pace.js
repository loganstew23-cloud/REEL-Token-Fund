// L13 pacing check (viral stick shorts live on payoff density): warns via console.error('[pace] ...') so snap.mjs
// prints it. Events = shot cuts/swooshes, voice lines and scene-declared `beats` (export const beats = [t, ...]).
export function paceCheck(S, { hookBy = 1.5, maxGap = 3.0 } = {}) {
  const dur = S.duration ?? 60, ev = new Set();
  for (const s of S.shots ?? []) { if (s.move === 'swoosh' || s.move === 'cut') ev.add(+s.start.toFixed(2)); }
  for (const v of S.vo ?? []) ev.add(+(+v.t).toFixed(2));
  for (const b of S.beats ?? []) ev.add(+(+b).toFixed(2));
  const ts = [...ev].filter((x) => x >= 0 && x <= dur).sort((a, b) => a - b); const out = [];
  if (!ts.length || ts[0] > hookBy) out.push(`hook: first event at ${ts[0] ?? 'none'}s (want <= ${hookBy}s)`);
  ts.push(dur); for (let i = 1; i < ts.length; i++) if (ts[i] - ts[i - 1] > maxGap) out.push(`gap ${ts[i - 1]}-${ts[i]}s (${(ts[i] - ts[i - 1]).toFixed(1)}s > ${maxGap}s): add a cut, beat or payoff`);
  for (const m of out) console.error('[pace] ' + m); return out;
}
