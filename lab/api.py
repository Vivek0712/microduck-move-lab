"""What Move Lab can do, without a web server around it. The local server and the hosted one both call handle()."""
import hashlib, io, json, os, pathlib, re, tempfile, zipfile, zlib
import numpy as np
import recipe, world

HERE = pathlib.Path(__file__).resolve().parent
TMP = pathlib.Path(tempfile.gettempdir()) / "movelab"
WALK = dict(format="duck-move-recipe/1", name="The walk as it is", base="microduck-walk v7", command=[.2, 0, 0], edits=[])
LEVEL = {"low-bar": ("height", .14, .27, 1000, "Bar height, mm"), "sill": ("height", .004, .04, 1000, "Sill height, mm"), "shove": ("size", .1, 1.2, 1, "Shove, N s"),
         "sensor": ("wrong", -.8, .8, 1, "Sensor error, rad"), "ramp": ("degrees", 0, 25, 1, "Slope, degrees"), "groove": ("nod", 5, 60, 1, "Nod, degrees")}
FAULT = "Only for a duck with exactly this fault. On a healthy duck it would cause the fault."
SHARE_POLICY = os.environ.get("MOVELAB_HOSTED") != "1"      # the hosted lab gives out recipes, not network files


def situations():
    return {k: dict(title=v["title"], text=v["text"], passed=v["passed"], seconds=v["seconds"],
                    level=dict(key=LEVEL[k][0], low=LEVEL[k][1], high=LEVEL[k][2], times=LEVEL[k][3], name=LEVEL[k][4], value=v[LEVEL[k][0]]) if k in LEVEL else None) for k, v in world.SITUATIONS.items()}


def policy_file(data):
    TMP.mkdir(exist_ok=True); p = TMP / (hashlib.sha256(data).hexdigest() + ".onnx")
    if not p.exists():
        q = p.with_suffix(f".{os.getpid()}"); q.write_bytes(data); q.replace(p)
    return p


def manifest(r, sha):
    base = recipe.BASES[r["base"]]
    return dict(schema_version=2, model_api=3, obs_len=65, action_len=15, robot=dict(model="microduck", hw_rev=1, servos="xl330", control_hz=50),
                name=re.sub(r"[^a-z0-9]+", "-", r["name"].lower()).strip("-") or "move", kind="episodic", entry_pose="standing", duration_s=8.0,
                description=(FAULT + " " if r.get("situation") in world.FAULTS else "") + (r.get("about") or r["name"])[:180] + " Made by editing weights, tested in simulation only.",
                command=dict(encoding="constant", idle=[0, 0, 0], active=r["command"]), action_scale=.9, policy_file="policy.onnx", policy_sha256=sha,
                recurrent=dict(inputs=["h_in", "c_in"], outputs=["h_out", "c_out"], shape=[1, 1, 5], dtype="float32", initial=0.0),
                training=dict(base_checkpoint=f"{base['repo']}@{base['sha']}", method="weight-space edits from a recipe, no retraining", idea="arXiv:2612.14417"),
                eval=dict(simulation_only=True, hardware_validated=False), simulation_only=True, hardware_validated=False)


def pack(r, result=None):
    data = recipe.build(r); sha = hashlib.sha256(data).hexdigest(); s = world.SITUATIONS.get(r.get("situation"))
    text = [f"# {r['name']}", "", r.get("about", ""), "", "A move for the MicroDuck, made by editing the weights of a published walking policy, with no retraining. **Tested in simulation only, never on a real duck.**"]
    if r.get("situation") in world.FAULTS:
        text += ["", f"**{FAULT}**"]
    if s:
        text += ["", f"Situation: {s['title']}. {s['text']}", f"A start passes when: {s['passed']}"]
    if result:
        text += ["", "This result was reported by the browser that made the pack. Nobody checked it, so run the test again yourself.", "", "| | Passed | Fell |", "|---|---|---|", *(f"| {n} | {result[k]['passed']} of {result['n']} | {result[k]['fell']} |" for n, k in (("This move", "move"), ("The walk as it is", "walk")))]
    text += ["", "## Check it yourself", "", "Drop this zip on Move Lab, or upload it with the button there. It rebuilds the policy from `recipe.json` and runs it in new randomized rollouts.",
             "To get the policy file, run `python lab/build.py recipe.json` in the Move Lab repository. It downloads the first walk from its author's page.",
             f"The file it makes has this SHA-256: `{sha}`", "", "## Credits", "", "- Idea: EDIT, Cho, Kim, Lee and Han, arXiv:2612.14417",
             "- First walk: [cagataydev/microduck-walk](https://huggingface.co/cagataydev/microduck-walk) v7", "- Physics: [Quack](https://github.com/cagataycali/quack-the-microduck) by cagataycali", "- Robot: [MicroDuck](https://github.com/pollen-robotics/microduck) by Pollen Robotics", ""]
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("recipe.json", json.dumps(r, indent=1)); z.writestr("manifest.json", json.dumps(manifest(r, sha), indent=1)); z.writestr("README.md", "\n".join(text))
        if SHARE_POLICY:
            z.writestr("policy.onnx", data)
        if result:
            z.writestr("results.json", json.dumps(result, indent=1))
    return manifest(r, sha)["name"], out.getvalue()


