#!/bin/bash
# Lead: fetch every helper branch that has a new commit, then check each shot that is newly full: lead_pull.sh <slug>   (fixed, reused branches claude/frames-a .. -i)
# To redo a shot: move its frames to out/<slug>/renders/tmp/old/shotNN/ and delete renders/tmp/chk/chk_shotNN.jpg; old copies still on helper branches are dropped by comparing.
cd "$(dirname "$0")/.."; V=out/$1; T=$V/renders/tmp; mkdir -p $T/chk $T/old; touch $T/chk/pulled
drop() { for o in $T/old/shot*/f_*.jpg; do [ -f "$o" ] || continue; n=$T/$(basename $(dirname $o))/$(basename $o); [ -f $n ] && cmp -s $o $n && rm $n; done; }      # after EVERY branch: another helper's branch may still hold the old copies and would block the new ones
git ls-remote origin "refs/heads/claude/frames-*" | grep -vFf $T/chk/pulled | sed 's|.*refs/heads/||' | FETCH_ONLY=1 xargs -r -P 4 -n 1 bash scripts/fetch_frames.sh $V   # the slow part, 4 at a time
while read h r; do b=${r#refs/heads/}; grep -qx "$h" $T/chk/pulled && continue; bash scripts/fetch_frames.sh $V $b </dev/null && echo $h >> $T/chk/pulled; drop; done < <(git ls-remote origin "refs/heads/claude/frames-*" | sort -k2 -r)
rm -f $T/chk/todo
for d in $T/shot[0-9][0-9]; do
  [ -d $d ] || continue; n=$(basename $d); [ -f $T/chk/chk_$n.jpg ] && continue; i=$((10#${n#shot}))
  want=$(python3 -c "import json;print(round(json.load(open('$V/shots.json'))[$i-1]['len']*12)*2)"); have=$(find $d -name 'f_*.jpg' -size +0 | wc -l)
  [ $have -ge $want ] && echo $d >> $T/chk/todo || echo "$n $have/$want"
done
[ -s $T/chk/todo ] && xargs -P 3 -n 1 python3 scripts/lead_check.py < $T/chk/todo
date -u +%H:%M
