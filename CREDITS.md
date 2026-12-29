# Credits

Move Lab stands on other people's work.

| What we use | From | Licence |
|---|---|---|
| The idea of changing a robot policy by letting an LLM edit its weights | Cho, Kim, Lee and Han, [Large Language Models Can Edit Robot Policies in Weight Space](https://arxiv.org/abs/2612.14417) (EDIT), 2026 | paper |
| The rehearsal physics: servo model, delays and control loop. Imported from a Quack checkout, not copied here | [Quack](https://github.com/cagataycali/quack-the-microduck) by [cagataycali](https://github.com/cagataycali) | MIT |
| The dashboard where we taught four moves to a simulated duck. Run from a Quack checkout with `lab/quack.py`, its code unchanged. Our screenshots show its interface | [Quack](https://github.com/cagataycali/quack-the-microduck) by [cagataycali](https://github.com/cagataycali) | MIT |
| The walk every recipe starts from, `microduck-walk` v7. Downloaded from its own page, not copied here | [cagataydev/microduck-walk](https://huggingface.co/cagataydev/microduck-walk) by cagataydev, trained from Pollen's checkpoint | none stated on its page |
| The robot, its description and its first policies | [MicroDuck](https://github.com/pollen-robotics/microduck) by [Pollen Robotics](https://github.com/pollen-robotics) | robot description Apache 2.0, 3D shapes CC BY-NC-SA 4.0 |
| Servo friction and motor measurements, through Quack | [BAM](https://github.com/Rhoban/bam) by Rhoban | Apache 2.0 |
| Physics engine | [MuJoCo](https://mujoco.org) | Apache 2.0 |
| 3D in the browser | [three.js](https://threejs.org) | MIT |

The duck on the site is the real MicroDuck model. `site/vendor/microduck/duck.bin` is Quack's browser version of Pollen's 3D shapes, copied unchanged, and the page recolours the shell. It is CC BY-NC-SA 4.0, and so are all pictures, clips and videos of the duck here: share them under the same licence, credit Pollen Robotics, and do not use them commercially. Details are in [site/vendor/microduck/LICENSE.md](site/vendor/microduck/LICENSE.md). The joint positions in that file come from Pollen's robot description, Apache 2.0, with the licence in `docs/LICENSE-apache-2.0.txt`.
Quack's `duck.xml`, which the site runs on its server, uses collision shapes made from the same 3D files. It is not in this repository.
The four edited policies on [Hugging Face](https://huggingface.co/sparrow-decider/microduck-moves) contain weights of microduck-walk v7 and are published with cagataycali's agreement.
Move Lab is a separate project. Neither Pollen Robotics, nor the author of Quack, nor the authors of the paper have endorsed it.

## Cite the paper

```bibtex
@misc{cho2026edit,
  title={Large Language Models Can Edit Robot Policies in Weight Space},
  author={Cho, Sungmin and Kim, Jangwon and Lee, Jongsoo and Han, Soohee},
  year={2026},
  eprint={2612.14417},
  archivePrefix={arXiv},
  primaryClass={cs.RO}
}
```
