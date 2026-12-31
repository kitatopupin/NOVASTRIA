#!/usr/bin/env python3
"""Read-only repository hygiene audit; never reads environment variable values."""

from pathlib import Path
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

findings: list[str] = []
for path in ROOT.rglob("*"):
    if any(part in SKIP_DIRS for part in path.parts):
        continue
    if not path.is_file():
        continue
    if path.name.lower() in BLOCKED_NAMES or path.suffix.lower() in BLOCKED_SUFFIXES:
        findings.append(str(path.relative_to(ROOT)))

if findings:
    print("Potentially sensitive files are tracked/present in the repository:")
    for item in findings:
        print(f" - {item}")
    sys.exit(1)

print("Repository hygiene audit passed: no blocked secret/key filenames found.")
