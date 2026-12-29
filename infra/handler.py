"""The online tester. Each visitor gets a fair share of tests per hour; the counter keeps a salted hash of the address for two hours, never the address."""
import base64, hashlib, os, time
import api

URL, TABLE, SHARE = "https://microduck.sparrowdecider.com", os.environ.get("TABLE"), 1200
if TABLE:
    import boto3
    db = boto3.client("dynamodb")


def too_many(event):
    hour = int(time.time() // 3600); who = hashlib.sha256(f"{os.environ['SALT']}{hour}{event['requestContext']['http'].get('sourceIp')}".encode()).hexdigest()[:24]
    n = db.update_item(TableName=TABLE, Key={"who": {"S": who}}, UpdateExpression="ADD n :one SET gone = :gone", ExpressionAttributeValues={":one": {"N": "1"}, ":gone": {"N": str((hour + 2) * 3600)}}, ReturnValues="UPDATED_NEW")
    return int(n["Attributes"]["n"]["N"]) > SHARE


def go(event, _):
    if TABLE and event["rawPath"] == "/api/start" and too_many(event):
        return dict(statusCode=429, headers={"content-type": "application/json"}, body='{"error": "That was a lot of tests for one hour. Come back in the next hour, or run Move Lab on your own computer."}')
    body = event.get("body") or ""
    body = base64.b64decode(body) if event.get("isBase64Encoded") else body.encode()
    code, kind, data, more = api.handle(event["requestContext"]["http"]["method"], event["rawPath"], body, URL)
    return dict(statusCode=code, headers={"content-type": kind, "cache-control": "no-store", **more}, body=base64.b64encode(data).decode() if kind == "application/zip" else data.decode(), isBase64Encoded=kind == "application/zip")
