# Move Lab

**Give a simulated MicroDuck a new move with a few one-line edits to the weights of its walking policy. No retraining.**

[Open the lab](https://vivek0712.github.io/microduck-move-lab) | [Read the story](https://vivek0712.github.io/microduck-move-lab/blog/) | [Benchmarks](docs/BENCHMARKS.md) | [Credits](CREDITS.md)

| | |
|---|---|
| ![Limbo walk](docs/img/low-bar.gif) **Limbo walk.** Passes under a bar at 19 cm in 100 of 100 rollouts. The baseline policy: 0. | ![High step](docs/img/sill.gif) **High step.** Steps over a 20 mm sill in 94 of 100. The baseline policy: 28. |
| ![Wide walk](docs/img/shove.gif) **Wide walk.** Survives a 0.6 N s shove in 97 of 100. The baseline policy: 48. | ![Rewired knee](docs/img/motor.gif) **Rewired knee.** Walks with one knee motor wired backwards in 100 of 100. The baseline policy: 0. |
| ![Trusted hip](docs/img/sensor.gif) **Trusted hip.** Walks straight with a hip sensor that is 0.5 rad off in 100 of 100. The baseline policy: 33. | ![Groove walk](docs/img/groove.gif) **Groove walk.** Nods with every stride in 100 of 100. The baseline policy was never asked to. |

White is the published walk, yellow is the edited one. All numbers come from simulation, 100 randomized rollouts each, with the baseline policy at its best of four speeds. Nothing here has run on a real duck, because I do not own one. If you do, please [try a move and tell me how it went](https://github.com/Vivek0712/microduck-move-lab/issues/new).

## How it works

![Four steps: find where it fails, edit a few weights, let physics judge, keep it or try again](docs/img/how.png)

The idea is from the paper [Large Language Models Can Edit Robot Policies in Weight Space](https://arxiv.org/abs/2612.14417) (EDIT). A move is a short recipe, and `lab/recipe.py` applies it to the weights of [microduck-walk](https://huggingface.co/cagataydev/microduck-walk) v7:

```json
{"op": "pose",  "joint": "left_knee", "add": 0.8}
{"op": "swing", "joint": "left_knee", "by": 1.6, "around": -0.3}
{"op": "mix",   "joint": "head_pitch", "from": "left_knee", "by": 0.9}
{"op": "sense", "input": "angle:left_hip_roll", "add": -0.5}
```

| Edit | What it does | Weights it changes |
|---|---|---|
| `pose` | shifts a joint for the whole walk | the joint's output bias, and the first layer's bias so the policy does not fight it |
| `swing` | makes a joint move more or less | the joint's output row |
| `mix` | ties one joint to another | adds one output row to another |
| `sense` | rescales or shifts what the policy feels | one input column of the first layer |

These edits shift or rescale what the policy takes in and gives out. A whole move changes 129 to 1,153 of the roughly 200,000 parameters in the walking policy. The file holds four more networks of that size, and no edit touches those.

An LLM proposes a recipe, reads what ten simulated rollouts did, and tries again, at most 60 times. The finished move is frozen and scored once on starts it has never seen.

## Run it

```sh
./start.sh          # then open http://127.0.0.1:8095
```

It needs [uv](https://docs.astral.sh/uv) and git. The script fetches [Quack](https://github.com/cagataycali/quack-the-microduck), whose rehearsal physics does the judging, and downloads the first walk from its author's page. On your own computer you can also upload any MicroDuck `policy.onnx` and test it.

Make the policy file for a move:

```sh
export QUACK_REPO=$PWD/.quack
.venv/bin/python lab/build.py lab/recipes/low-bar.json policy.onnx
```

The result has the usual MicroDuck shape (65 inputs, 15 outputs, memory in and out), so it loads wherever microduck-walk v7 does. Read "On a real duck" on the site before you try one, and never load Rewired knee or Trusted hip on a healthy duck: they would cause the fault they are made for.

## Try them in Quack

The four moves for a healthy duck are on Hugging Face: [sparrow-decider/microduck-moves](https://huggingface.co/sparrow-decider/microduck-moves). In [Quack](https://github.com/cagataycali/quack-the-microduck), choose Teach, Find moves, then Hub search, and enter `sparrow-decider/microduck-moves`. The baseline policy, v7, had not run on a real duck when its page was written, so run that one first.

## Tested in Quack's dashboard

[![Watch the 38 second film: MicroDuck meets a bar, gets eight weight edits and limbos](docs/img/quack-film.jpg)](https://vivek0712.github.io/microduck-move-lab/media/quack-16x9.mp4)

![Limbo walk, High step, Wide walk and Groove walk running from the Teach panel of Quack's dashboard](docs/img/quack-teach.jpg)

[Quack](https://github.com/cagataycali/quack-the-microduck) by [cagataycali](https://github.com/cagataycali) is the open source app for MicroDuck. Its Teach panel rehearses a policy in simulation before a duck learns it. We taught its simulated duck the four moves made for a healthy duck, and each played from its button:

| Move | Quack's rehearsal, one 8-second run |
|---|---|
| Limbo walk | stayed up, 1.73 m |
| High step | stayed up, 2.12 m |
| Groove walk | stayed up, 1.33 m |
| Wide walk | stayed up, 0.89 m |

This shows that the files load and run in Quack. It uses the same physics as our own tests, on a flat floor, so it is not evidence about a real duck.

To test your own recipes the same way before you publish them, install Quack once with `make setup` in its folder (it needs Node.js 24 and Make). Then, from this folder:

```sh
export QUACK_REPO=/path/to/quack-the-microduck
"$QUACK_REPO/.venv/bin/python" lab/quack.py
```

Open http://127.0.0.1:8096, choose Teach, Find moves, then Hub search, and look for `move-lab`. The moves come from your own disk. Nothing is published, and Quack's code is not changed.

## Make your own move

1. Open the lab and drag the sliders. "Copy a link" puts the whole move in the address.
2. Or copy the LLM prompt from the page. It tells an assistant about the robot, the edits, the test and the rules.
3. Send a recipe as a pull request to `lab/recipes/`, with its journal of tries.

cagataycali also has an RL-trained [limbo policy](https://huggingface.co/cagataydev/microduck-073-limbo-duck). It crouches under a ribbon at 25.5 cm with a separate controller that measures the gate, and passed 100 of 100 of its own tests. It was not in our comparison.

The ramp in the lab is unsolved. We tried 31 edits and none passed.

## What is in here

| Folder | Contents |
|---|---|
| `lab/` | recipes, the weight editor, the situations, the local server, tests, and a journal of every try |
| `site/` | the page, the blog and the MicroDuck 3D model |
| `film/` | makes the videos from the same recordings. `film/quack.mjs` films the moves in Quack |
| `docs/` | benchmarks, and the rules written before each scored run |
| `infra/` | what runs microduck.sparrowdecider.com |

Check a running lab with `.venv/bin/python lab/test_lab.py`. Repeat the scored test with `.venv/bin/python lab/test.py`.

## Credits

The idea belongs to Sungmin Cho, Jangwon Kim, Jongsoo Lee and Soohee Han. The physics, the first walk and the Quack dashboard we tried the moves in are by [cagataycali](https://github.com/cagataycali). Thank you. The robot is by [Pollen Robotics](https://github.com/pollen-robotics/microduck). [CREDITS.md](CREDITS.md) has the full list, the licences and the citation.

Move Lab is a separate project and none of them endorse it. The code here is MIT. The 3D model and every picture of the duck are by Pollen Robotics, CC BY-NC-SA 4.0, not for commercial use. The baseline policy has no stated licence, so its weights are not in this repository. The four edited policies on [Hugging Face](https://huggingface.co/sparrow-decider/microduck-moves) are published with cagataycali's agreement.
