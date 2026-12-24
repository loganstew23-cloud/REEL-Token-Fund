#!/bin/bash
# Copy a render helper's frames into this checkout without overwriting finished frames: fetch_frames.sh out/<slug> <branch>
# The frames stay untracked (renders/tmp is ignored). See HELPERS.md.
# Fetches into its own small clone (~/.cache/frames-clone), only this video's frames: the helper branches drag every old video's history along,
# and a shallow fetch in the main clone would harm later merges.
set -e
V=$1; BR=$2; SK=$(cd "$(dirname "$0")/.." && pwd); ROOT=$(git rev-parse --show-toplevel); cd "$ROOT"
REL=$(realpath --relative-to="$ROOT" "$SK/$V"); C=$HOME/.cache/frames-clone/${BR##*/}; mkdir -p "$(dirname "$C")"   # one clone per branch: lead_pull fetches them side by side with FETCH_ONLY=1
[ -d "$C/.git" ] || git clone -q -c gc.auto=0 -c maintenance.auto=false --filter=blob:none --depth=1 --no-checkout --single-branch --branch "$BR" "$(git remote get-url origin)" "$C"
git -C "$C" -c gc.auto=0 -c maintenance.auto=false fetch -q --depth=1 --filter=blob:none origin "$BR"
P="$REL/renders/tmp"; H=$(git -C "$C" rev-parse FETCH_HEAD)
if [ "$(cat "$C/.git/out" 2>/dev/null)" != "$H" ]; then
  rm -rf "$C/.claude"
  git -C "$C" ls-tree -r --name-only "$H" "$P/" | grep -q '/f_[0-9]*\.jpg$' && git -C "$C" checkout -q "$H" -- "$P"
  echo "$H" > "$C/.git/out"
fi
[ -n "$FETCH_ONLY" ] && exit 0
n=0
if [ -d "$C/$P" ]; then
  for f in $(cd "$C" && find "$P" -name 'f_*.jpg' -size +0); do
    if [ ! -s "$f" ]; then mkdir -p "$(dirname "$f")"; cp "$C/$f" "$f"; n=$((n+1)); fi
  done
fi
echo "copied $n frames from $BR"
for d in "$REL"/renders/tmp/shot*/; do echo -n "$(basename "$d"):$(find "$d" -name 'f_*.jpg' -size +0 | wc -l) "; done; echo
