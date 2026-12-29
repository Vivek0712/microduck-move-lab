"""Puts the finished policies and one manifest for Quack into a folder.   QUACK_REPO=... python huggingface/pack.py infra/build-hf

Only moves for a healthy duck. The fault moves stay recipes, because Quack would offer them for any duck."""
import hashlib, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / "lab"))
import api, recipe, world
out = pathlib.Path(sys.argv[1]); shared = ("schema_version", "model_api", "obs_len", "action_len", "robot", "simulation_only", "hardware_validated"); entries, top = [], {}
for p in sorted((ROOT / "lab/recipes").glob("*.json")):
    r = json.loads(p.read_text())
    if r["situation"] in world.FAULTS:
        continue
    data = recipe.build(recipe.check(r)); m = api.manifest(r, hashlib.sha256(data).hexdigest()); m.pop("policy_file"); top = {k: m.pop(k) for k in shared}
    m["file"] = m["name"] + ".onnx"; (out / m["file"]).write_bytes(data); entries.append(m); print(m["file"], m["policy_sha256"])
(out / "manifest.json").write_text(json.dumps({**top, "policies": entries}, indent=1) + "\n")
