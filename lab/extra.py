"""How far the current moves go, and what they cost: other levels, low battery, slippery floor, the head on the floor, foot lift.
Numbers for the reader, with no pass mark.   python lab/extra.py   -> prints docs/results/extra.txt"""
import json, multiprocessing, os, pathlib, time
import numpy as np
import api, recipe, world
HERE = pathlib.Path(__file__).resolve().parent
LEVELS = {"low-bar": [("18 cm", dict(height=.18)), ("17 cm", dict(height=.17)), ("16 cm", dict(height=.16)), ("15 cm", dict(height=.15))], "sill": [("16 mm", dict(height=.016)), ("25 mm", dict(height=.025)), ("30 mm", dict(height=.03))],
          "shove": [("0.4 N s", dict(size=.4)), ("0.8 N s", dict(size=.8)), ("1.0 N s", dict(size=1.))], "sensor": [("+0.3 rad", dict(wrong=.3)), ("no fault", dict(wrong=0.))], "motor": [], "groove": []}
HARD = [("half the grip", dict(grip=.5)), ("battery at 6.4 V", dict(volts=6.4))]


def one(a):
    who, path, command, s, seed, base, tag, change = a
    return s, tag, who, world.trial(path, command, s, seed, base, **change)["passed"]


def contact(a):
    """Limbo walk under the bar: share of control steps with the head on the floor. Plain walk: how high its feet go."""
    path, base, seed = a
    w = world.World("low-bar", seed); d, m = w.duck, w.duck.model; move, rest = world.q.Network(path), world.q.Network(base); floor, head, on, n = m.geom("floor").id, m.body("bottom_head_shell").id, 0, 0
    for _ in range(75): w.step(rest, [0, 0, 0], True)
    for _ in range(700):
        w.step(move, [.2, 0, 0], False); n += 1
        on += any(floor in (c.geom1, c.geom2) and m.geom_bodyid[c.geom1 + c.geom2 - floor] == head for c in d.data.contact[:d.data.ncon])
        if min(d.data.site_xpos[f][0] for f in w.feet) > w.things[0]["at"][0] + .25: break
    w = world.World("groove", seed); d = w.duck; walk, rest, z = world.q.Network(base), world.q.Network(base), []
    for i in range(275):
        w.step(rest if i < 75 else walk, [0, 0, 0] if i < 75 else [.2, 0, 0], i < 75); z.append([d.data.site_xpos[f][2] for f in w.feet])
    z = np.array(z); lift = z[125:] - np.median(z[60:75], 0)
    return 100 * on / n, 1000 * float(np.mean([lift[i:i + 50].max(0) for i in (0, 50, 100)]))


if __name__ == "__main__":
    began, entropy, jobs = time.time(), int.from_bytes(os.urandom(8), "big"), []; base = str(api.policy_file(recipe.base_bytes("microduck-walk v7"))); paths = {}
    for p in sorted((HERE / "recipes").glob("*.json")):
        r = json.loads(p.read_text()); s = r["situation"]; paths[s] = str(api.policy_file(recipe.build(r))); seeds = [int(x) for x in np.random.default_rng([entropy, *s.encode()]).integers(1 << 20, 1 << 40, 50)]
        for tag, ch in LEVELS[s] + HARD:
            jobs += [(w, f, c, s, x, base, tag, ch) for w, f, c in ((r["name"], paths[s], r["command"]), ("plain walk", base, [world.BEST[s], 0, 0])) for x in seeds]
    with multiprocessing.get_context("spawn").Pool(6) as pool:
        a = pool.map_async(one, jobs, 4); b = pool.map(contact, [(paths["low-bar"], base, int(x)) for x in np.random.default_rng(entropy).integers(1 << 20, 1 << 40, 100)], 4); rows = a.get()
    t = {}
    for s, tag, who, good in rows: t.setdefault((s, tag), {}).setdefault(who, []).append(good)
    print("50 starts each, simulation only. The plain walk runs at the speed that did best in the second test. Seed", entropy)
    for (s, tag), x in t.items(): print(f"{s:8} {tag:17}", "   ".join(f"{w} {sum(v)}/{len(v)}" for w, v in x.items()))
    h, z = np.array(b).T; print(f"Limbo walk, 100 starts: head on the floor in {h.mean():.1f}% of control steps on average, {h.min():.1f} to {h.max():.1f}%, in {(h > 0).sum()} of 100 starts")
    print(f"plain walk at 0.2 m/s, 100 starts: feet lift {z.mean():.1f} mm on average, {z.min():.1f} to {z.max():.1f}"); print("wall", round(time.time() - began))
