#!/bin/sh
# Build the site from _source and copy it to the top of the repository (what Hostinger serves).
set -e
cd "$(dirname "$0")"
python3 build.py
cd ..
find . -mindepth 1 -maxdepth 1 ! -name .git ! -name _source ! -name CLAUDE.md ! -name README.md ! -name .gitignore -exec rm -rf {} +
cp -R _source/public/. .
echo "Site copied to the repository root. Commit and push to main to deploy."
