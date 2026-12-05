// Word timings: project/words.json ([{word,start,end}], e.g. from whisper) else auto from S.vo [{t,text}] at 2.6 words/s.
export async function buildWords(S) {
  try { const r = await fetch('/project/words.json'); const j = await r.json(); if (j) return j; } catch {}
  const out = [];
  for (const line of S.vo ?? []) {
    let t = line.t; const wps = line.wps ?? 2.6;
    for (const word of line.text.split(/\s+/).filter(Boolean)) { out.push({ word, start: t, end: t + 1 / wps }); t += 1 / wps; }
  }
  return out;
}
// Groups of ≤3 words, breaking after punctuation; returns the group showing at t and the active word index.
export function captionAt(words, t) {
  const i = words.findIndex((w) => t >= w.start && t < w.end + 0.15);
  if (i < 0) return null;
  const g0 = groupStart(words, i);
  const group = []; for (let j = g0; j < words.length && group.length < 3; j++) { group.push(words[j]); if (/[.,!?]$/.test(words[j].word)) break; }
  return { group, active: i - g0, key: `${g0}:${i}` };
}
function groupStart(words, i) { // deterministic grouping from the start of the list
  let s = 0; for (let j = 0; j <= i; j++) { if (j - s === 3 || (j > 0 && /[.,!?]$/.test(words[j - 1].word))) s = j; }
  return s;
}
