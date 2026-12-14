#!/bin/bash
# Copy a render helper's frames into this checkout without overwriting finished frames: fetch_frames.sh out/<slug> <branch>
# The frames stay untracked (renders/tmp is ignored). See HELPERS.md.
set -e
V=$1; BR=$2; SK=$(cd "$(dirname "$0")/.." && pwd); ROOT=$(git rev-parse --show-toplevel); cd "$ROOT"
REL=$(realpath --relative-to="$ROOT" "$SK/$V")
git fetch -q origin "$BR"
n=0
for f in $(git diff --name-only HEAD FETCH_HEAD -- "$REL/renders/tmp" | grep '/f_[0-9]*\.jpg$'); do
  if [ ! -s "$f" ]; then mkdir -p "$(dirname "$f")"; git show "FETCH_HEAD:$f" > "$f"; n=$((n+1)); fi
done
echo "copied $n frames from $BR"
for d in "$REL"/renders/tmp/shot*/; do echo -n "$(basename "$d"):$(find "$d" -name 'f_*.jpg' -size +0 | wc -l) "; done; echo
