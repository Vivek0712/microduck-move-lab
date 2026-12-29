# Rule for the three new moves

Written 2026-12-29, after the practice tries and before any scored run. Simulation only, in Quack's rehearsal physics (583ab98, not changed).
Claim to test: when the walk cannot handle a situation, an LLM can make a move that can, by editing the walk's weights, with no training.
The LLM was Claude Opus 5.6, working as "System 2" of EDIT (arXiv 2612.14417). Every try is in `journal/`: 7 for the bar, 25 for the sill, 24 for the shove, at 10 practice starts each. The cap was 60.
The heights were chosen before the edits that count: the sill went from 12 to 20 mm because the walk managed 12 mm; the bar went from 21.5 to 19 cm because the moves were lower than needed. Sill tries 1 and 2 were at 12 mm, all bar tries at 21.5 cm.

Frozen moves: `recipes/low-bar.json` (try 6), `recipes/sill.json` (try 17), `recipes/shove.json` (try 13).
Test: 100 starts per situation from the system's random source, the same starts for every policy. One run.
Rivals: microduck-walk v7 and Pollen's velstand at 0.1 to 0.4 m/s, and every published walk we found by name on Hugging Face that loads here (rough, step, stairs, recover, gale and others) at 0.2, 0.3 and 0.4 m/s. Each rival counts with its best speed on the test starts, which favours the rivals.

For each situation:
1. Works: the move passes at least 80 of 100.
2. New for this walk: v7 at its best speed passes at most half as often, and the 95% intervals do not overlap.
3. New on the Hub, among those tried: the same against the best rival of all. If 3 fails, the text says so and names the rival.

Reported without a bar: half the grip, a low battery (6.4 V), and harder versions of each situation.

Added before the run, for time: every rival and speed first does 10 of the test starts. The five best per situation, and every v7 and velstand speed, then do all 100. A policy's own command from its manifest is tried as well.
