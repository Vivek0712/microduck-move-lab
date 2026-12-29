"""Quack's own dashboard with our moves on its shelf, on this computer only.   python lab/quack.py [port]     (needs all of Quack's requirements)

Quack reads moves from Hugging Face. This starts it with a local answer for the names move-lab/..., and everything else still comes from
Hugging Face. Nothing is published and Quack itself is not changed. The duck is Quack's simulated one, on a flat floor: no bar, no sill, no shove.
The two fault moves are left out, because they are wrong for a healthy duck."""
import hashlib, io, json, os, pathlib, sys, zipfile
import httpx
import api, recipe, world

HERE = pathlib.Path(__file__).resolve().parent; SHELF = {}
for p in sorted((HERE / "recipes").glob("*.json")):
    r = json.loads(p.read_text())
    if r["situation"] in world.FAULTS:
        continue
    with zipfile.ZipFile(io.BytesIO(api.pack(recipe.check(r))[1])) as z:
        files = {n: z.read(n) for n in ("manifest.json", "policy.onnx")}
    SHELF["move-lab/" + r["name"].lower().replace(" ", "-")] = dict(sha=hashlib.sha1(files["policy.onnx"] + files["manifest.json"]).hexdigest(), files=files)


def row(repo):
    return dict(id=repo, sha=SHELF[repo]["sha"], likes=0, downloads=0, gated=False, tags=["microduck", "local"], siblings=[dict(rfilename=n) for n in SHELF[repo]["files"]])


class Hub(httpx.AsyncBaseTransport):
    def __init__(self):
        self.real = httpx.AsyncHTTPTransport()

    async def handle_async_request(self, request):
        path = request.url.path.strip("/"); repo = path.removeprefix("api/models/")
        if request.url.host == "huggingface.co" and "move-lab/" in path:
            if repo in SHELF:
                return httpx.Response(200, json=row(repo), request=request)
            owner, name, _, sha, file = (path.split("/") + [""] * 5)[:5]; s = SHELF.get(f"{owner}/{name}")
            return httpx.Response(200, content=s["files"][file], request=request) if s and s["sha"] == sha and file in s["files"] else httpx.Response(404, request=request)
        answer = await self.real.handle_async_request(request)
        if path == "api/models" and answer.status_code == 200 and "cursor" not in request.url.params:      # the list people search in
            body = httpx.Response(200, headers=answer.headers, content=await answer.aread()).json() if not answer.headers.get("content-encoding") else json.loads(httpx.Response(200, headers=answer.headers, content=b"".join([x async for x in answer.aiter_raw()])).content)
            keep = {k: v for k, v in answer.headers.items() if k == "link"}
            return httpx.Response(200, headers=keep, json=[row(x) for x in SHELF] + body, request=request)
        return answer

    async def aclose(self):
        await self.real.aclose()


if __name__ == "__main__":
    from app.__main__ import dashboard_server
    from app.config import Config
    from app.server import create_app
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8096
    cfg = Config("duck", "Duck", f"http://127.0.0.1:{port}", HERE.parent / ".quack-data", preview=True)
    print(f"Quack on {cfg.origin} with {', '.join(SHELF)}", flush=True)
    dashboard_server(create_app(cfg, hub=Hub()), port).run()
