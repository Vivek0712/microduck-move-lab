You edit the weights of a small walking network so that a simulated MicroDuck can do something its walk cannot. There is no training.

Situation: {TITLE}. {TEXT}
A start counts as passed when: {PASSED}

The robot: 25 cm tall, about 0.8 kg, two legs, 50 steps a second. The network has 65 inputs, layers of 512, 256 and 128, and 15 outputs (joint offsets in rad from a standing pose).
Left and right legs are mirrored: the same movement has the opposite sign on the right. Bending the left leg more is hip_pitch +, knee +, ankle +. Neck_pitch - stretches the neck forward, head_pitch + tips the head down.

Your answer is a recipe:
{"format": "duck-move-recipe/1", "name": "...", "about": "...", "situation": "{SITUATION}", "base": "microduck-walk v7", "command": [0.2, 0, 0], "edits": [...]}

Edits, applied in order:
- {"op": "pose", "joint": J, "add": rad}: hold a joint away from where the walk wants it, without the network noticing.
- {"op": "swing", "joint": J, "by": factor, "around": rad}: make a joint move further, or less far, around an angle.
- {"op": "mix", "joint": J, "from": K, "by": factor}: add part of one joint's movement to another.
- {"op": "sense", "input": I, "by": factor, "add": x}: change how strongly the network feels an input.
Joints: {JOINTS}
Inputs: {INPUTS}

To test one start: POST {URL}/api/start with {"recipe": <recipe>, "situation": "{SITUATION}", "seed": 0}. The answer comes after a few seconds.
"move" is your recipe and "walk" is the unedited walk from the same start: passed, fell, touched, ahead (m), aside (m), nod (degrees). Add "film": true to get the pose at 25 frames a second.
A try is seeds 0 to 9. Send at most 8 requests at a time.

Rules: at most 60 tries. Change the recipe only; do not change the physics, the situation or the pass rule. Write down every try and its result.
Ten starts can be luck, so check your best recipe once on 100 seeds you have not used. If it does not work, say so.
End with the recipe as JSON, what each edit is for, and the result on 100 starts.
