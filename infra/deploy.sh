#!/bin/sh
# Puts Move Lab online.   AWS_PROFILE=... ZONE=<Route 53 zone id> sh infra/deploy.sh [all|site]
set -eu
cd "$(dirname "$0")/.."; export AWS_REGION=us-east-1; QUACK=${QUACK_REPO:-$HOME/c2microduck/quack-the-microduck}; STACK=movelab
if [ "${1:-all}" = all ]; then
  ACCOUNT=$(aws sts get-caller-identity --query Account --output text); REG=$ACCOUNT.dkr.ecr.$AWS_REGION.amazonaws.com; B=infra/build
  rm -rf "$B"; mkdir -p "$B/quack/app" "$B/lab"
  touch "$B/quack/app/__init__.py"; cp "$QUACK/app/rehearse.py" "$B/quack/app/"; cp -R "$QUACK/app/physics" "$B/quack/app/"; cp "$QUACK/LICENSE" "$B/quack/"
  cp lab/api.py lab/recipe.py lab/world.py lab/PROMPT.md "$B/lab/"; cp -R lab/recipes lab/cache "$B/lab/"; cp infra/Dockerfile infra/handler.py lab/requirements.txt "$B/"
  TAG=$(find "$B" -type f | sort | xargs shasum | shasum | cut -c1-12)
  aws ecr describe-repositories --repository-names movelab >/dev/null 2>&1 || aws ecr create-repository --repository-name movelab --image-scanning-configuration scanOnPush=true >/dev/null
  docker build -q --platform linux/arm64 --provenance=false -t "$REG/movelab:$TAG" "$B"
  aws ecr get-login-password | docker login -u AWS --password-stdin "$REG" >/dev/null; docker push -q "$REG/movelab:$TAG"
  aws cloudformation deploy --stack-name $STACK --template-file infra/stack.yaml --capabilities CAPABILITY_IAM --no-fail-on-empty-changeset --parameter-overrides Image="$REG/movelab:$TAG" Zone="$ZONE"
fi
out() { aws cloudformation describe-stacks --stack-name $STACK --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue" --output text; }
aws s3 sync site "s3://$(out Bucket)" --delete --exclude ".DS_Store" --cache-control "public, max-age=300" --only-show-errors
aws cloudfront create-invalidation --distribution-id "$(out Web)" --paths "/*" --query Invalidation.Status --output text
