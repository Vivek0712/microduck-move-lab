"""A move recipe: a few weight edits on a published walk, small enough to read and send. build() turns it into policy.onnx.

Only W and b of the walk network change. Edits are applied in order. `pose`, `swing` and `mix` speak of joints, `sense` of inputs.
  pose   joint, add (rad)       the joint is held `add` away from where the walk wants it, and the network does not notice
  swing  joint, by, around      the joint moves `by` times as far around the angle `around` (rad, as the network says it)
  mix    joint, from, by        the joint also gets `by` times what the network says to another joint
  sense  input, add, by         the network reads an input as by * value + add
"""
import hashlib, json, math, pathlib, urllib.request
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
JOINTS = ("left_hip_yaw", "left_hip_roll", "left_hip_pitch", "left_knee", "left_ankle", "neck_pitch", "head_pitch", "head_yaw", "head_roll", "mouth",
          "right_hip_yaw", "right_hip_roll", "right_hip_pitch", "right_knee", "right_ankle")
INPUTS = ("roll_rate", "pitch_rate", "yaw_rate", "gravity_x", "gravity_y", "gravity_z", *(f"angle:{j}" for j in JOINTS), *(f"speed:{j}" for j in JOINTS),
          *(f"last:{j}" for j in JOINTS), "forward", "left", "turn")
SCALE = .9                                          # what Quack multiplies a walking policy's answer with
BASES = {"microduck-walk v7": dict(repo="cagataydev/microduck-walk", sha="6a14fe7442501bfdd6fdca349665596a72f25fcd", file="policy.onnx", net="walk_",
                                   sha256="3f6f7baf71c3516b3d999e736dd1bcf6797b894ecc6520dfc830163849224695")}
OPS = {"pose": {"joint", "add"}, "swing": {"joint", "by", "around"}, "mix": {"joint", "from", "by"}, "sense": {"input", "add", "by"}}

KEYS = {"format", "name", "about", "situation", "base", "command", "edits", "made_by"}


class Bad(ValueError):
    pass


def base_bytes(name):
    b = BASES[name]
    path = HERE / "cache" / f"{b['sha256']}.onnx"
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        data = urllib.request.urlopen(f"https://huggingface.co/{b['repo']}/resolve/{b['sha']}/{b['file']}", timeout=60).read()
        if hashlib.sha256(data).hexdigest() != b["sha256"]:
            raise Bad("the downloaded base policy is not the file this recipe was made for")
        path.write_bytes(data)
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != b["sha256"]:
        raise Bad("the base policy on disk has changed")
    return data


def check(r):
    if not isinstance(r, dict) or r.get("format") != "duck-move-recipe/1":
        raise Bad("this is not a duck-move-recipe/1 file")
    if set(r) - KEYS:
        raise Bad("unknown field: " + ", ".join(sorted(map(str, set(r) - KEYS)))[:80])
    for k, most in (("about", 400), ("situation", 20), ("made_by", 80)):
        if k in r and not (isinstance(r[k], str) and len(r[k]) <= most):
            raise Bad(f"{k}: a text of at most {most} characters")
    if not isinstance(r.get("base"), str) or r["base"] not in BASES:
        raise Bad("unknown base walk; known: " + ", ".join(BASES))
    name = r.get("name")
    if not isinstance(name, str) or not 1 <= len(name) <= 40:
        raise Bad("name: 1 to 40 characters")
    number = lambda v, hi: type(v) in (int, float) and -hi <= v <= hi
    c = r.get("command")
    if not (isinstance(c, list) and len(c) == 3 and all(number(v, 1.5) for v in c)):
        raise Bad("command: [forward m/s, left m/s, turn rad/s]")
    edits = r.get("edits")
    if not isinstance(edits, list) or len(edits) > 60:
        raise Bad("edits: a list of at most 60")
    for i, e in enumerate(edits, 1):
        if not isinstance(e, dict) or not isinstance(e.get("op"), str) or e["op"] not in OPS or set(e) - {"op", "why"} - OPS[e["op"]] or not isinstance(e.get("why", ""), str) or len(e.get("why", "")) > 200:
            raise Bad(f"edit {i}: op must be one of {', '.join(OPS)}, with only its own fields")
        for k in OPS[e["op"]]:
            v = e.get(k, 0 if k in ("add", "around") else 1 if e["op"] == "sense" and k == "by" else None)
            ok = isinstance(v, str) and v in (INPUTS if k == "input" else JOINTS) if k in ("joint", "from", "input") else number(v, 5)
            if not ok:
                raise Bad(f"edit {i}: {k} is missing or out of range")
    return r


