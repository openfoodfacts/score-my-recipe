#!/usr/bin/env bash
# ──────────────────────────────────────────────────────────────────────────────
# Start the frontend dev server (vite) for the e2e suite, on port 5174, pointed
# at the test backend (http://localhost:8800).
#
# Playwright manages this script's lifecycle via the webServer config: it waits
# for http://localhost:5174 to respond, then SIGKILLs the process group on
# teardown — no manual cleanup trap is needed.
# ──────────────────────────────────────────────────────────────────────────────
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"

cd "$REPO_ROOT/frontend"
# Source nvm if the helper exists (sets up the correct Node/pnpm version).
# Unset npm_config_prefix first: nvm is incompatible with it (it is inherited
# from the parent shell that launched Playwright).
unset npm_config_prefix
export NVM_DIR="${NVM_DIR:-$HOME/.nvm}"
[ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"
[ -e ./local-nvm.sh ] && . ./local-nvm.sh
nvm use

# Use a dedicated SvelteKit/vite mode with its own env file so the e2e run is
# fully deterministic: a developer's local `frontend/.env` (e.g. pointing at the
# real backend on :8000) must not leak into the test. `.env.e2e` is gitignored.
unset PUBLIC_RECIPE_API_URL
unset PUBLIC_OFF_BASE_URL
cat > .env.e2e <<'EOF'
PUBLIC_RECIPE_API_URL=http://localhost:8800
PUBLIC_OFF_BASE_URL=https://world.openfoodfacts.net
EOF
exec pnpm dev --mode e2e --port 5174 --strictPort
