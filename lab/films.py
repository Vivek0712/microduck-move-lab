"""Writes what the site shows before anyone presses a button: one recorded start per situation, the recipes, and the scored results.
The recorded start is the first practice start where the walk fails and the move passes. The ramp shows start 0."""
import json, pathlib
import api, recipe, world
HERE = pathlib.Path(__file__).resolve().parent; OUT = HERE.parent / "site/data"
if __name__ == "__main__":
    recipes = {}
    for s in world.SITUATIONS:
        p = HERE / f"recipes/{s}.json"; r = json.loads(p.read_text()) if p.exists() else api.WALK | dict(name="Your move", about="None of our tries has solved this one.", situation=s); recipes[s] = r
        for seed in range(20):
            x = api.start(dict(situation=s, recipe=r, seed=seed, film=True))
            if not p.exists() or x["move"]["passed"] and not x["walk"]["passed"]: break
        for k in ("walk", "move"): x[k]["frames"] = [[round(v, 3) for v in f] for f in x[k]["frames"]]
        (OUT / f"{s}.json").write_text(json.dumps(x, separators=(",", ":"))); print(s, r["name"], "start", seed, x["walk"]["passed"], x["move"]["passed"])
    (OUT / "recipes.json").write_text(json.dumps(recipes)); (OUT / "lab.json").write_text(json.dumps(dict(joints=recipe.JOINTS, inputs=recipe.INPUTS, best=world.BEST))); (OUT / "situations.json").write_text(json.dumps(api.situations()))
    t = json.loads((HERE.parent / "docs/results/test-2.json").read_text())["rows"]; out = {}
    for s in recipes:
        rows = [x for x in t if x["situation"] == s]; name = recipes[s]["name"]; pick = lambda x: {k: x[k] for k in ("who", "speed", "passed", "fell", "n", "ci95")}
        if rows:
            best = lambda f: pick(max((x for x in rows if f(x["who"])), key=lambda x: x["passed"]))
            out[s] = dict(move=best(lambda w: w == name), walk=best(lambda w: w == "microduck-walk v7"))
    (OUT / "results.json").write_text(json.dumps(out))
    assert all(r["walk"]["speed"] == world.BEST[s] or r["walk"]["passed"] == 0 for s, r in out.items())
