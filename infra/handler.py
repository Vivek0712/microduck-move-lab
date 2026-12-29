import base64
import api

URL = "https://microduck.sparrowdecider.com"


def go(event, _):
    body = event.get("body") or ""
    body = base64.b64decode(body) if event.get("isBase64Encoded") else body.encode()
    code, kind, data, more = api.handle(event["requestContext"]["http"]["method"], event["rawPath"], body, URL)
    return dict(statusCode=code, headers={"content-type": kind, "cache-control": "no-store", **more}, body=base64.b64encode(data).decode() if kind == "application/zip" else data.decode(), isBase64Encoded=kind == "application/zip")
