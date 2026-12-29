"""Try recipes on practice starts and write every try in journal/<situation>.jsonl. At most 60 tries for a move.
   from tries import *; go("ramp", "why", [pose("ankle", .1)], v=.2)"""
import json, multiprocessing, os, pathlib
import api, recipe, world
HERE = pathlib.Path(__file__).resolve().parent
R = lambda x: round(x, 4)


def _pair(e, j, sign):
    legs = j in ("hip_yaw", "hip_roll", "hip_pitch", "knee", "ankle")
    return [dict(e, joint=f"{s}_{j}", **{k: R(v * m) for k, v in sign.items()}) for s, m in (("left", 1), ("right", -1))] if legs else [dict(e, joint=j, **sign)]


def pose(j, add): return _pair(dict(op="pose"), j, dict(add=add))
def swing(j, by, around=0.): return [dict(e, by=by) for e in _pair(dict(op="swing"), j, dict(around=around))]


def one(a): return world.trial(*a)


def go(s, why, *edits, v=.2, n=10, turn=0.):
    log = HERE / f"journal/{s}.jsonl"; t = len(log.read_text().splitlines()) + 1 if log.exists() else 1
    assert t <= 60, "60 tries are used up"
    r = dict(format="duck-move-recipe/1", name=s, base="microduck-walk v7", command=[v, 0, turn], edits=sum(edits, []))
    p, b = str(api.policy_file(recipe.build(r))), str(api.policy_file(recipe.base_bytes(r["base"])))
    with multiprocessing.get_context("spawn").Pool(5) as pool:
        rows = pool.map(one, [(p, r["command"], s, i, b) for i in range(n)])
    k = sum(x["passed"] for x in rows); log.open("a").write(json.dumps(dict(n=t, why=why, command=r["command"], edits=r["edits"], passed=k, of=n, trials=rows)) + "\n")
    m = lambda key: sorted(x[key] for x in rows)[n // 2]
    print(f"{s} {t}: {k}/{n} fell {sum(x['fell'] for x in rows)} ahead {m('ahead')} aside {m('aside')} nod {m('nod')} | {why}", flush=True)
    return k
