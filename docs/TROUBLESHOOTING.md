# TROUBLESHOOTING.md — derailments and recoveries

Format per entry: **Symptom → what it means in human words → what the agent does →
what the user does (if anything).** Stay calm; none of these are the user's fault.

## "gh auth status" shows not logged in (or token expired)
- **Means:** your computer lost its permission slip for GitHub.
- **Agent:** run `gh auth login`, walk the prompts (GitHub.com → HTTPS → browser).
- **User:** types the shown code at github.com/login/device, clicks Authorize.

## Signed in as the wrong account
- **Means:** more than one GitHub account was used on this machine.
- **Agent:** `gh auth status` shows which; `gh auth logout` then re-login with the right
  one. Check the repo owner matches afterwards.
- **User:** picks the right account in the browser sign-in (check the avatar, top-right).

## No GitHub account yet
- **Means:** free account needed for the private backup.
- **Agent:** open https://github.com/signup, walk it step by step (username, email,
  password), then continue bootstrap where it left off.
- **User:** fills the signup form; reads and enters the verification the site asks for.

## Push asks for a username/password
- **Means:** git isn't using the signed-in tool for credentials.
- **Agent:** ensure gh is installed; `gh auth setup-git` to wire git to it; retry push.
  Last resort only: fine-grained personal access token (https://github.com/settings/tokens),
  stored in the OS credential helper — never in a file, never in chat.
- **User:** only if using the token path: creates it following your numbered clicks.

## The project folder already exists
- **Means:** name clash with something already there.
- **Agent:** look inside it; report in plain words what's there ("it has photos from
  2023"). Propose a different name or location. Never delete to make room.
- **User:** chooses the new name/place.

## Push rejected / "remote contains work you do not have locally"
- **Means:** the backup and the local copy disagree.
- **Agent:** `git pull --rebase`; resolve mechanically. If it's a real either/or between
  two versions of the user's work, present both in human terms and ask which to keep.
- **User:** answers the either/or in plain words, if asked.

## `xcode-select`/installer windows don't appear
- **Means:** OS installer is slow or was dismissed.
- **Agent:** re-run the trigger command; check `git --version` before advancing; if
  truly stuck, switch to the ZIP/direct-download path and say so.
- **User:** re-clicks Install when the window appears.

## Secret scan blocks a commit
- **Means:** the guard found something that looks like a key or personal data.
- **Agent:** show what matched in human words ("looks like a password for …"), move the
  real value to `.env`, leave a placeholder in code, commit again. Never `--no-verify`.
  If it's a false positive (a made-up example), adjust the fixture to be clearly fake
  (`example-abc123`) rather than disable the guard.
- **User:** usually nothing; confirms if real data must stay.

## Network/proxy errors during clone or push
- **Means:** the road to GitHub is blocked right now.
- **Agent:** retry once, then diagnose (`ping github.com`, check VPN/corporate network),
  fall back to working locally — commits still save on the computer — and push later;
  tell the user work is safe but not yet backed up.
- **User:** connects to a different network if asked.
