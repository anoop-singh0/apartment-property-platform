#!/usr/bin/env bash
# scrub_history.sh
# ─────────────────────────────────────────────────────────────────────────────
# Purges leaked secrets and stale data files from the entire git history using
# git-filter-repo. This REWRITES history — every existing clone becomes invalid.
#
# Run ONCE, then force-push to a brand-new GitHub repository.
#
# Prerequisites:
#   brew install git-filter-repo
#
# Before running:
#   1. Make sure you've rotated every leaked credential (see SECURITY_RUNBOOK.md).
#   2. Commit (or stash) any in-progress work.
#   3. Make a backup clone: `cp -R . ../group10-backup`
# ─────────────────────────────────────────────────────────────────────────────

set -euo pipefail

YELLOW='\033[1;33m'
RED='\033[0;31m'
GREEN='\033[0;32m'
NC='\033[0m'

echo -e "${YELLOW}=== git-filter-repo history scrubber ===${NC}"
echo

# ── 1. Sanity checks ────────────────────────────────────────────────────────
if ! command -v git-filter-repo >/dev/null 2>&1; then
    echo -e "${RED}ERROR:${NC} git-filter-repo is not installed."
    echo "Install with:  brew install git-filter-repo"
    exit 1
fi

if [ -n "$(git status --porcelain)" ]; then
    echo -e "${RED}ERROR:${NC} You have uncommitted changes."
    echo "Commit or stash them before running this script."
    git status --short
    exit 1
fi

CURRENT_REMOTE="$(git config --get remote.origin.url 2>/dev/null || echo '')"
if [ -n "$CURRENT_REMOTE" ]; then
    echo -e "${YELLOW}WARNING:${NC} This repo currently has remote.origin set to:"
    echo "    $CURRENT_REMOTE"
    echo
    echo "git-filter-repo will REMOVE this remote to prevent accidental pushes"
    echo "to the old (leaked) repository. You'll add a NEW remote afterward."
    echo
fi

# ── 2. Confirm ──────────────────────────────────────────────────────────────
cat <<EOF
This script will permanently rewrite git history to remove:

  Secrets:
    • project/app/.env
    • project/app/credentials.json
    • Any file matching *.env, *credentials*.json, *service-account*.json

  Stale data:
    • project/app/database/  (all CSVs and JSON)
    • project/app/published/

Every commit SHA will change. Every existing clone of this repo will need to
be re-cloned. THE OLD GITHUB REPO MUST BE DELETED OR MADE PRIVATE after this.

EOF

read -p "Type 'SCRUB' to proceed: " confirm
if [ "$confirm" != "SCRUB" ]; then
    echo "Aborted."
    exit 0
fi

# ── 3. Run the scrub ────────────────────────────────────────────────────────
echo
echo -e "${YELLOW}Running git-filter-repo...${NC}"

git filter-repo --force \
    --invert-paths \
    --path project/app/.env \
    --path project/app/credentials.json \
    --path project/app/database \
    --path project/app/published \
    --path-glob '*.env' \
    --path-glob '*credentials*.json' \
    --path-glob '*service-account*.json' \
    --path-glob '*.DS_Store'

# ── 4. Garbage-collect to actually drop the blobs ───────────────────────────
echo
echo -e "${YELLOW}Running aggressive garbage collection...${NC}"
git reflog expire --expire=now --all
git gc --prune=now --aggressive

# ── 5. Next steps ───────────────────────────────────────────────────────────
echo
echo -e "${GREEN}✓ History scrub complete.${NC}"
echo
cat <<EOF
Next steps (do these manually):

  1. Create a NEW, empty GitHub repo (e.g. rady-property-platform).
     DO NOT initialize it with a README, .gitignore, or license.

  2. Add it as the new remote:
       git remote add origin git@github.com:<you>/<new-repo>.git

  3. Force-push the scrubbed history:
       git push -u origin main --force

  4. Delete (or make private) the OLD GitHub repo. The leaked secrets may
     still be in its history even after you delete the local copy.

  5. Verify on GitHub that the new repo does NOT contain:
       project/app/.env
       project/app/credentials.json
       project/app/database/*

EOF
