---
name: handoff
description: Move the work to a fresh chat with nothing lost. Use when the context watcher says "Handoff time" (230k of the 250k cap), when the user says "handoff", "new chat" or "fresh session", or before a chat would be compacted. Never compact; hand off.
---

# Handoff

The new chat knows only what is in the file. Write it so a stranger could carry on without asking the user anything again.

## 1. Stop at a safe point
- Finish or undo the half-done edit. Do not start anything new.
- Commit and push all work to the session branch. Renders and other gitignored files die with this machine: push the ones that matter (`git add -f`, on a frames branch) or say they must be made again.

## 2. Write `.claude/HANDOFF.md` (one file, overwritten each time; git keeps the old ones)
A video also gets its `out/<slug>/STATUS.md` updated; link to it, don't repeat it. The repo is public: no emails, keys or private details.
Write facts, not a diary. Exact names, paths, commands, numbers. Use these headings, "none" where empty:

1. **Goal**: what the user wants, and their last request word for word.
2. **Where it stands**: done and checked / done but not checked / not started. Branch + last commit.
3. **Next step**: the very next action, with the exact command or file:line. Then the steps after it, in order.
4. **Waiting on the user**: the open question, or "nothing, carry on".
5. **Decisions**: what was chosen and why; what the user said no to (quote them).
6. **User rules said in this chat** that are not yet in `CLAUDE.md`, a skill or memory. Better: save them there now and link.
7. **Files that matter**: path + one line each. Only those the next chat needs.
8. **Still running**: helper sessions (ids, branch, what each does), scheduled tasks (ids, time), watched PRs, background jobs that will die here.
9. **Traps**: what failed, the reason, the fix. So nobody tries it twice.
10. **How to check it works**: commands, and what good output looks like.

## 3. Test the file
Read it once as if you know nothing. Can you answer: What do I do first? With which command? What must I not do? What did the user already approve? What is unproven? Fix every gap. Then look back through this chat for user messages the file misses.

## 4. Open the new chat
1. Commit + push: `git add .claude/HANDOFF.md && git commit && git push`. Note the commit id.
2. `mcp__claude-code-remote__create_session` with `source_url` = this repo, `source_revision` and `outcome_branch` = the session branch, `title` = `<task> (part <n+1>)`, and this `prompt`:
   > This chat carries on from an earlier one that got full. Read `.claude/HANDOFF.md` (commit `<id>`) first, then the files it names. Reply to the user in 3 short lines: what we are making, where it stands, what you do next. Then carry on with "Next step". If "Waiting on the user" has a question, ask it and stop.
3. Check it: `get_session`, then `list_events` (kinds `["assistant"]`) about a minute later. It must have read the file and named the right next step. If not, send the missing part with `send_message`.
4. Move what is tied to this chat: make its scheduled reminders again for the new session (`persistent_session_id`), then delete the old reminders. Tell running helpers the new session id. Unsubscribe from PRs here; the new chat subscribes.

## User asleep or away
- Never wait for the user to open the link: the new chat starts and carries on by itself. Only a question that truly blocks the work may stop it; do everything else first.
- A usage limit may hit: the working chat sets ONE `send_later` to itself for the reset time ("Carry on from `.claude/HANDOFF.md`"). At a handoff the new chat gets its own reminder and the old one is deleted.
- The push notification names the new chat's title, so the user finds it in the morning.

## 5. Tell the user (never skip)
Send a push notification if that tool exists, and end with this as the whole last message:

> **This chat is full. We carry on here: https://claude.ai/code/<session_id>**
> Done: … Next: … Needs from you: nothing / …

From then on do no more work in this chat and never push from it: two chats on one branch would clash. Any new message here gets the link again.

**No `create_session` tool (own computer), or it fails:** say so, and give the user the prompt above in a code block to paste into a new chat on the same branch.
