#!/bin/sh
# Move Lab on this computer, at http://127.0.0.1:8095. Needs git and uv (https://docs.astral.sh/uv).
set -eu
cd "$(dirname "$0")"; export QUACK_REPO=${QUACK_REPO:-$PWD/.quack}
if [ ! -d "$QUACK_REPO" ]; then git clone -q https://github.com/cagataycali/quack-the-microduck "$QUACK_REPO"; git -C "$QUACK_REPO" checkout -q 583ab98891c4f1d0e8ece5cbaf106ec7cec0ef75; fi
[ -d .venv ] || uv venv -q --python 3.12 .venv; uv pip install -q --python .venv/bin/python -r lab/requirements.txt fastapi uvicorn
exec .venv/bin/python lab/server.py "${1:-8095}"
