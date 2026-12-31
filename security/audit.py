#!/usr/bin/env python3
"""Read-only repository hygiene and high-confidence secret-pattern audit.

Only paths, line numbers, and rule identifiers are printed. Matched values are
never written to logs. This is a defense-in-depth check, not a replacement for
GitHub secret scanning or provider-side credential rotation.
"""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
BLOCKED_NAMES = {
    ".env",
    ".env.local",
    ".env.production",
    "panzz-config.php",
    "id_rsa",
    "id_ed25519",
}
BLOCKED_SUFFIXES = {".pem", ".p12", ".pfx", ".key"}
SKIP_DIRS = {".git", "node_modules", "vendor", ".venv", "__pycache__"}
MAX_TEXT_FILE_BYTES = 2 * 1024 * 1024

# High-confidence token formats only. Patterns intentionally avoid generic
# assignments such as API_KEY=... to reduce false positives.
SECRET_PATTERNS = (
    ("AWS_ACCESS_KEY_ID", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GITHUB_TOKEN", re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{20,}\b")),
    ("GITHUB_FINE_GRAINED_TOKEN", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("STRIPE_LIVE_SECRET", re.compile(r"\b(?:sk|rk)_live_[A-Za-z0-9]{20,}\b")),
    ("GOOGLE_API_KEY", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("PEM_PRIVATE_KEY", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
)


def scan_content(content: str):
    """Return (line_number, rule_id) findings without returning matched text."""
    findings = []
    for line_number, line in enumerate(content.splitlines(), start=1):
        for rule_id, pattern in SECRET_PATTERNS:
            if pattern.search(line):
                findings.append((line_number, rule_id))
    return findings


def scan_repository(root: Path):
    findings = []
    for path in root.rglob("*"):
        if path.is_symlink() or any(part in SKIP_DIRS for part in path.parts):
            continue
        if not path.is_file():
            continue

        relative = str(path.relative_to(root))
        if path.name.lower() in BLOCKED_NAMES or path.suffix.lower() in BLOCKED_SUFFIXES:
            findings.append((relative, 0, "SENSITIVE_FILENAME"))
            continue

        try:
            if path.stat().st_size > MAX_TEXT_FILE_BYTES:
                continue
            raw = path.read_bytes()
            if b"\x00" in raw:
                continue
            content = raw.decode("utf-8")
        except (OSError, UnicodeDecodeError):
            continue

        for line_number, rule_id in scan_content(content):
            findings.append((relative, line_number, rule_id))
    return findings


def main():
    findings = scan_repository(ROOT)
    if findings:
        print("Potential secret exposure or sensitive file detected:")
        for path, line_number, rule_id in findings:
            location = f"{path}:{line_number}" if line_number else path
            print(f" - {location} [{rule_id}]")
        print("No matched secret values were printed.")
        return 1

    print("Repository audit passed: no blocked filenames or high-confidence secret patterns found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
