#!/usr/bin/env bash
# Copies the fixture into the empty workspace and makes it a git repository.
set -euo pipefail
cp -R "$(cd "$(dirname "$0")" && pwd)/../fixtures/safe-text-kit/." .
git init -q -b main
git add -A
git -c user.name=fixture -c user.email=fixture@example.com commit -q -m "Initial commit"