def tensors(data):
    """Where each tensor's float32 bytes sit in the ONNX file: name -> (offset, shape)."""
    def varint(i):
        out = shift = 0
        while True:
            c = data[i]; i += 1; out |= (c & 127) << shift; shift += 7
            if c < 128:
                return out, i

    def fields(i, end):
        while i < end:
            key, i = varint(i)
            if key & 7 == 0:
                v, i = varint(i); yield key >> 3, v, None      # a number
            elif key & 7 == 2:
                n, i = varint(i); yield key >> 3, i, i + n; i += n
            else:
                i += 4 if key & 7 == 5 else 8
    found = {}
    for n, a, z in fields(0, len(data)):
        if n != 7:
            continue
        for n, a, z in fields(a, z):
            if n != 5:
                continue
            shape, name, raw = [], "", None
            for k, a, z in fields(a, z):
                if k == 1:
                    if z is None:
                        shape.append(a)
                    while z is not None and a < z:
                        v, a = varint(a); shape.append(v)
                elif k == 8:
                    name = bytes(data[a:z]).decode()
                elif k == 9:
                    raw = (a, z - a)
            if raw:
                found[name] = (raw, shape)
    return found


def build(r):
    """The recipe's policy.onnx, as bytes. The same recipe always gives the same bytes."""
    check(r)
    data, net = bytearray(base_bytes(r["base"])), BASES[r["base"]]["net"]
    if not r["edits"]:
        return bytes(data)
    where = tensors(data)
    names = dict(W1="mlp.0.weight", b1="mlp.0.bias", W4="mlp.6.weight", b4="mlp.6.bias", mean="obs_normalizer._mean", std="onnx::Div_24")
    sizes = dict(W1=(512, 65), b1=(512,), W4=(15, 128), b4=(15,), mean=(65,), std=(65,))
    T = {}
    for k, n in names.items():
        a, size = where[net + n][0]
        if size != 4 * math.prod(sizes[k]):
            raise Bad("the base policy has an unexpected shape")
        T[k] = np.frombuffer(bytes(data[a:a + size]), "<f4").reshape(sizes[k]).astype(np.float64)
    W1, b1, W4, b4 = (T[k] for k in ("W1", "b1", "W4", "b4"))

    def sense(c, by, add):
        """network(by * x + add) with x normalised as (x - mean) / std"""
        col = W1[:, c].copy()
        b1[:] += col * (add + (by - 1) * T["mean"][c]) / T["std"][c]
        W1[:, c] = by * col
    for e in r["edits"]:
        if e["op"] == "sense":
            sense(INPUTS.index(e["input"]), e.get("by", 1), e.get("add", 0)); continue
        j = JOINTS.index(e["joint"])
        if e["op"] == "pose":
            b4[j] += e["add"] / SCALE
            sense(6 + j, 1, -e["add"]), sense(36 + j, 1, -e["add"] / SCALE)
        if e["op"] == "swing":
            c = e.get("around", 0)
            W4[j] *= e["by"]; b4[j] = e["by"] * (b4[j] - c) + c
        if e["op"] == "mix":
            k = JOINTS.index(e["from"])
            W4[j] += e["by"] * W4[k]; b4[j] += e["by"] * b4[k]
    for k in ("W1", "b1", "W4", "b4"):
        if not np.isfinite(T[k]).all() or np.abs(T[k]).max() > 1e4:
            raise Bad("these edits blow the weights up")
        a, size = where[net + names[k]][0]
        data[a:a + size] = T[k].astype("<f4").tobytes()
    return bytes(data)
