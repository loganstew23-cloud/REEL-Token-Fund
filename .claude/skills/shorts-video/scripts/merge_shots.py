#!/usr/bin/env python3
"""Merge align's per-sentence shots.json into one shot per "## Voice script" line.
usage: python3 scripts/merge_shots.py out/<slug>   (rewrites shots.json, adds frames = round(len*12))"""
import json, re, sys, pathlib
d = pathlib.Path(sys.argv[1])
md = (d / "script.md").read_text()
vs = md.split("## Voice script", 1)[1].split("\n## ", 1)[0]
lines = [re.sub(r"\[[^\]]*\]", "", l).strip() for l in vs.splitlines() if l.strip()]
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower()).split()
sh = json.loads((d / "shots.json").read_text())
if all("frames" in s for s in sh) and len(sh) == len(lines):
    sys.exit("already merged")
out, i = [], 0
for ln in lines:
    want, got, grp = norm(ln), [], []
    while len(got) < len(want):
        grp.append(sh[i]); got += norm(sh[i]["text"]); i += 1
    assert got == want, (ln, got)
    out.append({"text": ln, "start": grp[0]["start"], "end": grp[-1]["end"],
                "cut_in": grp[0]["cut_in"], "cut_out": grp[-1]["cut_out"]})
for k, s in enumerate(out):
    s["len"] = round(s["cut_out"] - s["cut_in"], 2); s["frames"] = round(s["len"] * 12)
    print(f"SHOT {k+1:2d} {s['cut_in']:5.2f}-{s['cut_out']:5.2f} {s['len']:4.2f}s F{s['frames']}  {s['text']}")
(d / "shots.json").write_text(json.dumps(out, indent=1))
