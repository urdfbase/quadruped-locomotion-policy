# One policy, 17 robot dogs

![Seventeen robot dogs walking on one network](dogs.gif)

A quadruped locomotion policy that is not made for one robot. The same small network walks a Unitree Go2, a B2, a Boston Dynamics Spot, an ANYmal and thirteen more, from 11 kg to 75 kg. Nothing is tuned by hand for any of them.

It works because the network never hears metres or kilograms. Speeds, joints and orders come to it in the measure of the robot it is on, so a big dog and a small one feel alike.

**[Try it in your browser](https://urdfbase.com/robot-dog-simulator/)**: pick a dog, steer it, shove it, or open your own URDF. Nothing to install. All 44 robots on one page: [the simulator on Hugging Face](https://huggingface.co/spaces/urdfbase/robot-simulator).

## Run it

```bash
git clone https://github.com/urdfbase/quadruped-locomotion-policy && cd quadruped-locomotion-policy
pip install mujoco onnxruntime pyyaml
python play.py                               # Unitree Go2, in numbers
python play.py boston-dynamics-spot --see    # Spot, in the viewer of MuJoCo
```

## How well it walks

Every robot got fifteen orders, each from standing still and out of a walk, and then sixteen shoves of 1 m/s out of eight directions. All in MuJoCo, on a flat floor. 510 of 510 walks passed, and 270 of 272 shoves were stood.

| Robot | Weight | Top speed | Walks passed | Off the speed it was told | Shoves stood |
|---|---|---|---|---|---|
| Google Barkour v0 | 11.5 kg | 1.20 m/s | 30 of 30 | 0.04 m/s | 16 of 16 |
| DEEP Robotics Lite3 | 11.9 kg | 1.24 m/s | 30 of 30 | 0.08 m/s | 16 of 16 |
| Unitree A1 | 12.5 kg | 1.30 m/s | 30 of 30 | 0.11 m/s | 16 of 16 |
| Unitree Go1 | 12.7 kg | 1.30 m/s | 30 of 30 | 0.07 m/s | 16 of 16 |
| Google Barkour vB | 14.5 kg | 1.35 m/s | 30 of 30 | 0.11 m/s | 16 of 16 |
| Unitree Go2 | 15.2 kg | 1.31 m/s | 30 of 30 | 0.07 m/s | 16 of 16 |
| Unitree As2 | 17.6 kg | 1.09 m/s | 30 of 30 | 0.06 m/s | 16 of 16 |
| Unitree AlienGo | 24.9 kg | 1.37 m/s | 30 of 30 | 0.08 m/s | 16 of 16 |
| Unitree Laikago | 25.2 kg | 1.31 m/s | 30 of 30 | 0.10 m/s | 14 of 16 |
| ANYbotics ANYmal B | 33.3 kg | 1.50 m/s | 30 of 30 | 0.12 m/s | 16 of 16 |
| Unitree A2 | 40.1 kg | 1.36 m/s | 30 of 30 | 0.06 m/s | 16 of 16 |
| ANYbotics ANYmal C | 45.0 kg | 1.09 m/s | 30 of 30 | 0.17 m/s | 16 of 16 |
| Boston Dynamics Spot | 50.3 kg | 1.47 m/s | 30 of 30 | 0.08 m/s | 16 of 16 |
| DEEP Robotics X30 | 55.8 kg | 1.55 m/s | 30 of 30 | 0.09 m/s | 16 of 16 |
| ANYbotics ANYmal D | 57.0 kg | 1.45 m/s | 30 of 30 | 0.09 m/s | 16 of 16 |
| Unitree B1 | 62.6 kg | 1.69 m/s | 30 of 30 | 0.09 m/s | 16 of 16 |
| Unitree B2 | 74.6 kg | 1.54 m/s | 30 of 30 | 0.07 m/s | 16 of 16 |

`python exam.py` measures the table again.

## What is in here

| File | |
|---|---|
| `policy.onnx` | the network, the same for all of them: 47 numbers in, 12 out, fifty times a second. 128, 128 and 64 neurons |
| `robots/<robot>/policy.yaml` | what each of those numbers means on this robot, with its joint names, gains and torque limits |
| `robots/<robot>/robot.xml` | the body for MuJoCo: true masses and joints, simple shapes for what can touch the floor |
| `dog.py` | `Policy`, the part to take along, and the robots around it |
| `play.py`, `exam.py` | a walk, and the table above |

It hears a gyro, the direction of gravity, the joints, its own last answer, the order and a metronome. It does not hear how fast it moves, so everything it needs can be measured on a real robot.

## Your own robot dog

[Open its URDF, Xacro or MJCF](https://urdfbase.com/robot-dog-simulator/). The page finds the four legs by their shape and works out what `policy.yaml` says here. If the shared network is not good enough on it, [teach it on](https://urdfbase.com/reinforcement-learning-robotics/) from this one, in the browser and without a GPU.

## Before you put it on a real robot

**Nobody has told us of this network on a real robot yet.** Take it for untested. It was taught on flat floors and sees nothing. It expects the stiffness and damping of `policy.yaml`. Begin in your own simulator, then hung on a stand, with low torque limits and a hand on the switch. If you try it, we would like to hear how it went: hello@urdfbase.com

## What else we do

These robots live at [urdfbase.com](https://urdfbase.com), robot simulation in a browser:

- [teach your own robot dog or humanoid to walk](https://urdfbase.com/reinforcement-learning-robotics/), with 500 copies of it practising at once and no GPU
- [the same for humanoids](https://github.com/urdfbase/humanoid-locomotion-policy): one policy, 27 of them, Unitree G1 and H1, Apollo and Atlas among them
- [look inside a URDF](https://urdfbase.com/viewer/) and [repair it](https://urdfbase.com/urdf-editor/), or [convert it](https://urdfbase.com/convert/) to MJCF, SDF and USD
- [have your robot taught by us](https://urdfbase.com/robot-training-service/), if you build robots

We are teaching them more: running, getting up, stairs.

## How it was taught

PPO in MuJoCo on all seventeen at once. Masses, motors, friction and loads were varied, and the robots were shoved while they learned.

Does it walk a robot it has never met? Version 1 is the answer to that: it was taught on nine of these robots and walked the other eight, too, 230 of 240 walks. It is still here under the tag `v1.0`.

## What changed

**2.1, 2 January 2027.** Taught on for ten minutes with harder shoves, on exactly the bodies in `robots/`. ANYmal C, which 2.0 made too slow, keeps its pace again. Only Laikago still falls to a shove of 1 m/s, 2 times of 16. The small ones keep to the speed they are told a little less exactly than in 2.0.

**2.0, 2 January 2027.** Taught on with all seventeen robots in class. Every walk passes now, and it keeps to the speed it is told better on thirteen of them. New: DEEP Robotics Lite3 and X30. Laikago stands on its whole foot and no longer falls: 30 of 30 walks, where version 1 passed 20. ANYmal C got slower than it is told. Inputs and outputs are the same, so a program written for 1.0 runs on.

**1.0, 28 December 2026.** Nine robots in class, fifteen in the table.

## Licence

The network and the code are under Apache 2.0. Each `robot.xml` is worked out from the maker's own model and stays under that model's licence, which lies beside it. The names of the robots belong to their makers. They have nothing to do with this project.
