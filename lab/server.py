"""Move Lab on this computer.   python lab/server.py [port]     (needs a Quack checkout, see README)"""
import asyncio, multiprocessing, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
import api
SITE = pathlib.Path(__file__).resolve().parent.parent / "site"


def make_app(port):
    from fastapi import FastAPI, Request
    from fastapi.responses import JSONResponse, Response
    from fastapi.staticfiles import StaticFiles
    app, pool = FastAPI(docs_url=None, redoc_url=None, openapi_url=None), ProcessPoolExecutor(4, mp_context=multiprocessing.get_context("spawn"))
    hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}

    @app.middleware("http")
    async def only_this_computer(request: Request, go):
        origin = request.headers.get("origin")
        if request.headers.get("host") not in hosts or origin and origin.split("://")[-1] not in hosts:
            return JSONResponse({"error": "only for this computer"}, 403)
        if int(request.headers.get("content-length") or 0) > 9 << 20:
            return JSONResponse({"error": "that file is too large"}, 413)
        answer = await go(request); answer.headers["Cache-Control"] = "no-cache"; return answer

    @app.api_route("/api/{rest:path}", methods=["GET", "POST"])
    async def call(rest: str, request: Request):
        code, kind, data, more = await asyncio.get_running_loop().run_in_executor(pool, api.handle, request.method, "/api/" + rest, await request.body(), f"http://127.0.0.1:{port}")
        return Response(data, code, media_type=kind, headers=more)
    app.mount("/", StaticFiles(directory=SITE, html=True))
    return app


if __name__ == "__main__":
    import uvicorn
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8095
    print(f"Move Lab on http://127.0.0.1:{port}", flush=True)
    uvicorn.run(make_app(port), host="127.0.0.1", port=port, log_level="warning")
