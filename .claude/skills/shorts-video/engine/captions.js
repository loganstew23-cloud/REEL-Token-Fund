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
  const group = []; for (let j = g0; j < words.length && group.length < 3; j++) { if (group.length && brk(words, j, group)) break; group.push(words[j]); }
  return { group, active: i - g0, key: `${g0}:${i}` };
}
// Break before word j: after punctuation (or a {brk:true} word), after a pause > 0.3s, or when the line would pass 15 letters.
function brk(words, j, group) {
  const prev = words[j - 1];
  return prev.brk || /[.,!?]$/.test(prev.word) || words[j].start - prev.end > 0.3 || group.reduce((n, w) => n + w.word.length + 1, 0) + words[j].word.length > 15;
}
function groupStart(words, i) { // deterministic grouping from the start of the list
  let s = 0; for (let j = 1; j <= i; j++) { if (j - s === 3 || brk(words, j, words.slice(s, j))) s = j; }
  return s;
}
