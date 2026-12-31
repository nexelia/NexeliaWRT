#!/bin/sh
# Run locally before pushing changes to the build/signing/download infrastructure.
set -eu
cd "$(dirname "$0")/.."
python3 scripts/ci-profile-test.py
python3 scripts/ci-signing-profile-test.py
python3 scripts/ci-download-test.py
python3 scripts/ci-toolchain-download-test.py
perl -c scripts/download.pl
sh -n scripts/ci-fetch.sh scripts/fetch-openwrt-mirror.sh
lint=${ACTIONLINT:-actionlint}
command -v "$lint" >/dev/null 2>&1 || { echo 'Set ACTIONLINT to a verified actionlint executable.' >&2; exit 1; }
"$lint" -shellcheck= -pyflakes= .github/workflows/packages.yml .github/workflows/ci-packages.yml .github/workflows/ci-build.yml
git diff --check
