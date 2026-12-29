"""Checks a running Move Lab.   python lab/test_lab.py [http://127.0.0.1:8095]"""
import io, json, pathlib, sys, urllib.error, urllib.request, zipfile
import recipe
URL = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8095").rstrip("/"); HERE = pathlib.Path(__file__).resolve().parent; bad = []


def ask(path, body=None, headers={}):
    data = body if isinstance(body, (bytes, type(None))) else json.dumps(body).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(URL + path, data, headers), timeout=60) as r: return r.status, r.read()
    except urllib.error.HTTPError as e: return e.code, e.read()
    except urllib.error.URLError as e:
        if isinstance(e.reason, BrokenPipeError): return 413, b""      # the server hung up on a file that is too large
        raise


def ok(name, good):
    print("ok  " if good else "FAIL", name, flush=True); good or bad.append(name)


def zipped(**files):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z: [z.writestr(k.replace("__", "."), v) for k, v in files.items()]
    return b.getvalue()


state = json.loads(ask("/api/state")[1]); hosted = state["hosted"]; print("hosted" if hosted else "local")
ok("lists seven situations", len(state["situations"]) == 7)
for p in sorted((HERE / "recipes").glob("*.json")):
    r = json.loads(p.read_text()); s = r["situation"]; seed = 1 if s == "sensor" else 0      # the recorded starts of lab/films.py
    x = json.loads(ask("/api/start", dict(situation=s, recipe=r, seed=seed, film=True))[1])
    ok(f"{r['name']}: passes the recorded start, the walk does not", x["move"]["passed"] and not x["walk"]["passed"] and len(x["move"]["frames"]) > 50)
    ok(f"{r['name']}: the same start gives the same answer", json.loads(ask("/api/start", dict(situation=s, recipe=r, seed=seed))[1])["move"]["ahead"] == x["move"]["ahead"])
    code, z = ask("/api/pack", dict(recipe=r)); names = zipfile.ZipFile(io.BytesIO(z)).namelist()
    ok(f"{r['name']}: pack {'has no' if hosted else 'has the'} network file", code == 200 and ("policy.onnx" in names) != hosted)
    ok(f"{r['name']}: pack loads again, unchanged", json.loads(ask("/api/upload", z)[1])["recipe"]["edits"] == recipe.check(r)["edits"])
    ok(f"{r['name']}: prompt", ask("/api/prompt/" + s)[1].count(b"{") >= 0 and ask("/api/prompt/" + s)[0] == 200)
r = json.loads((HERE / "recipes/low-bar.json").read_text()); say = lambda **k: ask("/api/start", dict(dict(situation="low-bar", recipe=r, seed=1), **k))[0]
ok("harder level is used", json.loads(ask("/api/start", dict(situation="low-bar", recipe=r, seed=1, level=.14))[1])["move"]["passed"] is False)
for name, k in {"unknown situation": dict(situation="moon"), "level out of range": dict(level=9), "level as text": dict(level="x"), "level NaN": dict(level=float("nan")), "seed as text": dict(seed="1"), "negative seed": dict(seed=-1), "recipe missing": dict(recipe=None), "recipe a list": dict(recipe=[]),
                "unknown joint": dict(recipe=r | dict(edits=[dict(op="pose", joint="wing", add=1)])), "unknown edit": dict(recipe=r | dict(edits=[dict(op="exec", joint="knee")])), "huge number": dict(recipe=r | dict(edits=[dict(op="pose", joint="neck_pitch", add=1e9)])),
                "a thousand edits": dict(recipe=r | dict(edits=r["edits"] * 200)), "command too fast": dict(recipe=r | dict(command=[9, 0, 0])), "list as situation": dict(situation=[]), "list as base": dict(recipe=r | dict(base=[])), "list as edit": dict(recipe=r | dict(edits=[dict(op=[], joint="knee")])), "list as joint": dict(recipe=r | dict(edits=[dict(op="pose", joint=[], add=1)])), "number as text": dict(recipe=r | dict(about=5)),
                "very long text": dict(recipe=r | dict(about="x" * 5000)), "unknown field": dict(recipe=r | dict(extra=1)), "400 digits": dict(recipe=r | dict(command=[10 ** 400, 0, 0])), "policy path trick": dict(recipe=None, policy="../../etc/passwd", command=[0, 0, 0])}.items():
    ok("refuses: " + name, say(**k) == 400)
for name, b in {"empty file": b"", "a picture": b"\x89PNG" + b"0" * 99, "broken zip": b"PK\x03\x04junk", "zip with no recipe": zipped(a__txt="x"), "zip with a bad recipe": zipped(recipe__json="{}"), "broken JSON": b"{", "deep JSON": b'{"a":' * 90000, "deep JSON in a zip": zipped(recipe__json="[" * 200000), "9.5 MB": b"0" * 9_500_000}.items():
    ok("refuses upload: " + name, 400 <= ask("/api/upload", b)[0] < 500)
swapped = zipped(recipe__json=json.dumps(r), policy__onnx=b"something else"); ok("notices a swapped network file", json.loads(ask("/api/upload", swapped)[1]).get("rebuilt_same") is False)
ok("refuses: deep JSON as a test", ask("/api/start", b"[" * 200000)[0] == 400)
fault = zipfile.ZipFile(io.BytesIO(ask("/api/pack", dict(recipe=json.loads((HERE / "recipes/motor.json").read_text())))[1])); ok("a fault move carries its warning", all(b"healthy duck" in fault.read(n) for n in ("README.md", "manifest.json")))
ok("a made-up result is refused", ask("/api/pack", dict(recipe=r, result=dict(situation="x", n="100", seeds=[], walk={}, move={})))[0] == 400)
ok("unknown address", ask("/api/nothing")[0] in (403, 404)); ok("no files outside the site", ask("/../lab/api.py")[0] in (400, 403, 404)); ok("no secrets served", ask("/.git/config")[0] in (403, 404))
base = recipe.base_bytes("microduck-walk v7")
if hosted: ok("refuses a network file", ask("/api/upload", base)[0] == 400)
else:
    key = json.loads(ask("/api/upload", base)[1])["policy"]; ok("runs an uploaded network", json.loads(ask("/api/start", dict(situation="groove", policy=key, command=[.2, 0, 0], seed=0))[1])["move"]["fell"] is False)
    ok("refuses other host names", ask("/api/state", None, {"Host": "evil.example"})[0] == 403); ok("refuses other websites", ask("/api/state", None, {"Origin": "https://evil.example"})[0] == 403)
print(f"{len(bad)} failed" if bad else "all passed"); sys.exit(bool(bad))
