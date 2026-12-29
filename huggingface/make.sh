#!/bin/sh
# Puts the Hugging Face folder together. Then: hf upload sparrow-decider/microduck-moves infra/build-hf .      Needs QUACK_REPO with its .venv, and ffmpeg
set -eu
cd "$(dirname "$0")/.."; O=infra/build-hf; rm -rf $O; mkdir -p $O/recipes
cp lab/recipes/*.json $O/recipes/; cp lab/recipe.py lab/build.py $O/; cp huggingface/README.md $O/; cp LICENSE $O/LICENSE-code
"$QUACK_REPO/.venv/bin/python" huggingface/pack.py $O
for x in low-bar:limbo-walk sill:high-step shove:wide-walk groove:groove-walk; do ffmpeg -v error -y -i "docs/img/${x%%:*}.gif" -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2" -pix_fmt yuv420p -movflags +faststart "$O/${x##*:}.mp4"; done
