# DEPLOYMENT.md — local by default

Projects from this template **run on the user's computer**. That's the safe, free,
private default, and it's enough for most beginner projects.

## When the user asks to "put it online"

Slow down intelligently, in plain English, before doing anything:

1. **Ask who it's for.** "Just me" usually means local is fine. "My family club" means
   a real host makes sense.
2. **Explain what deploying changes** in one breath: *"Online means strangers can find
   it, and anything inside it — including personal data — can be seen. It can also cost
   money."*
3. **Present options with costs**, e.g.:
   - Static pages (HTML/JS only): GitHub Pages (free, private-repo features may need a
     paid plan), Netlify, Cloudflare Pages — free tiers are usually plenty.
   - Needs a server or database: Render, Railway, Fly.io, VPS — free tiers are limited;
     expect a few dollars a month; **databases change the privacy posture** (real user
     data now sits on someone else's computer).
4. **Confirmation gate:** deploying, creating any account, or entering any payment
   detail requires an explicit yes. Never start a paid service without stating the price
   model in plain words first.

## Hard rules when deploying

- **Never deploy a file containing secrets.** Server keys belong on the server's
  environment settings, not in the shipped code. Anything the browser can load, the
  browser can read — treat it as public.
- **Personal data of anyone other than the user goes public only with explicit,
  informed confirmation** — name who, what data, where it will be visible.
- Prefer the smallest public surface: if only one page needs to be public, publish that.
- After deploying, say the public URL out loud and restate, once, that the world can see it.
- The private GitHub backup stays private; deploying the app ≠ opening the code.

## Un-deploying

If asked to take something down: remove the host/site, and if real data had been
public, say plainly that copies may linger (search engines, archives) — same honesty
rule as SAFETY.md §5.
