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
| Nod 25 degrees while walking | Groove walk | 100 | 96 to 100 | 0 | 0 to 4 |

All six pass the rule: at least 80 of 100, and at least twice the plain walk with intervals that do not overlap.
The best of five published walks on the shove passed 37 of 100 (koyogi-hf/microduck-policy-run3).

## First test

| Situation | Move | Passed | Best published walk of 59 | Passed | Result |
|---|---|---|---|---|---|
| Bar at 19 cm | Limbo walk | 100 | zhoumiaosen/microduck-running | 8 | pass |
| Sill of 20 mm | High step | 92 | DenRakEiw/microduck-kessel-run | 85 | beats its own walk, not clearly the best published one |
| Shove of 0.6 N s | Wide walk, first version | 56 | koyogi-hf/microduck-policy-run3 | 33 | **failed** the mark of 80 |

The published walks were screened on 10 starts, and the best five went on to 100. Two more did not run in this physics (apirrone/microduck-footstepnet and apirrone/microduck-footsteps).

## How far the moves go

50 starts each, from the first test. The Wide walk has changed since, so its numbers are left out.

| Change | Move | Plain walk |
|---|---|---|
| Bar at 17, 16, 15 cm | 50, 47, 22 | 0, 0, 0 |
| Bar, battery at 6.4 V | 49 | 0 |
| Bar, half the grip | 40 | 0 |
| Sill of 16, 25, 30 mm | 50, 34, 14 | 25, 2, 3 |
| Sill, battery at 6.4 V | 47 | 5 |
| Sill, half the grip | 44 | 8 |

## Not solved

A ramp of 12 degrees: 0 of 33 recipes passed any of 10 starts.

## Limits

- No real robot was used. The physics does not model heat, wear or soft floors.
- The Limbo walk holds bent knees under load, and its head touches the floor in up to 4% of the steps.
- The two fault moves know which part is broken. Finding the fault is a separate problem.
- The bar, sill and shove were also used while the first moves were being made, on other random starts.
