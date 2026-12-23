#!/usr/bin/env python3
"""Context watcher (hook: UserPromptSubmit + PostToolUse). Tells Claude to run the `handoff` skill before the chat passes 250k tokens.
Auto-compact is off in .claude/settings.json, so this is what keeps a chat from filling up. Any error = stay silent, never block work.
  WARN: finish the step, start nothing big.   HANDOFF: hand off now, so the file + new session are done before CAP."""
import json, os, sys, tempfile
CAP, HANDOFF, WARN, REPEAT = 250_000, 230_000, 200_000, 10_000

def used(path, chunk=4_000_000):
    """Tokens in the last main-chat reply (input + cache). Reads only the end of the file. 0 after a compact/clear."""
    with open(path, 'rb') as f:
        f.seek(0, 2); f.seek(max(0, f.tell() - chunk)); lines = f.read().split(b'\n')
    for l in reversed(lines):
        if b'"compact_boundary"' in l:
            try:
                if json.loads(l).get('subtype') == 'compact_boundary': return 0
            except ValueError: pass
        if b'"usage"' not in l: continue
        try: d = json.loads(l)
        except ValueError: continue
        u = (d.get('message') or {}).get('usage') if d.get('type') == 'assistant' and not d.get('isSidechain') else None
        if u:
            n = sum(u.get(k) or 0 for k in ('input_tokens', 'cache_read_input_tokens', 'cache_creation_input_tokens', 'output_tokens'))
            if n: return n
    return 0

def main():
    d = json.load(sys.stdin)
    if d.get('agent_id'): return                                   # build agents have their own context
    n = used(d['transcript_path']); level = 2 if n >= HANDOFF else 1 if n >= WARN else 0
    st = os.path.join(tempfile.gettempdir(), f"ctxwatch-{d.get('session_id', 'x')}.json")
    try: old = json.load(open(st))
    except Exception: old = {'level': 0, 'at': 0}
    if n < old['at'] - 50_000: old = {'level': 0, 'at': 0}           # context got smaller (clear/compact): start over
    if level == 0 or (level == old['level'] and (level == 1 or n < old['at'] + REPEAT)): return
    json.dump({'level': level, 'at': n}, open(st, 'w')); k = f'{n // 1000}k of {CAP // 1000}k tokens'
    msg = (f'CONTEXT {k}. Handoff time: stop at the nearest safe point and run the `handoff` skill now (user rule: never compact, always hand off, '
           'and show the user the link to the new chat). If the handoff is already done, only point the user to that link.') if level == 2 else (
           f'CONTEXT {k}. Finish the current step and start nothing big here. The `handoff` skill runs at {HANDOFF // 1000}k.')
    print(json.dumps({'hookSpecificOutput': {'hookEventName': d.get('hook_event_name', 'PostToolUse'), 'additionalContext': msg}}))

try: main()
except Exception: pass
