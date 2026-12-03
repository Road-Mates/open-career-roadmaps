"""No secret may be committed: API keys, JWTs, private keys, tokens, or env files.

The export reads its credentials from the environment at run time only; nothing it needs belongs in git.
"""

import re
import sys

from _files import read_text, tracked_files

PATTERNS = [
    ("JWT (Supabase anon/service key or similar)", re.compile(r"eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")),
    ("Supabase secret/publishable key", re.compile(r"\bsb_(secret|publishable)_[A-Za-z0-9_-]{16,}")),
    ("Supabase access token", re.compile(r"\bsbp_[A-Za-z0-9]{20,}")),
    ("GitHub token", re.compile(r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}|\bgithub_pat_[A-Za-z0-9_]{40,}")),
    ("OpenAI/Anthropic key", re.compile(r"\bsk-(ant-|proj-)?[A-Za-z0-9_-]{24,}")),
    ("Stripe key", re.compile(r"\b(sk|rk)_live_[A-Za-z0-9]{16,}")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("Telegram bot token", re.compile(r"\b\d{8,10}:AA[A-Za-z0-9_-]{30,}\b")),
    ("Private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("Postgres URL with password", re.compile(r"postgres(ql)?://[^:\s/]+:[^@\s]{6,}@")),
    ("Assigned secret", re.compile(r"(?i)\b[A-Z0-9_]*(SERVICE_ROLE|SECRET|PASSWORD|API_KEY|ACCESS_TOKEN)[A-Z0-9_]*\s*[:=]\s*['\"]?[A-Za-z0-9_\-./+]{16,}")),
]
FORBIDDEN_FILES = re.compile(r"(^|/)(\.env(\..*)?|.*\.pem|id_rsa.*|.*\.p12|credentials\.json|service-account.*\.json)$")
ALLOWED_FILES = {".env.example"}
SKIP = {"scripts/checks/check_secrets.py", "tests/test_checks.py"}


def main():
    hits = []
    for rel, path in tracked_files():
        name = rel.rsplit("/", 1)[-1]
        if FORBIDDEN_FILES.search(rel) and name not in ALLOWED_FILES:
            hits.append(f"  {rel}: this kind of file must never be committed")
            continue
        if rel in SKIP:
            continue
        text = read_text(path)
        if text is None:
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            for label, pattern in PATTERNS:
                if pattern.search(line):
                    hits.append(f"  {rel}:{lineno}: looks like a {label}")
    for h in hits:
        print(h)
    if hits:
        print(f"{len(hits)} possible secret(s): remove them, and rotate anything real")
        return 1
    print("no secrets found in tracked files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
