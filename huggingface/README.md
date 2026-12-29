---
pipeline_tag: robotics
tags: [microduck, robotics, model-editing, locomotion, onnx, limbo, high-step, wide-walk, groove]
library_name: onnx
base_model: cagataydev/microduck-walk
---
# MicroDuck moves made by editing weights

Six recipes that turn [cagataydev/microduck-walk](https://huggingface.co/cagataydev/microduck-walk) v7, a walking policy trained with PPO, into a new move. The edits change weights directly, with no retraining and no gradient updates. **Tested in simulation only, never on a real duck.**

| Recipe | Situation | Passed, of 100 | Baseline policy at its best of four speeds |
|---|---|---|---|
| `low-bar.json` Limbo walk | bar at 19 cm | 100 | 0 |
| `sill.json` High step | sill of 20 mm | 94 | 28 |
| `shove.json` Wide walk | 0.6 N s shove from the side | 97 | 48 |
| `motor.json` Rewired knee | left knee motor reversed | 100 | 0 |
| `sensor.json` Trusted hip | left hip roll sensor off by 0.5 rad | 100 | 33 |
| `groove.json` Groove walk | nod 25 degrees while walking | 100 | not asked to |

cagataycali also has an RL-trained [limbo policy](https://huggingface.co/cagataydev/microduck-073-limbo-duck) for a ribbon at 25.5 cm, with its own controller. It was not in this comparison.

## Use them in Quack

Open [Quack](https://github.com/cagataycali/quack-the-microduck), choose Teach, Find moves, then Hub search, and enter `sparrow-decider/microduck-moves`. Quack rehearses a move in simulation before your duck learns it.

| Policy | Commanded speed |
|---|---|
| `wide-walk.onnx` | 0.1 m/s |
| `groove-walk.onnx` | 0.2 m/s |
| `high-step.onnx` | 0.2 m/s |
| `limbo-walk.onnx` | 0.2 m/s |

**If you own a MicroDuck, please try one and [tell me how it went](https://github.com/Vivek0712/microduck-move-lab/issues/new).** I do not own one. The baseline policy, v7, had not run on a real duck either when its page was written. So:

1. Run the baseline policy first.
2. Hold the duck in the air for the first run of a move and watch the legs.
3. Start with the Wide walk, on a soft floor, with a hand close by.
4. Leave the Limbo walk for last. It crouches deep and loads the knees.

## Build them yourself

```sh
pip install numpy
python build.py recipes/low-bar.json policy.onnx
```

This downloads the baseline policy from its author's page and applies the edits. The result is the same file, byte for byte. It has 65 observations, 15 actions and a recurrent state, like the baseline.

Ask each move for the forward speed in its recipe (`command`). Wide walk was tested at 0.1 m/s, the others at 0.2.

Rewired knee and Trusted hip are only for a duck with exactly that fault. On a healthy duck they would cause it, so they are here as recipes and not as finished policies. The Limbo walk brushes its head on the floor.

Limbo walk, High step, Wide walk and Groove walk were also taught to the simulated duck in [Quack](https://github.com/cagataycali/quack-the-microduck)'s dashboard. Each stayed up in one 8-second rehearsal. That uses the same physics, so it says nothing about a real duck.

Try the moves in a browser: [microduck.sparrowdecider.com](https://microduck.sparrowdecider.com)

## Credits

The finished policies are published with the agreement of cagataycali, who made the baseline policy. Its page states no licence, so ask them before you reuse the weights for something else. The clips show Pollen Robotics' 3D model and are CC BY-NC-SA 4.0.

- Idea: Cho, Kim, Lee and Han, [Large Language Models Can Edit Robot Policies in Weight Space](https://arxiv.org/abs/2612.14417), 2026
- First walk, physics and the dashboard we tried the moves in: [cagataycali](https://github.com/cagataycali), microduck-walk and [Quack](https://github.com/cagataycali/quack-the-microduck)
- Robot: [MicroDuck](https://github.com/pollen-robotics/microduck) by Pollen Robotics

A separate project, not endorsed by any of them.
