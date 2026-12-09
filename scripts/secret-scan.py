#!/usr/bin/env python3
"""secret-scan.py — zero-dependency secret & PII scanner for vibe-starter.

Usage:
  secret-scan.py --staged    scan files staged for commit (used by pre-commit hook)
  secret-scan.py --all       scan the whole repository working tree
  secret-scan.py FILE...     scan specific files

Exit code 1 if anything is BLOCKED (likely secrets / hard PII).
Warnings (possible PII) do not block but must be shown and considered.
"""
import base64
import math
import os
import re
import subprocess
import sys

# Paths never scanned (they legitimately contain pattern text or placeholders).
SKIP_PATHS = {
    "scripts/secret-scan.py",
    ".env.example",
    "LICENSE",
}
SKIP_DIR_NAMES = {".git", "node_modules", ".venv", "venv", "dist", "build", "__pycache__",
                  ".next", ".cache", "vendor"}
SKIP_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".zip",
                 ".gz", ".tar", ".mp3", ".mp4", ".mov", ".woff", ".woff2", ".ttf",
                 ".pyc", ".so", ".dylib", ".exe", ".db", ".sqlite", ".sqlite3"}

# Placeholder / obviously-fake values that must not trip the generic rules.
PLACEHOLDER_RE = re.compile(
    r"(?i)(your[-_ ]?(key|token|secret|password)|changeme|placeholder|example|dummy|"
    r"test[-_ ]?(key|token|secret)|xxx+|<[^>\s]{1,60}>|\$\{[A-Z0-9_]+\}|process\.env|"
    r"os\.environ|readme)"
)
FAKE_EMAIL_DOMAINS = ("example.com", "example.org", "example.net", "test", "localhost")

ERROR_RULES = [
    ("private key", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")),
    ("aws access key", re.compile(r"\b(AKIA|ASIA|ABIA|ACCA)[0-9A-Z]{16}")),
    ("github token", re.compile(r"\b(gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,})\b")),
    ("stripe live key", re.compile(r"\b[sp]k_live_[A-Za-z0-9]{16,}\b")),
    ("slack token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("google api key", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b")),
    ("openai-style key", re.compile(r"\bsk-(proj-)?[A-Za-z0-9_\-]{20,}\b")),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{5,}\b")),
    ("us ssn", re.compile(r"\b\d{3}-\d{2}-\d{4}\b")),
    ("card number", re.compile(r"\b(?:\d[ -]?){13,16}\b")),
    ("secret assignment", re.compile(
        r"(?i)\b(api[_ -]?key|secret[_ -]?key|access[_ -]?token|auth[_ -]?token|"
        r"client[_ -]?secret|pass(word|wd))\b\s*[:=]\s*['\"][^'\"]{10,}['\"]")),
]

WARN_RULES = [
    ("possible email", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("possible phone number", re.compile(r"(\+?1[ .-]?)?\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}\b")),
    ("long high-entropy token", re.compile(r"\b[A-Za-z0-9+/]{40,}={0,2}\b")),
]

FAKE_PHONE_RE = re.compile(r"[-. ]555[-. ]?\d{4}$|\b555-\d{4}\b|\+1555555\d{4}")


def is_probably_text(path):
    if os.path.splitext(path)[1].lower() in SKIP_SUFFIXES:
        return False
    try:
        with open(path, "rb") as f:
            chunk = f.read(4096)
    except OSError:
        return False
    return b"\x00" not in chunk


def entropy(token):
    counts = {}
    for ch in token:
        counts[ch] = counts.get(ch, 0) + 1
    n = len(token)
    return -sum((c / n) * math.log2(c / n) for c in counts.values())


def scan_lines(rel, lines):
    """Yield (level, rule, lineno, snippet)."""
    for i, line in enumerate(lines, 1):
        low = line.strip()
        for name, rx in ERROR_RULES:
            for m in rx.finditer(line):
                frag = m.group(0)
                if PLACEHOLDER_RE.search(line):
                    continue
                if name == "card number" and not luhn_ok(frag):
                    continue
                yield ("BLOCKED", name, i, frag[:60])
        for name, rx in WARN_RULES:
            for m in rx.finditer(line):
                frag = m.group(0)
                if name == "possible email":
                    dom = frag.split("@")[-1].lower()
                    if any(dom == d or dom.endswith("." + d) or "noreply" in dom
                           or "github" in dom for d in FAKE_EMAIL_DOMAINS):
                        continue
                if name == "possible phone number" and FAKE_PHONE_RE.search(frag):
                    continue
                if name == "long high-entropy token":
                    if PLACEHOLDER_RE.search(line) or entropy(frag) < 4.0:
                        continue
                    try:  # pure base64 of readable text is usually fine
                        dec = base64.b64decode(frag + "==", validate=False)
                        if all(32 <= b < 127 for b in dec[:32]) and len(dec) > 8:
                            continue
                    except Exception:
                        pass
                yield ("warn", name, i, frag[:60])


def luhn_ok(candidate):
    digits = [int(c) for c in candidate if c.isdigit()]
    if not 13 <= len(digits) <= 16:
        return False
    total = 0
    for idx, d in enumerate(reversed(digits)):
        if idx % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def iter_files_all(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIR_NAMES]
        for fn in filenames:
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root)
            if rel in SKIP_PATHS or rel.startswith("scripts/secret-scan"):
                continue
            yield rel, full


def files_to_scan(mode, args):
    root = repo_root()
    if mode == "--all":
        return [(rel, os.path.join(root, rel)) for rel, _ in iter_files_all(root)]
    if mode == "--staged":
        out = subprocess.run(["git", "-C", root, "diff", "--cached", "--name-only",
                              "-z"], capture_output=True, text=True).stdout
        files = []
        for rel in out.split("\0"):
            if not rel or rel in SKIP_PATHS or rel.startswith("scripts/secret-scan"):
                continue
            full = os.path.join(root, rel)
            if os.path.isfile(full):
                files.append((rel, full))
        return files
    return [(os.path.relpath(os.path.abspath(a), root), os.path.abspath(a)) for a in args]


def repo_root():
    try:
        r = subprocess.run(["git", "rev-parse", "--show-toplevel"],
                           capture_output=True, text=True)
        if r.returncode == 0:
            return r.stdout.strip()
    except OSError:
        pass
    return os.getcwd()


def main(argv):
    mode = argv[0] if argv and argv[0] in ("--all", "--staged") else None
    targets = files_to_scan(mode, argv[1:] if mode else argv)
    blocked, warned = 0, 0
    for rel, full in targets:
        if not is_probably_text(full):
            continue
        try:
            with open(full, "r", encoding="utf-8", errors="replace") as f:
                findings = list(scan_lines(rel, f.readlines()))
        except OSError:
            continue
        for level, rule, lineno, snippet in findings:
            print(f"{level} {rel}:{lineno}: [{rule}] {snippet}")
            if level == "BLOCKED":
                blocked += 1
            else:
                warned += 1
    if blocked:
        print(f"\nCOMMIT BLOCKED: {blocked} likely secret(s)/hard PII found "
              f"({warned} warning(s)). Move real values to .env and keep only "
              f"placeholders in code. Docs: docs/SAFETY.md")
        return 1
    if warned:
        print(f"\n{warned} warning(s): possible real personal data above. "
              f"If it's real, replace with obviously-fake test data (see docs/SAFETY.md §2).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
