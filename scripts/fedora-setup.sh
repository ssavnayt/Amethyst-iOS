#!/usr/bin/env bash
# Fedora 44 host preparation for auditing / host-side work.
# NEVER installs anything unless --apply is passed explicitly.
set -euo pipefail

PACKAGES=(
  git git-lfs clang clang-tools-extra gcc gcc-c++
  cmake ninja-build make pkgconf-pkg-config
  python3 python3-pip curl wget unzip zip patch perl
  nasm yasm autoconf automake libtool openssl-devel zlib-devel
)

apply=0
if [ "${1:-}" = "--apply" ]; then
  apply=1
elif [ -n "${1:-}" ]; then
  echo "Usage: $0 [--apply]" >&2
  exit 2
fi

echo "== Fedora host setup (apply=$apply) =="
. /etc/os-release
echo "OS: $PRETTY_NAME"

missing=()
for pkg in "${PACKAGES[@]}"; do
  if rpm -q "$pkg" >/dev/null 2>&1; then
    printf '%-22s installed\n' "$pkg"
  else
    printf '%-22s MISSING\n' "$pkg"
    missing+=("$pkg")
  fi
done

if [ "${#missing[@]}" -eq 0 ]; then
  echo "All listed packages are installed."
  exit 0
fi

echo
echo "Missing packages: ${missing[*]}"
echo "Command (not executed unless --apply):"
echo "  sudo dnf upgrade --refresh"
echo "  sudo dnf install -y ${missing[*]}"

if [ "$apply" -eq 1 ]; then
  echo "Installing missing packages..."
  sudo dnf upgrade --refresh
  sudo dnf install -y "${missing[@]}"
else
  echo
  echo "Dry run: nothing was installed. Re-run with --apply to install."
fi

echo
echo "Reminder: iOS builds require macOS/Xcode; this script does not change that."
