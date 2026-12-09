#!/bin/sh
set -eu

export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/bin:/bin"
export GH_PROMPT_DISABLED=1 GIT_TERMINAL_PROMPT=0
base="$HOME/.local/share/backtalk-catalog"
cd "$base/repo"
git checkout --quiet --force --detach FETCH_HEAD
git clean -f -- dialect-keypad.js youtube-actions.js tools/native-reviews.json

pending="$base/pending-release"
if [ -s "$pending" ]; then
  commit=$(cat "$pending")
  tag="daily-$(printf '%.12s' "$commit")"
  if curl --silent --show-error --fail \
    "https://git.serrebiradio.com/api/v1/repos/serrebi/backtalk-scripts/releases/tags/$tag" >/dev/null; then
    rm "$pending"
  else
    gh workflow run publish-daily.yml -R serrebidev/backtalk-scripts -f "commit=$commit"
    exit 0
  fi
fi

if [ "$(date +%u)" = 1 ]; then
  # Weekly source discovery. A failed search must not block the daily update.
  /usr/bin/python3 tools/discover-sources.py || echo "Source discovery failed. Retrying next Monday." >&2
fi
/usr/bin/python3 tools/review-native-changes.py
/usr/bin/python3 tools/update-native-catalog.py
if grep -q 'Review needed (upstream changed)' NATIVE-SCRIPTS.md; then
  echo "Upstream changed during review. Retrying on the next daily run." >&2
  exit 1
fi

for script in ./*.js; do
  node --input-type=module --check < "$script"
done
git add -- NATIVE-SCRIPTS.md tools/sources.json '*.js'
if [ -f tools/native-reviews.json ]; then
  git add -- tools/native-reviews.json
fi
git diff --cached --check
if git diff --cached --quiet; then
  echo "$(date -Iseconds) Catalog and parity reviews are current"
  exit 0
fi
git -c user.name=serrebidev -c user.email=serrebi101@gmail.com commit -m 'chore: publish daily Backtalk script updates'
git -c credential.helper= -c 'credential.helper=!/opt/homebrew/bin/gh auth git-credential' \
  push https://serrebidev@github.com/serrebidev/backtalk-scripts.git HEAD:refs/heads/main
git rev-parse HEAD > "$pending"
gh workflow run publish-daily.yml -R serrebidev/backtalk-scripts -f "commit=$(cat "$pending")"
