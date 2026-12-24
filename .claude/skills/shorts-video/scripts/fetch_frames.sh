#!/bin/bash
# Copy a render helper's frames into this checkout without overwriting finished frames: fetch_frames.sh out/<slug> <branch>
# The frames stay untracked (renders/tmp is ignored). See HELPERS.md.
# Fetches into its own small clone (~/.cache/frames-clone), only this video's frames: the helper branches drag every old video's history along,
# and a shallow fetch in the main clone would harm later merges.
set -e
V=$1; BR=$2; SK=$(cd "$(dirname "$0")/.." && pwd); ROOT=$(git rev-parse --show-toplevel); cd "$ROOT"
REL=$(realpath --relative-to="$ROOT" "$SK/$V"); C=${FRAMES_CLONE:-$HOME/.cache/frames-clone}
[ -d "$C/.git" ] || git clone -q --filter=blob:none --depth=1 --no-checkout --single-branch --branch "$BR" "$(git remote get-url origin)" "$C"
git -C "$C" -c gc.auto=0 -c maintenance.auto=false fetch -q --depth=1 --filter=blob:none origin "$BR"
n=0; rm -rf "$C/.claude"
if git -C "$C" ls-tree -r --name-only FETCH_HEAD "$REL/renders/tmp/" | grep -q '/f_[0-9]*\.jpg$'; then
  git -C "$C" checkout -q FETCH_HEAD -- "$REL/renders/tmp"
  for f in $(cd "$C" && find "$REL/renders/tmp" -name 'f_*.jpg' -size +0); do
    if [ ! -s "$f" ]; then mkdir -p "$(dirname "$f")"; cp "$C/$f" "$f"; n=$((n+1)); fi
  done
fi
echo "copied $n frames from $BR"
for d in "$REL"/renders/tmp/shot*/; do echo -n "$(basename "$d"):$(find "$d" -name 'f_*.jpg' -size +0 | wc -l) "; done; echo
