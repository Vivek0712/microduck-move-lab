"""Situations for a MicroDuck in Quack's own rehearsal physics (app/rehearse.py, imported and left as it is). Simulation only."""
import json, math, os, pathlib, sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np

QUACK = pathlib.Path(os.environ.get("QUACK_REPO") or pathlib.Path(__file__).resolve().parent.parent / ".quack").expanduser()
sys.path.insert(0, str(QUACK)); sys.dont_write_bytecode = True
from app import rehearse as q  # noqa: E402
import mujoco  # noqa: E402

BAR_X, SILL_X = .45, .40
SITUATIONS = {
    "low-bar": dict(title="A bar at 19 cm", text="A bar hangs across the way with 19 cm under it. A walking MicroDuck is 27 to 28 cm tall.", seconds=14,
                    passed="Goes 25 cm past the bar without touching it or falling, and is upright at the end.", height=.19),
    "sill": dict(title="A door sill of 20 mm", text="A sill 20 mm high and 3 cm long lies across the way. The walk lifts its feet about 13 mm.", seconds=12,
                 passed="Both feet get 15 cm past the sill without a fall, and the duck is upright at the end.", height=.02),
    "shove": dict(title="A shove from the side", text="While it walks, the duck is shoved from the left or right with 0.6 N s, at a random moment of its step.", seconds=8,
                  passed="Does not fall, and goes at least 40 cm forward in the 8 s.", size=.6),
    "sensor": dict(title="A hip sensor that lies", text="From the first step, the left hip roll sensor reads 0.5 rad (29 degrees) too high, and the walk veers off.", seconds=8,
                   passed="Walks at least 1 m forward in 8 s, ends within 30 cm of the line, and does not fall.", wrong=.5, joint=1),
    "motor": dict(title="A knee wired backwards", text="From the first step, the left knee motor turns the opposite way to what the network asks.", seconds=8,
                  passed="Walks at least 1 m forward in 8 s, ends within 30 cm of the line, and does not fall.", joint=3),
    "ramp": dict(title="A ramp", text="The floor climbs at 12 degrees.", seconds=10, passed="Walks at least 80 cm up the ramp in 10 s and does not fall.", degrees=12.),
    "groove": dict(title="Nod to the beat", text="Walk and nod the head with every step. The baseline policy was never asked to.", seconds=8,
                   passed="Nods at least 25 degrees up and down within a second, walks at least 80 cm and does not fall.", nod=25.),
}
FAULTS = ("sensor", "motor")
BEST = {"low-bar": .2, "sill": .3, "shove": .1, "sensor": .4, "motor": .2, "ramp": .2, "groove": .2}     # the baseline policy's best forward speed of 0.1 to 0.4 m/s in docs/results/test-2.txt


def rot(w):
    R = np.zeros(9); mujoco.mju_quat2Mat(R, w); return R.reshape(3, 3)


class World:
    """A Quack duck with something in its way."""

    def __init__(self, situation, seed, **change):
        s = self.s = {**SITUATIONS.get(situation, {}), **change}
        self.situation, rng = situation, np.random.default_rng([seed, 77])
        d = self.duck = q.Duck(False)
        self.things = []
        if situation in ("low-bar", "sill"):
            spec = mujoco.MjSpec.from_file(str(q.MODEL))
            x, half, z = (BAR_X, (.01, .4, .01), s["height"] + .01) if situation == "low-bar" else (SILL_X, (.015, .4, s["height"] / 2), s["height"] / 2)
            x += rng.uniform(-.04, .04)
            spec.worldbody.add_geom(name="thing", type=mujoco.mjtGeom.mjGEOM_BOX, size=half, pos=(x, 0, z), friction=[1, .005, .0001], contype=3, conaffinity=3)
            d.model = spec.compile(); d.model.opt.timestep = 1 / q.HZ / q.SUBSTEPS
            d.data = mujoco.MjData(d.model); d.servos = q.Servos(d.model)
            mujoco.mj_setConst(d.model, d.data); mujoco.mj_resetDataKeyframe(d.model, d.data, 0)
            d.data.qpos[2], d.data.qpos[d.at[:, 0]] = .12, d.home
            self.things, self.thing = [dict(at=[x, 0, z], half=list(half))], d.model.geom("thing").id
        if s.get("grip"):
            d.model.geom_friction[:, 0] *= s["grip"]
        if s.get("volts"):
            d.servos.volts = s["volts"]
        yaw = rng.uniform(-1, 1) * math.radians(4)
        d.data.qpos[3:7] = [math.cos(yaw / 2), 0, 0, math.sin(yaw / 2)]
        self.up = np.array([0., 0, 1])                       # away from the floor
        if situation == "ramp":                              # the floor turns, and the duck starts square to it
            g = -math.radians(s["degrees"]); tip, both = np.array([math.cos(g / 2), 0, math.sin(g / 2), 0]), np.zeros(4)
            g_id = d.model.geom("floor").id; d.model.geom_sameframe[g_id] = 0; d.model.geom_quat[g_id] = tip; self.up = rot(tip)[:, 2]
            mujoco.mju_mulQuat(both, tip, d.data.qpos[3:7].copy()); d.data.qpos[3:7], d.data.qpos[:3] = both, self.up * .12
        d.data.qpos[d.at[:, 0]] += rng.uniform(-.05, .05, 15) * (np.arange(15) != q.MOUTH)
        d.servos.random, d.servos.queue = np.random.default_rng([seed, 5]), [d.joints()] * 7
        mujoco.mj_forward(d.model, d.data)
        self.feet = [d.model.site(n).id for n in ("left_foot", "right_foot")]
        self.shove_at, self.side = 2.5 + rng.uniform(0, .8), rng.choice([-1, 1])

    def step(self, net, twist, still):
        d = self.duck
        d.step(net, twist, 1. if still else q_scale, .8 if still else 1.)


