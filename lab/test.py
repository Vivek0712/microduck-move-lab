"""The scored test of docs/RULE-2.md.   python lab/test.py [folder with other walks]   -> docs/results/test-2.json"""
import json, math, multiprocessing, os, pathlib, sys, time
import numpy as np
import api, recipe, world
HERE = pathlib.Path(__file__).resolve().parent
RIVALS = {"koyogi-hf/microduck-policy-run3": .3, "cdeplanne/microduck-walk": .4, "cdeplanne/microduck-walk2": .4, "cdeplanne/microduck-alpha-walking": .4, "Nbz-Bread/microduck-walk": .2}


def wilson(k, n):
    z, p = 1.96, k / n
    m, h = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(max(0, (m - h) / (1 + z * z / n)), 3), round(min(1, (m + h) / (1 + z * z / n)), 3)]


def one(a):
    who, path, command, s, seed, base = a
    return who, command, s, world.trial(path, command, s, seed, base)


if __name__ == "__main__":
    began, entropy = time.time(), int.from_bytes(os.urandom(8), "big")
    base = str(api.policy_file(recipe.base_bytes("microduck-walk v7"))); jobs = []
    for p in sorted((HERE / "recipes").glob("*.json")):
        r = json.loads(p.read_text()); s = r["situation"]; seeds = [int(x) for x in np.random.default_rng([entropy, *s.encode()]).integers(1 << 20, 1 << 40, 100)]
        who = [(r["name"], str(api.policy_file(recipe.build(r))), r["command"])] + [("microduck-walk v7", base, [v, 0, 0]) for v in (.1, .2, .3, .4)]
        if s == "shove" and len(sys.argv) > 1:
            who += [(n, str(pathlib.Path(sys.argv[1]) / (n.replace("/", "--") + ".onnx")), [v, 0, 0]) for n, v in RIVALS.items()]
        jobs += [(*w, s, x, base) for w in who for x in seeds]
    with multiprocessing.get_context("spawn").Pool(6) as pool:
        rows = pool.map(one, jobs, 4)
    t = {}
    for who, c, s, x in rows:
        t.setdefault((s, who, c[0]), []).append(x)
    out = [dict(situation=s, who=w, speed=v, passed=sum(x["passed"] for x in r), fell=sum(x["fell"] for x in r), n=len(r), ci95=wilson(sum(x["passed"] for x in r), len(r)), seeds=[x["seed"] for x in r], per_start="".join("P" if x["passed"] else "F" if x["fell"] else "." for x in r)) for (s, w, v), r in t.items()]
    (HERE.parent / "docs/results/test-2.json").write_text(json.dumps(dict(simulated=True, entropy=str(entropy), wall_s=round(time.time() - began), rows=out)))
    for x in out:
        print(f"{x['situation']:8} {x['who']:36} {x['speed']} {x['passed']}/{x['n']} {x['ci95']} fell {x['fell']}")
    print("wall", round(time.time() - began))
