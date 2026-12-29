# The online tester. Built from a folder that infra/deploy.sh puts together. Kept in a private registry.
FROM public.ecr.aws/lambda/python:3.12-arm64
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY quack/ ${LAMBDA_TASK_ROOT}/quack/
COPY lab/ ${LAMBDA_TASK_ROOT}/lab/
COPY handler.py ${LAMBDA_TASK_ROOT}/
ENV QUACK_REPO=/var/task/quack MOVELAB_HOSTED=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/var/task/lab
RUN AWS_DEFAULT_REGION=us-east-1 python -c "import handler, json; r = handler.go({'requestContext': {'http': {'method': 'POST'}}, 'rawPath': '/api/start', 'body': json.dumps({'situation': 'groove', 'recipe': json.load(open('lab/recipes/groove.json')), 'seed': 0})}, None); assert json.loads(r['body'])['move']['passed'], r"
CMD ["handler.go"]
