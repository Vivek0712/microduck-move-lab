"""python lab/build.py recipe.json [policy.onnx]     The network file a recipe makes. Downloads the first walk from its author's page once."""
import hashlib, json, pathlib, sys
import recipe
data = recipe.build(json.loads(pathlib.Path(sys.argv[1]).read_text()))
out = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "policy.onnx"); out.write_bytes(data)
print(out, hashlib.sha256(data).hexdigest())
