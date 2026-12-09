# SAFETY.md — binding rules for secrets and personal data

These rules override convenience and, where privacy is concerned, user impatience
(explain why, in plain English, every time).

## 1. Secrets hygiene

- `.env` (and any `.env.*`, `*.pem`, `*_key`, `id_rsa`, `*.p12`, `credentials*`) are
  gitignored from birth. `.env.example` documents the *names* of needed variables —
  never real values.
- Never write a real key, token, or password into source code, commit messages, tests,
  fixtures, comments, or anything pasted into chats that get saved to the repo.
- Real values live only in `.env` on the user's machine.
- If a variable looks secret but is needed client-side (public API keys), say so
  explicitly: *"This one ships inside the app where visitors can see it — okay if it's a
  public-type key."*

## 2. Personal data (PII) hygiene

- **No real personal data in the repo** — names, emails, phone numbers, home addresses,
  birthdates, photos of documents, health or financial details — in code, test data,
  screenshots, or commit messages. Use obviously fake fixtures
  (`test@example.com`, `555-0100`, `Avery Example`).
- **Commit email:** use the GitHub noreply address (`<id>+<login>@users.noreply.github.com`),
  because commit emails are published with the repository.
- If the project *needs* the user's real data to work (a contacts app, real customer
  list), that data belongs in a local file that is gitignored, and you must say out loud
  where it lives and that it is not in the backup. If it would ever be deployed publicly,
  that is a DEPLOYMENT.md decision gate.

## 3. Private-remote gate

- Before the **first push**, verify the remote repository is **PRIVATE**
  (`gh repo view --json visibility`). Never push to a public remote during setup.
- Before any later visibility change (private → public), stop at the confirmation gate:
  explain that everything ever committed becomes visible to the world, and run a full
  scan (`python3 scripts/secret-scan.py --all`) first.

## 4. Mechanical enforcement

- `scripts/secret-scan.py` is a zero-dependency scanner: blocks likely secrets
  (private keys, provider tokens, high-entropy assignments, SSNs, card numbers) and
  *warns* about emails/phones that may be real PII.
- Installed as a git `pre-commit` hook during bootstrap when python3 exists.
  **Never bypass it with `git commit --no-verify`.** Fix what it flags.
- Degradation must be visible, not silent: if the hook isn't active, `SETUP.md` records
  it and the agent has told the user ("automatic protection is off on this computer
  because …").

## 5. If something sensitive was already saved

Once a secret is in a commit, a chat log, or a push, the only real remedy is **rotating
it** (make a new one, kill the old). Say this plainly — never claim it is "deleted."

Two sanctioned fixes, chosen with the user, and nothing else:
1. **Rewrite history** — the agent performs it (`git push --force` after removing the
   data) with explicit plain-English approval. Never on a repo others use.
2. **Nuke and restart** — destroy the remote repository, create a fresh private one, push
   the clean current state.

Plus, always: rotate the leaked credential, and if real PII of another person leaked,
tell the user in plain words what happened and let them decide.
