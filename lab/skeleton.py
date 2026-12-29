"""Writes site/skeleton.json: the joints of the MicroDuck (from Pollen's robot description, Apache 2.0). No 3D shapes."""
import json, pathlib, sys
import numpy as np, world
q, d = world.q, world.q.Duck(False); m = d.model
out = []
for b in range(1, m.nbody):
    js = [j for j in range(m.njnt) if m.jnt_bodyid[j] == b and m.jnt_type[j] == 3]
    named = [(q.JOINTS.index(m.joint(j).name), m.jnt_axis[j], m.jnt_pos[j]) for j in js if m.joint(j).name in q.JOINTS]
    out.append(dict(name=m.body(b).name, parent=int(m.body_parentid[b]) - 1, at=np.round(m.body_pos[b], 5).tolist(), turn=np.round(m.body_quat[b], 5).tolist(),
                    **(dict(joint=named[0][0], axis=np.round(named[0][1], 3).tolist(), pivot=np.round(named[0][2], 5).tolist()) if named else {})))
(pathlib.Path(__file__).resolve().parent.parent / "site/skeleton.json").write_text(json.dumps(out))
if "-v" in sys.argv:
    for b in range(1, m.nbody):
        P = []
        for g in range(m.ngeom):
            if m.geom_bodyid[g] == b and m.geom_dataid[g] >= 0:
                a, c = m.mesh_vertadr[m.geom_dataid[g]], m.mesh_vertnum[m.geom_dataid[g]]; P.append(m.mesh_vert[a:a + c] @ d.mj_rot(m.geom_quat[g]).T + m.geom_pos[g] if hasattr(d, "mj_rot") else m.mesh_vert[a:a + c] @ world.rot(m.geom_quat[g]).T + m.geom_pos[g])
        P = np.concatenate(P) if P else np.zeros((1, 3))
        W = P @ d.data.xmat[b].reshape(3, 3).T + d.data.xpos[b]
        print(b - 1, out[b - 1]["name"], "parent", out[b - 1]["parent"], "joint", out[b - 1].get("joint"), "axis", out[b - 1].get("axis"), "local", np.round(P.min(0), 3), np.round(P.max(0), 3), "world", np.round(W.min(0), 3), np.round(W.max(0), 3))
    print({m.site(i).name: (int(m.site_bodyid[i]) - 1, np.round(m.site_pos[i], 3).tolist()) for i in range(m.nsite)})
