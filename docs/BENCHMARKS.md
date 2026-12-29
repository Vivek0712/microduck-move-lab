# Benchmarks

Simulation only, in Quack's rehearsal physics (the files listed in `lab/quack.sha256`, unchanged at Quack commit bfe7abb). 95% intervals are Wilson intervals.
The rules were written before each scored run: [first](RULE-1.md), [second](RULE-2.md). Raw output: [first](results/test-1.txt), [second](results/test-2.txt).

## Second test, the current moves

100 random starts for each situation, the same starts for every policy. The plain walk is microduck-walk v7 at the best of 0.1, 0.2, 0.3 and 0.4 m/s.

| Situation | Move | Passed | 95% | Plain walk | 95% |
|---|---|---|---|---|---|
| Bar at 19 cm | Limbo walk | 100 | 96 to 100 | 0 | 0 to 4 |
| Sill of 20 mm | High step | 94 | 88 to 97 | 28 | 20 to 38 |
| Shove of 0.6 N s from the side | Wide walk | 97 | 92 to 99 | 48 | 39 to 58 |
| Left knee motor reversed | Rewired knee | 100 | 96 to 100 | 0 | 0 to 4 |
| Left hip roll sensor off by 0.5 rad | Trusted hip | 100 | 96 to 100 | 33 | 25 to 43 |
| Nod 25 degrees while walking | Groove walk | 100 | 96 to 100 | 0, never asked to | 0 to 4 |

All six pass the rule: at least 80 of 100, and at least twice the plain walk's score with intervals that do not overlap.
The best of five published walks on the shove passed 37 of 100 (koyogi-hf/microduck-policy-run3).

## First test

| Situation | Move | Passed | Best of 59 published policies | Passed | Result |
|---|---|---|---|---|---|
| Bar at 19 cm | Limbo walk | 100 | zhoumiaosen/microduck-running | 8 | pass |
| Sill of 20 mm | High step | 92 | DenRakEiw/microduck-kessel-run | 85 | beats its own walk, not clearly the best published one |
| Shove of 0.6 N s | Wide walk, first version | 56 | koyogi-hf/microduck-policy-run3 | 33 | **failed** the mark of 80 |

Two more did not run in this physics (apirrone/microduck-footstepnet and apirrone/microduck-footsteps).

## How far the moves go

50 starts each, a run made for information after the second test, with no pass mark ([raw output](results/extra.txt)). The plain walk runs at the speed that did best in the second test.

| Change | Move | Plain walk |
|---|---|---|
| Bar at 17, 16, 15 cm | 50, 50, 23 | 0, 0, 0 |
| Sill of 16, 25, 30 mm | 49, 33, 15 | 28, 4, 0 |
| Shove of 0.4, 0.8, 1.0 N s | 50, 31, 19 | 39, 15, 4 |
| Hip sensor off by 0.3 rad (Trusted hip still takes off 0.5) | 44 | 41 |
| Hip sensor with no fault | **7** | 47 |
| Half the grip: bar, sill, shove, knee, hip, nod | 39, 47, **47**, 50, 50, 50 | 0, 13, 50, 0, 6, 0 |
| Battery at 6.4 V: bar, sill, shove, knee, hip, nod | 49, 47, 43, 50, 50, 50 | 0, 6, 15, 0, 24, 0 |

On a slippery floor the Wide walk is no better than the plain walk.

## Not solved

A ramp of 12 degrees. None of 31 edits passed any of 10 starts, and neither did the plain walk at two speeds. We did not test published policies on it.

## Limits

- No real robot was used. The physics does not model heat, wear or soft floors.
- Limbo walk: in 100 of 100 starts the head was on the floor for part of the time, 5.6% of the control steps on average and 17.1% at most. The pass mark did not forbid it. It also holds bent knees under load.
- Rewired knee and Trusted hip are the exact opposite of a fault that was known. Finding the fault is a separate problem.
- Groove walk is compared with a walk that was never asked to nod.
- Wide walk cleared the rule by one start: at 49 instead of 48 for the plain walk it would have failed the "twice" part.
- Two situations were changed during practice, before the edits that count. The sill went from 12 to 20 mm because the plain walk managed 12. The bar went from 21.5 to 19 cm because the moves had room. All bar tries in the journal were made at 21.5 cm, and sill tries 1 and 2 at 12 mm.
- [microduck-073-limbo-duck](https://huggingface.co/cagataydev/microduck-073-limbo-duck) by cagataydev was not among the 59. It was trained with RL to crouch under a ribbon at 25.5 cm, needs its own host controller, and is told to stop below 25 cm. Our bar is at 19 cm and pushes back, so the two results cannot be compared directly.
- The published policies were chosen by name and include some that are not walks. On 10 starts each, the five best pairs of policy and speed went on to 100. Under the bar only one pair passed any of the 10.

## Order of events

For the second test, the rule, the moves and `lab/test.py` were committed before the run, which the history of this repository shows.
The first test was run in a private repository. Its rule was committed there before the run, but its script (`results/test-1.py`) was not, and here they arrive together. You have to take our word for that one.
Quack's public history was rewritten during this work, which is why the first rule names commit 583ab98 and this page names bfe7abb. The physics files are the same in both.
