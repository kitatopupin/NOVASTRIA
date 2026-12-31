#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "== NOVASTRIA security toolchain =="
for tool in php node npm go python3 rustc cargo; do
  if command -v "$tool" >/dev/null 2>&1; then
    printf '%-8s %s\n' "$tool" "$(command -v "$tool")"
  else
    printf '%-8s NOT INSTALLED\n' "$tool"
  fi
done

echo
echo "This script only reports local tool availability."
echo "It does not install system packages or modify the website."
