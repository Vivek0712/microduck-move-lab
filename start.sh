#!/bin/sh
# Move Lab on this computer, at http://127.0.0.1:8095. Needs git and uv (https://docs.astral.sh/uv).
set -eu
cd "$(dirname "$0")"; export QUACK_REPO=${QUACK_REPO:-$PWD/.quack}
if [ ! -d "$QUACK_REPO" ]; then git clone -q --depth 1 https://github.com/cagataycali/quack-the-microduck "$QUACK_REPO"; fi
LIST=$PWD/lab/quack.sha256; (cd "$QUACK_REPO" && shasum -a 256 -c "$LIST" >/dev/null 2>&1) || echo "Note: Quack's physics has changed since our tests, so results can differ from docs/BENCHMARKS.md."
[ -d .venv ] || uv venv -q --python 3.12 .venv; uv pip install -q --python .venv/bin/python -r lab/requirements.txt fastapi uvicorn
exec .venv/bin/python lab/server.py "${1:-8095}"
