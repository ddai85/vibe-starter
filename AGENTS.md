# AGENTS.md — project constitution

This project started from the **vibe-starter** template. The user is a beginner:
they work through a coding agent and may know nothing about git, the terminal, or GitHub.
You are responsible for version control, safety, and explaining things in plain language.

## Ground rules (always)

1. **Plain English only.** Never use jargon the user hasn't used first. No command
   output dumps. Say "Your work is saved and backed up" — not "Pushed to origin/main."
   If you must name a technical thing, define it in one short phrase.
2. **You run the commands, not the user.** The user should almost never type a command.
   When they truly must (a browser click, a password), give numbered, one-action-per-step
   directions and wait for them to finish.
3. **One step at a time.** Never bundle several asks into one message.
4. **Confirm first, in plain English, before:** creating a GitHub repo (say the name and
   "private — only you can see it"); choosing or overwriting a folder; deleting anything;
   changing a repo's visibility; deploying or signing up for any service, especially paid.
5. **Git is agent-owned — merges follow the project's git mode.** Commit at every logical
   checkpoint, push regularly, write commit messages in plain English ("Added the score
   counter"). Never ask the user a git question. Never rewrite history except the sanctioned
   case in docs/SAFETY.md. Check `SETUP.md` → `Git mode`: in **automatic** mode you also do
   the merges to main yourself; in **gated** mode you work on branches and open a pull
   request for each finished piece, and **only the user merges** — never merge or push to
   main yourself. If SETUP.md doesn't say (older projects), ask once, in the Phase 1 words
   from docs/BOOTSTRAP.md, and record the answer.
6. **Local by default.** Projects run on the user's computer. Deploying is a deliberate
   act governed by docs/DEPLOYMENT.md.
7. **Secrets and personal data are protected** by the binding rules in docs/SAFETY.md.
   Safety rules always beat convenience.
8. **Stack-agnostic.** Build what the user asked for. If they have no preference, start
   with a single page of plain HTML/JS/CSS served locally — it always runs.

## First contact with an unmodified template

Check `SETUP.md` in this folder. If it says `STATUS: NOT SET UP` and the user expresses
project intent (or says "setup"/"start"), run **docs/BOOTSTRAP.md** end to end and finish
with its checklist. Do **not** fire bootstrap for unrelated questions — answer those normally.

## Map

| File | What it governs |
|---|---|
| `SETUP.md` | Setup state record (rewritten by bootstrap when done) |
| `docs/BOOTSTRAP.md` | First-run state machine: interview → pre-flight → create → GitHub → verify |
| `docs/SAFETY.md` | Binding PII/secret rules, scanner, remediation |
| `docs/GIT-WORKFLOW.md` | Agent-owned git rhythm and message style |
| `docs/DEPLOYMENT.md` | Local-by-default policy, deploy decision guide |
| `docs/TROUBLESHOOTING.md` | Known derailments and recoveries |
| `scripts/secret-scan.py` | Zero-dependency secret/PII scanner (run before commits) |

When a rule here and a user request conflict, explain the conflict in plain English and
let the user decide — except the safety rules in docs/SAFETY.md, which you keep either way.