def upload(data):
    if len(data) > 9 << 20 or data[:1] == b"{" and len(data) > 1 << 18:
        raise recipe.Bad("that file is too large")
    if data[:2] == b"PK":
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                size = {i.filename: i.file_size for i in z.infolist()}
                if size.get("recipe.json", 1 << 30) > 1 << 18 or size.get("policy.onnx", 0) > 8 << 20:
                    raise recipe.Bad("the zip has no recipe.json, or a file in it is too large")
                r = recipe.check(json.loads(z.read("recipe.json")))
                return dict(recipe=r, rebuilt_same=z.read("policy.onnx") == recipe.build(r) if "policy.onnx" in size else None)
        except recipe.Bad:
            raise
        except (zipfile.BadZipFile, ValueError, RecursionError, NotImplementedError, RuntimeError, EOFError, KeyError, zlib.error):
            raise recipe.Bad("that zip cannot be read") from None
    if data.lstrip()[:1] == b"{":
        try:
            return dict(recipe=recipe.check(json.loads(data)), rebuilt_same=None)
        except recipe.Bad:
            raise
        except (ValueError, RecursionError):
            raise recipe.Bad("that file is not a recipe") from None
    if not SHARE_POLICY:
        raise recipe.Bad("the online lab takes recipes and packs. To test a policy.onnx, run Move Lab on your own computer")
    p = policy_file(data)
    try:
        n = world.q.Network(p); n(np.zeros(65 if n.mouth else 61))
    except Exception as e:
        p.unlink(missing_ok=True); raise recipe.Bad(f"that is not a MicroDuck policy: {str(e)[:120]}") from None
    return dict(policy=p.stem)


def start(q):
    """One random start, for the walk as it is and for the move."""
    s = q.get("situation")
    if not isinstance(s, str) or s not in world.SITUATIONS:
        raise recipe.Bad("situation: one of " + ", ".join(world.SITUATIONS))
    seed, change = q.get("seed"), {}
    if type(seed) is not int or not 0 <= seed < 1 << 53:
        raise recipe.Bad("seed: a whole number")
    if s in LEVEL and q.get("level") is not None:
        key, low, high = LEVEL[s][:3]
        if type(q["level"]) not in (int, float) or not low <= q["level"] <= high:
            raise recipe.Bad(f"level: {low} to {high}")
        change = {key: q["level"]}
    if q.get("policy"):
        path, sha = TMP / f"{q['policy']}.onnx", q["policy"]
        if not (SHARE_POLICY and isinstance(q["policy"], str) and re.fullmatch("[0-9a-f]{64}", q["policy"]) and path.exists()):
            raise recipe.Bad("upload that policy first")
        command = recipe.check(WALK | dict(command=q.get("command")))["command"]
    else:
        r = recipe.check(q.get("recipe")); data, command = recipe.build(r), r["command"]; sha = hashlib.sha256(data).hexdigest()
        TMP.mkdir(exist_ok=True); path = TMP / f"one-{os.getpid()}.onnx"; path.write_bytes(data)      # one file, written over by the next test
    base, film, out = policy_file(recipe.base_bytes(WALK["base"])), q.get("film") is True, {}
    for name, p, c in (("walk", base, [world.BEST[s], 0, 0]), ("move", path, command)):
        if name == "walk" and q.get("walk") is False:
            continue
        try:
            out[name] = world.trial(p, c, s, seed, base, film, **change)
        except Exception as e:
            out[name] = dict(seed=seed, passed=False, fell=False, touched=False, ahead=0, aside=0, nod=0, seconds=0, upright=False, error=str(e)[:160])
    return out | dict(policy_sha256=sha, walk_speed=world.BEST[s])


def prompt(s, url):
    d = world.SITUATIONS[s]; text = (HERE / "PROMPT.md").read_text()
    for k, v in dict(TITLE=d["title"], TEXT=d["text"], PASSED=d["passed"], SITUATION=s, URL=url, JOINTS=", ".join(recipe.JOINTS), INPUTS=", ".join(recipe.INPUTS)).items():
        text = text.replace("{" + k + "}", v)
    return text


def handle(method, path, body, url):
    """-> status, content type, bytes, extra headers"""
    say = lambda code, x: (code, "application/json", json.dumps(x).encode(), {})
    try:
        if method == "GET" and path == "/api/state":
            return say(200, dict(situations=situations(), joints=recipe.JOINTS, inputs=recipe.INPUTS, hosted=not SHARE_POLICY))
        if method == "GET" and path.startswith("/api/prompt/") and path[12:] in world.SITUATIONS:
            return 200, "text/plain; charset=utf-8", prompt(path[12:], url).encode(), {}
        if method == "POST" and path == "/api/upload":
            return say(200, upload(body))
        if method == "POST" and path in ("/api/start", "/api/pack"):
            try:
                q = json.loads(body)
            except (ValueError, RecursionError):
                raise recipe.Bad("send JSON") from None
            if not isinstance(q, dict):
                raise recipe.Bad("send a JSON object")
            if path == "/api/start":
                return say(200, start(q))
            r, res = recipe.check(q.get("recipe")), q.get("result")
            if res is not None:
                whole = lambda v: type(v) is int and 0 <= v <= 1000
                try:
                    res = dict(simulated=True, situation=str(res["situation"])[:20], level=res.get("level"), n=res["n"], seeds=res["seeds"][:1000], **{k: dict(passed=res[k]["passed"], fell=res[k]["fell"]) for k in ("walk", "move")})
                    if not (whole(res["n"]) and all(whole(res[k][x]) for k in ("walk", "move") for x in ("passed", "fell")) and all(type(x) is int for x in res["seeds"]) and type(res["level"]) in (int, float, type(None))):
                        raise TypeError
                except (KeyError, TypeError, AttributeError, OverflowError):
                    raise recipe.Bad("result: not a Move Lab result") from None
            name, data = pack(r, res)
            return 200, "application/zip", data, {"Content-Disposition": f'attachment; filename="{name}.zip"'}
        return say(404, dict(error="not here"))
    except recipe.Bad as e:
        return say(400, dict(error=str(e)[:300]))
