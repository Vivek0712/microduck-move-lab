#!/bin/sh
# Puts the Hugging Face folder together. Then: hf upload sparrow-decider/microduck-moves infra/build-hf .
set -eu
cd "$(dirname "$0")/.."; O=infra/build-hf; rm -rf $O; mkdir -p $O/recipes
cp lab/recipes/*.json $O/recipes/; cp lab/recipe.py lab/build.py $O/; cp huggingface/README.md $O/; cp LICENSE $O/LICENSE-code
