# Credits

Move Lab stands on other people's work.

| What we use | From | Licence |
|---|---|---|
| The idea of changing a robot policy by letting an LLM edit its weights | Cho, Kim, Lee and Han, [Large Language Models Can Edit Robot Policies in Weight Space](https://arxiv.org/abs/2612.14417) (EDIT), 2026 | paper |
| The rehearsal physics: servo model, delays and control loop. Imported from a Quack checkout, not copied here | [Quack](https://github.com/cagataycali/quack-the-microduck) by [cagataycali](https://github.com/cagataycali) | MIT |
| The walk every recipe starts from, `microduck-walk` v7. Downloaded from its own page, not copied here | [cagataydev/microduck-walk](https://huggingface.co/cagataydev/microduck-walk) by cagataydev, trained from Pollen's checkpoint | none stated on its page |
| The robot, its description and its first policies | [MicroDuck](https://github.com/pollen-robotics/microduck) by [Pollen Robotics](https://github.com/pollen-robotics) | robot description Apache 2.0, 3D shapes CC BY-NC-SA 4.0 |
| Servo friction and motor measurements, through Quack | [BAM](https://github.com/Rhoban/bam) by Rhoban | Apache 2.0 |
| Physics engine | [MuJoCo](https://mujoco.org) | Apache 2.0 |
| 3D in the browser | [three.js](https://threejs.org) | MIT |

The duck drawn on the site is our own drawing. It moves with the joint angles from the simulation and does not use Pollen's 3D shapes.
The physics is another matter: Quack's `duck.xml` uses simplified collision shapes that its author made from Pollen's 3D files, which are CC BY-NC-SA 4.0. The site runs that file on its server. It is not in this repository.
`site/skeleton.json` holds the joint positions from Pollen's robot description, reduced to numbers. That description is Apache 2.0, and the licence is in `docs/LICENSE-apache-2.0.txt`.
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
