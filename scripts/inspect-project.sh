#!/usr/bin/env bash
# Read-only audit helper for Amethyst iOS / Pojav Air Edition.
# Prints facts about the working tree; does not modify or build anything.
set -euo pipefail

cd "$(git rev-parse --show-toplevel)"

echo "== git =="
git branch --show-current
git log -1 --format='commit: %h %s'
git remote -v || true

echo
echo "== host / toolchain =="
uname -srm
for tool in cmake ninja make gcc clang java javac ldid vtool xcrun zip unzip python3; do
  if command -v "$tool" >/dev/null 2>&1; then
    printf '%-10s %s\n' "$tool" "$(command -v "$tool")"
  else
    printf '%-10s MISSING\n' "$tool"
  fi
done

echo
echo "== submodules =="
git submodule status || true

echo
echo "== Xcode project =="
if [ -f Amethyst.xcodeproj/project.pbxproj ]; then
  echo "PBXNativeTarget count: $(grep -c 'isa = PBXNativeTarget' Amethyst.xcodeproj/project.pbxproj || true)"
  echo "shared schemes count: $(find Amethyst.xcodeproj -path '*xcshareddata/xcschemes/*.xcscheme' | wc -l)"
fi

echo
echo "== build entry points =="
grep -nE '^[A-Za-z0-9_.-]+:' Makefile | head -40 || true

echo
echo "== deployment target / bundle =="
grep -nE 'CMAKE_OSX_DEPLOYMENT_TARGET|minimum-deployment-target|vtool -arch' Makefile | head -20 || true
grep -nE 'CFBundleIdentifier|MinimumOSVersion|UIRequiredDeviceCapabilities' Natives/Info.plist || true

echo
echo "== bundled graphics libraries =="
find Natives/resources/Frameworks -maxdepth 1 -type f | sed 's#.*/##' | grep -E '\.(dylib|framework)$' | sort || true

echo
echo "== renderer backends declared in source =="
grep -nE '^#define RENDERER_NAME_' Natives/utils.h || true

echo
echo "== JRE references =="
grep -nE 'jre[0-9]+-ios-aarch64|java-[0-9]+-openjdk' Makefile | head -20 || true

echo
echo "== known blockers on non-macOS hosts =="
echo "The Makefile requires an iOS SDK, ldid, vtool, codesign and xcrun actool."
echo "A Linux host can audit sources and run host-side checks, but cannot produce a valid IPA."
