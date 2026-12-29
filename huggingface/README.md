---
tags: [microduck, robotics, model-editing]
library_name: onnx
base_model: cagataydev/microduck-walk
---
# MicroDuck moves made by editing weights

Six recipes that turn [cagataydev/microduck-walk](https://huggingface.co/cagataydev/microduck-walk) v7 into a new move. No training was done. **Tested in simulation only, never on a real duck.**

| Recipe | Situation | Passed, of 100 | Plain walk at its best of four speeds |
|---|---|---|---|
| `low-bar.json` Limbo walk | bar at 19 cm | 100 | 0 |
| `sill.json` High step | sill of 20 mm | 94 | 28 |
| `shove.json` Wide walk | 0.6 N s shove from the side | 97 | 48 |
| `motor.json` Rewired knee | left knee motor reversed | 100 | 0 |
| `sensor.json` Trusted hip | left hip roll sensor off by 0.5 rad | 100 | 33 |
| `groove.json` Groove walk | nod 25 degrees while walking | 100 | not asked to |

The first walk's page states no licence, so this page holds the recipes and not the finished networks. To make one:

```sh
pip install numpy
python build.py recipes/low-bar.json policy.onnx
```

This downloads the first walk from its author's page and applies the edits. The result has 65 inputs, 15 outputs and memory in and out, like the walk itself.

Ask each move for the forward speed in its recipe (`command`). Wide walk was tested at 0.1 m/s, the others at 0.2.

Rewired knee and Trusted hip are only for a duck with exactly that fault. On a healthy duck they would cause it. The Limbo walk brushes its head on the floor.

Limbo walk, High step, Wide walk and Groove walk were also taught to the simulated duck in [Quack](https://github.com/cagataycali/quack-the-microduck)'s dashboard. Each stayed up in one 8-second rehearsal. That uses the same physics, so it says nothing about a real duck.

Try the moves in a browser: [microduck.sparrowdecider.com](https://microduck.sparrowdecider.com)

## Credits

- Idea: Cho, Kim, Lee and Han, [Large Language Models Can Edit Robot Policies in Weight Space](https://arxiv.org/abs/2612.14417), 2026
- First walk, physics and the dashboard we tried the moves in: [cagataycali](https://github.com/cagataycali), microduck-walk and [Quack](https://github.com/cagataycali/quack-the-microduck)
- Robot: [MicroDuck](https://github.com/pollen-robotics/microduck) by Pollen Robotics

A separate project, not endorsed by any of them.
