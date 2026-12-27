#!/bin/bash
# Lead: copy a video's missing frames from the whole recent HISTORY of the helper branches (lead_pull.sh reads tips only; `-s ours` merges drop older frames there).
# usage: pull_history.sh <slug> [since, default "2 days ago"]     Prints the shots that are not full yet. Frames already on disk are never overwritten.
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"; V=.claude/skills/shorts-video/out/$1; L=$(mktemp)
git fetch -q origin '+refs/heads/claude/frames-*:refs/remotes/origin/claude/frames-*'
for c in $(git log --full-history --remotes='origin/claude/frames-*' --since="${2:-2 days ago}" --format=%h -- "$V/renders/tmp"); do
  git ls-tree -r --name-only $c -- $V/renders/tmp/ | grep -E 'shot[0-9]+/f_[0-9]+\.jpg$' | while read f; do [ -s "$f" ] || echo "$f"; done > $L
  [ -s $L ] && git checkout -q $c --pathspec-from-file=$L && echo "$c $(wc -l < $L) frames"
done; git reset -q -- $V/renders/tmp; rm $L
python3 - $V <<'P'
import json,sys,glob,os
for i,s in enumerate(json.load(open(sys.argv[1]+'/shots.json')),1):
    w=round(s['len']*12)*2; h=len([f for f in glob.glob(f"{sys.argv[1]}/renders/tmp/shot{i:02d}/f_*.jpg") if os.path.getsize(f)])
    if h<w: print(f'shot{i:02d} {h}/{w}')
P
