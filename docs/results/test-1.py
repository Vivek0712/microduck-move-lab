"""The scored test of RULE.md.   python test.py  -> results/test.json, results/run.log"""
import json, math, multiprocessing, os, pathlib, sys, tempfile, time
import numpy as np
import recipe, world
HERE = pathlib.Path(__file__).resolve().parent
TMP = pathlib.Path(tempfile.gettempdir()) / "movelab-test"


def wilson(k, n):
    z, p = 1.96, k / n
    m, h = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round((m - h) / (1 + z * z / n), 3), round((m + h) / (1 + z * z / n), 3)]


def one(a):
    who, path, command, situation, seed, tag, change = a
    if "grip" in change or "volts" in change:
        change = dict(change); grip, volts = change.pop("grip", None), change.pop("volts", None); init = world.World.__init__

        def harder(self, *x, **k):
            init(self, *x, **k)
            if grip: self.duck.model.geom_friction[:, 0] *= grip
            if volts: self.duck.servos.volts = volts
        world.World.__init__ = harder
    else:
        init = None
    try:
        r = world.trial(path, command, situation, seed, str(TMP / "base.onnx"), **change)
    except Exception as e:
        r = dict(seed=seed, passed=False, fell=False, error=str(e)[:120])
    finally:
        if init: world.World.__init__ = init
    return dict(who=who, command=command, situation=situation, tag=tag) | r


def count(rows):
    t = {}
    for r in rows:
        x = t.setdefault((r["situation"], r["tag"], r["who"], tuple(r["command"])), [0, 0, 0, 0]); x[0] += r["passed"]; x[1] += r["fell"]; x[2] += 1; x[3] += "error" in r
    return t


if __name__ == "__main__":
    began = time.time(); TMP.mkdir(exist_ok=True)
    (TMP / "base.onnx").write_bytes(recipe.base_bytes("microduck-walk v7"))
    entropy = int.from_bytes(os.urandom(8), "big")
    seeds = {s: [int(x) for x in np.random.default_rng([entropy, i]).integers(1 << 20, 1 << 40, 100)] for i, s in enumerate(world.SITUATIONS)}
    ours, known, rivals = [], [], []
    for s in world.SITUATIONS:
        r = json.loads((HERE / f"recipes/{s}.json").read_text()); p = TMP / f"{s}.onnx"; p.write_bytes(recipe.build(r)); ours.append((r["name"], str(p), r["command"], s))
    velstand = next((world.QUACK / ".data/preview/policies").glob("pollen*velstand.onnx"))
    for v in (.1, .2, .3, .4):
        known += [("microduck-walk v7", str(TMP / "base.onnx"), [v, 0, 0]), ("velstand", str(velstand), [v, 0, 0])]
    for x in json.loads((HERE / "rivals/LIST.json").read_text()):
        if "local" in x and x["repo"] != "cagataydev/microduck-walk":
            c = [[v, 0, 0] for v in (.2, .3, .4)]
            if any(x["command"]) and x["command"] not in c: c.append(x["command"])
            rivals += [(x["repo"], str(HERE / "rivals" / x["local"]), k) for k in c]
    with multiprocessing.get_context("spawn").Pool(8) as pool:
        run = lambda jobs: pool.map(one, jobs, 8)
        full = run([(w, p, c, s, x, "test", {}) for w, p, c, s in ours for x in seeds[s]] + [(w, p, c, s, x, "test", {}) for w, p, c in known for s in seeds for x in seeds[s]])
        screen = run([(w, p, c, s, x, "screen", {}) for w, p, c in rivals for s in seeds for x in seeds[s][:10]])
        t, best = count(screen), []
        for s in seeds:
            best += sorted((k for k in t if k[0] == s), key=lambda k: (-t[k][0], t[k][1]))[:5]
        path = {w: p for w, p, c in rivals}
        full += run([(w, path[w], list(c), s, x, "test", {}) for s, _, w, c in best for x in seeds[s]])
        hard = [("half grip", dict(grip=.5)), ("battery 6.4 V", dict(volts=6.4))]
        by = {"low-bar": [(f"{h * 100:.0f} cm", dict(height=h)) for h in (.18, .17, .16, .15)], "sill": [(f"{h * 1000:.0f} mm", dict(height=h)) for h in (.016, .025, .03)], "shove": [(f"{z} N s", dict(size=z)) for z in (.4, .5, .7, .8)]}
        extra = run([(w, p, c, s, x, tag, ch) for w, p, c, s in ours for tag, ch in hard + by[s] for x in seeds[s][:50]] +
                    [("microduck-walk v7", str(TMP / "base.onnx"), [.2, 0, 0], s, x, tag, ch) for s in seeds for tag, ch in hard + by[s] for x in seeds[s][:50]])
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results/test.json").write_text(json.dumps(dict(simulated=True, entropy=str(entropy), seeds=seeds, wall_s=round(time.time() - began), full=full, screen=screen, extra=extra)))
    for name, rows in (("FULL", full), ("EXTRA", extra)):
        print("==", name)
        for (s, tag, w, c), (k, f, n, e) in sorted(count(rows).items(), key=lambda x: (x[0][0], x[0][1], -x[1][0])):
            print(f"{s:8} {tag:14} {w:46} {str(list(c)):18} {k}/{n} {wilson(k, n)} fell {f} errors {e}")
    t = count(screen); bad = {k[2] for k in t if t[k][3]}
    print("== SCREEN", len({k[2] for k in t}), "rivals; errors in", sorted(bad)); print("wall", round(time.time() - began))
