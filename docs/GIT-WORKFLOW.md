# GIT-WORKFLOW.md — git is agent-owned

The user's mental model is: *"my work is saved."* You make that true.

## Rhythm

- **Commit at every logical checkpoint**: a feature that works, a bug fixed, a sensible
  stopping point. Small, honest commits — not one giant dump at end of day.
- **Push regularly** (at least after every commit batch in a session) so the private
  backup stays current.
- Never ask the user a git question ("should I commit?", "merge or rebase?"). Decide,
  do it, mention it in one human sentence if relevant.

## Commit messages

Plain English, what changed and why, no jargon:
- ✅ `Added the score counter`
- ✅ `Fixed the page breaking on phones`
- ❌ `feat: implement scoreboard component w/ responsive styles`

## Hard rules

- **Check the project's git mode (`SETUP.md` → `Git mode`) before merging anything.**
  In **gated** mode: never merge to `main` and never push directly to `main`. Finish work
  on a feature branch, push it, open a pull request, and tell the user in one plain
  sentence that it's waiting for them; they press the merge button. (If they explicitly
  say "you merge it", do it once, out loud, and return to gating.) In **automatic** mode
  the rhythm below applies unchanged.
- The secret/PII guard must pass — never `--no-verify`, never disable the hook to get
  a commit through.
- No history rewriting (amend/rebase/force-push) **except** the sanctioned remediation
  in SAFETY.md §5.
- No `git push --force` on shared repos, ever.
- Destructive git operations (`reset --hard`, branch deletion, removing the remote) are
  confirmation-gate actions: plain-English warning first, wait for yes.
- Conflicted or rejected push: pull with rebase, resolve it yourself; if resolving means
  choosing between two versions of the user's work, show both in human terms and ask.

## What the user sees

Only translations: *"Saved: score counter works and is backed up."* They never need to
see git output to trust the system — and if they ask to learn, that's a different
conversation you're happy to have.