q_scale = .9


class Faulty(q.Network):
    """The same network with a fault between it and the robot."""
    fault = None

    def __call__(self, o):
        if self.fault == "sensor":
            o = o.copy(); o[6 + self.joint] += self.wrong
        if self.fault == "motor":                             # it remembers what it said, not what the motor did
            o = o.copy(); o[36 + self.joint] = getattr(self, "said", o[36 + self.joint])
        a = super().__call__(o)
        if self.fault == "motor":
            a = a.copy(); self.said = a[self.joint]; a[self.joint] = -a[self.joint]
        return a


def trial(policy, command, situation, seed, stand=None, film=False, **change):
    """Stand 1.5 s on `stand` (the unedited walk), then the move for the whole time, then 1 s of standing again."""
    w = World(situation, seed, **change); d, s = w.duck, w.s
    move, rest = Faulty(policy), q.Network(stand or policy)
    if situation in FAULTS:
        move.fault, move.wrong, move.joint = situation, s.get("wrong"), s["joint"]
    rows, frames, touched = [], [], 0

    def step(net, twist, still):
        nonlocal touched
        w.step(net, twist, still)
        p = d.data.qpos; up = float(rot(p[3:7])[:, 2] @ w.up)
        rows.append([p[0], p[1], p[:3] @ w.up, up, *(d.data.site_xpos[f][0] for f in w.feet), math.degrees(d.joints()[6])])
        if w.things:
            touched += any(w.thing in (c.geom1, c.geom2) and d.model.geom(c.geom1 + c.geom2 - w.thing).name != "floor" for c in d.data.contact[:d.data.ncon])
        if film and len(rows) % 2:
            frames.append([round(float(v), 4) for v in (*p[:7], *d.joints())])
    for _ in range(75):
        step(rest, [0, 0, 0], True)
    begin, still = len(rows), math.hypot(*command) < .05
    for i in range(round(s["seconds"] * q.HZ)):
        t = i / q.HZ
        d.data.xfrc_applied[1, 1] = w.side * s["size"] / .1 if situation == "shove" and w.shove_at <= t < w.shove_at + .1 else 0
        step(move, list(command), still)
        if w.things and min(rows[-1][4:6]) > w.things[0]["at"][0] + (.25 if situation == "low-bar" else .15):
            break
    took = (len(rows) - begin) / q.HZ
    end = len(rows) - 1
    for _ in range(0 if situation in FAULTS else 50):         # a broken duck keeps its fault, so it is not asked to stand on the other network
        step(rest, [0, 0, 0], True)
    r = np.array(rows)
    fell = bool((r[begin:, 3] < .5).any() or (r[begin:, 2] < .06).any())
    ahead, aside, upright = float(r[end, 0] - r[begin, 0]), float(r[end, 1] - r[begin, 1]), bool(r[-1, 3] > .8)
    nod = float(np.median([np.ptp(r[i:i + 50, 6]) for i in range(begin + 50, end - 50, 25)] or [0]))
    if situation == "low-bar":
        good = min(r[end, 4:6]) > w.things[0]["at"][0] + .25 and not touched
    elif situation == "sill":
        good = min(r[end, 4:6]) > w.things[0]["at"][0] + .15
    elif situation == "groove":
        good = nod >= s["nod"] and ahead >= .8
    else:
        good = ahead >= {"shove": .4, "ramp": .8}.get(situation, 1.) and (situation not in FAULTS or abs(aside) <= .3)
    out = dict(seed=int(seed), passed=bool(good and upright and not fell), fell=fell, touched=touched > 0, ahead=round(ahead, 3), aside=round(aside, 3), nod=round(nod, 1), seconds=round(took, 2), upright=upright)
    return out | (dict(frames=frames, fps=25, things=w.things, up=[round(float(x), 4) for x in w.up], **(dict(shove=[round(1.5 + w.shove_at, 2), int(w.side)]) if situation == "shove" else {})) if film else {})
