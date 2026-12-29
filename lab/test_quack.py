"""Does Quack's own code read each pack's manifest and rehearse its policy?   QUACK_REPO=... python lab/test_quack.py     (needs all of Quack's requirements)"""
import io, json, pathlib, sys, tempfile, zipfile
import api, recipe, world
from app.library import read
HERE = pathlib.Path(__file__).resolve().parent; bad = 0
for p in sorted((HERE / "recipes").glob("*.json")):
    r = json.loads(p.read_text()); P = zipfile.ZipFile(io.BytesIO(api.pack(recipe.check(r))[1])); m = read(json.loads(P.read("manifest.json")), "you/" + p.stem, "policy.onnx", "0" * 40)
    f = pathlib.Path(tempfile.mkdtemp()) / "policy.onnx"; f.write_bytes(P.read("policy.onnx")); base = f.parent / "base.onnx"; base.write_bytes(recipe.base_bytes(r["base"]))
    v = world.q.rehearse(dict(policy=str(f), stand=str(base), seconds=m.seconds, twist=list(m.command), idle=list(m.idle), scale=m.scale))
    good = not m.problem and v["ok"]; bad += not good; print("ok  " if good else "FAIL", r["name"], "on a healthy duck, problem", m.problem or None, {k: v.get(k) for k in ("ok", "travel", "fell", "why")})
sys.exit(bad > 0)
