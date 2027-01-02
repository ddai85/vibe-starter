# BOOTSTRAP.md — first-run setup state machine

Run the phases **in order**. Never skip the verification phase. Talk to the user in
plain English between phases ("Now I'll set up a private backup on GitHub — this takes
about a minute."). One user action per message; wait for it.

## Phase 0 — state check

1. Read `SETUP.md`. If `STATUS: DONE`, stop — bootstrap already ran; do normal work.
2. Only proceed if the user expressed project intent or asked to set up. Otherwise answer
   their question and wait.

## Phase 1 — the interview

Ask, one at a time:

1. **Project name** — offer to tidy it into a folder-safe form (`Recipe Box` → `recipe-box`).
2. **What it does** — one sentence is enough.
3. **Where it should live** — suggest `~/Projects/<name>`; accept any path. Check the
   folder doesn't already exist. If the parent (`~/Projects`) doesn't exist, say you'll
   create it and do so.
4. **How finished work should land** — ask in plain English:

   > "Two ways your coding agent can finish work: **(A) Automatic** — it saves, backs up,
   > and folds everything into the main copy itself; you never touch git. **(B) With your
   > approval** — it still saves and backs up, but each finished piece waits as a
   > 'pull request' (a proposal on GitHub), and **you** press the merge button whenever
   > you feel it's ready. Which do you prefer?"

   **This question must always travel with its own explanation.** The quote above is the
   *minimum* wording — send it whole, letters and descriptions in the same message. Never
   ask a bare "A or B?", "which mode?", or "automatic or gated?" — the letters mean nothing
   on their own, and the user has likely forgotten the context by then (setup chats are
   long). If the user answers with confusion ("A or B what?", "what are the options?"),
   re-send the full quote from scratch — not just the letters again. A bare letter *from
   the user* is a fine answer; a bare letter from *you* is not a question.

   Offer **A** if they have no opinion — it's the simplest. Record the answer; it's binding
   for the whole project (write it into `SETUP.md`, and it governs rule 5 of `AGENTS.md`).
   A user can switch modes later just by asking ("from now on, let me approve merges").

Then confirm in one plain sentence and wait for yes:
> "I'll create **recipe-box** — a place to keep track of family recipes — in
> `~/Projects/recipe-box`, with a **private** backup on GitHub that only you can see. Okay?"

## Phase 2 — pre-flight

Detect, don't ask. Run and record:

```bash
uname -s          # Darwin=macOS, Microsoft*=WSL; if Windows without WSL use winget paths
git --version
gh --version      # GitHub's official command-line tool
python3 --version # enables the automatic safety scan
node --version    # optional, useful for web projects
```

For anything missing, give numbered steps for that OS. You run every step you're able
to; only hand the user steps that need their eyes, browser, or password.

**Missing git**
- macOS: run `xcode-select --install` — a window opens; tell the user to click **Install**
  and **Agree**, then wait (~5–15 min; keep going when it finishes).
- Windows: run `winget install --id Git.Git -e --source winget` (accept terms if asked).
- Linux: `sudo apt-get install -y git` or `sudo dnf install -y git`.
- Verify with `git --version` before continuing.

**Missing gh** (needed to create the private backup repo)
- macOS with Homebrew: `brew install gh`. Without Homebrew: have the user open
  https://github.com/cli/cli/releases/latest, download the `.pkg` (Mac) file, double-click
  it, and click through **Continue → Install**; then verify with `gh --version` in a new terminal.
- Windows: `winget install --id GitHub.cli -e` (new terminal afterwards).
- Linux: https://github.com/cli/cli#installation (apt/dnf repo instructions).
- Last resort only: skip gh and use the web path in Phase 4b.

**Missing python3** — not required. Note in the record that automatic safety scanning
will be **off**, and say so out loud at the end. Never fail bootstrap over it.

## Phase 3 — create the project

1. Copy the template (everything **except** its `.git` folder) into the chosen path:
   `cp -R <template>/* <dest>/` plus dotfiles, or a fresh download for the ZIP path.
2. `cd <dest> && git init -b main`
3. Identity (see Phase 4 if not authenticated yet). Default to GitHub's privacy address
   so the user's real email is never published:
   ```bash
   gh api user --jq '"\(.id)+\(.login)@users.noreply.github.com"'
   git config user.name "<whatever the user prefers>"
   git config user.email "<the noreply address>"
   ```
   (Repository-local config only — never `--global` unless asked.)

## Phase 4 — the private GitHub backup

**4a. Preferred path — gh:**
1. Signed in? `gh auth status`. If not: run `gh auth login`, then walk the user through
   its prompts choosing **GitHub.com → HTTPS → Login with a browser** — they see a code,
   open github.com/login/device, type it, click **Authorize**. One action per message.
2. If they have no GitHub account: open https://github.com/signup, walk the sign-up steps
   (username, email — any email works since commits will use noreply, password), then return.
3. Create the repo — this is a **confirmation gate**; you already confirmed in Phase 1,
   so proceed and announce: `gh repo create <name> --private --source . --remote origin --push`
   (run from `<dest>` after the first commit in Phase 6, or create first and push later).

**4b. Fallback — web (no gh available):** have the user open https://github.com/new,
pick the same name, choose the **Private** radio button, click **Create repository**.
Then `git remote add origin <url>` and get `gh` installed (Phase 2) for authentication.
If pushing asks for credentials and gh truly isn't possible, a fine-grained personal
access token is the last resort: https://github.com/settings/tokens — walk them through
it and store it via the OS credential helper, never in a file.

## Phase 5 — safety gates (mandatory, before first push)

Follow `docs/SAFETY.md` §"Setup gates":
1. **Private check:** `gh repo view --json visibility -q .visibility` (or read the web
   page). If **PUBLIC**: stop, say plainly *"The backup is currently visible to everyone —
   I need to make it private before saving anything to it."* Change it
   (`gh repo edit --visibility private`) or have the user click **Settings → Danger Zone →
   Change visibility**. Re-verify. Never push to a public remote at this stage.
2. **Secret scan:** run `python3 scripts/secret-scan.py --all`. Fix anything it flags
   before committing. If python3 is missing, say the automatic scan is off.
3. **Install the commit guard** (if python3 exists): copy `scripts/pre-commit` to
   `.git/hooks/pre-commit` and `chmod +x` it. Record whether this succeeded.

## Phase 6 — first save

1. Replace this template's `README.md` with a real README for the user's project
   (name, what it does, how to run it locally — keep it short and friendly).
2. Commit: `git add -A && git commit -m "Started <name>"` — the guard should fire; if it
   blocks, fix what it found, never bypass it with `--no-verify`.
3. Push: `git push -u origin main`.

## Phase 7 — rewrite `SETUP.md`, then show the checklist

Overwrite `SETUP.md` with:

```markdown
# Setup record
STATUS: DONE
Project: <name> — <one-sentence description>
Location: <absolute path>
Remote: <github url> (private, verified <date>)
Safety scan at commit: <active | OFF — python3 missing>
GitHub account: <login>
Git mode: <automatic | gated (user approves pull requests)>
```

Then show the user, in this spirit (plain words, every line true):

> ✅ **<name> is ready.**
> - Your project lives in `~/Projects/<name>` on this computer.
> - It's backed up on GitHub, **private — only you can see it**.
> - You're signed in as **<login>**, and your real email stays hidden.
> - I'll save and back up your work automatically from now on — you never have to.
> - How finished work lands: **<automatic — I fold it into the main copy | gated — each
>   piece waits as a pull request on GitHub and you press merge when you're happy>**.
>
> What would you like to build first?

If any checklist line is not true, say what's missing and fix it before offering to build.
