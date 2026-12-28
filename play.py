#!/usr/bin/env python3
"""Walks one of the robots and says how well it does what it is told.

    pip install mujoco onnxruntime pyyaml
    python play.py                              Unitree Go2, in numbers
    python play.py boston-dynamics-spot --see   Spot, in the viewer of MuJoCo (on a Mac: mjpython play.py ...)
"""
import sys
import time

import numpy as np

from dog import ROBOTS, Dog

robot = next((a for a in sys.argv[1:] if not a.startswith("-")), "unitree-go2")
if robot not in ROBOTS:
    sys.exit("One of these: " + ", ".join(ROBOTS))
dog = Dog(robot)
seen = None
if "--see" in sys.argv:
    from mujoco import viewer
    seen = viewer.launch_passive(dog.model, dog.data)

print(f"{dog.name}, {dog.kg:.1f} kg\n{'':10}{'told':>24}{'did':>24}   m/s ahead, m/s left, rad/s")
for name, order in [("stands", (0, 0, 0)), ("walks", (0.6, 0, 0)), ("top speed", (1.2, 0, 0)), ("stops", (0, 0, 0)), ("back", (-0.5, 0, 0)),
                    ("sideways", (0, 0.5, 0)), ("turns", (0, 0, 1.2)), ("a curve", (0.6, 0, 0.6))]:
    told, did = dog.policy.order(*order), []
    for k in range(200):
        began = time.time()
        dog.tick(told)
        if dog.fell:
            sys.exit(f"{name:10} it fell")
        if k >= 100:  # the second half counts: by then it goes as it was told
            did.append(dog.does)
        if seen:
            seen.sync()
            time.sleep(max(0, 0.02 - (time.time() - began)))
    say = lambda three: "".join(f"{x:8.2f}" for x in three)
    print(f"{name:10}{say(told)}{say(np.mean(did, axis=0))}")
