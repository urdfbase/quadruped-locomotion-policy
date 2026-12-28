#!/usr/bin/env python3
"""The exam behind the table in README.md: every robot, fifteen orders, calm and shoved.

    python exam.py                 all of them, some minutes
    python exam.py unitree-go2     one

Calm: 8 s an order, twice, once from standing still and once out of a walk. It
fails when it falls, or when it stands though it was told to go. Off is how far
the speed over the ground is from what it was told, on average.
Shoved: 1 m/s out of eight directions, while it stands and while it walks.
"""
import sys

import numpy as np

from dog import ROBOTS, Dog

ORDERS = [(0, 0, 0), (.3, 0, 0), (.5, 0, 0), (1, 0, 0), (1.2, 0, 0), (-.5, 0, 0), (-1, 0, 0), (0, .3, 0), (0, -.3, 0), (0, .5, 0), (0, -.5, 0),
          (0, 0, 1), (0, 0, -1), (.8, 0, .6), (.6, .3, -.5)]


def exam(robot):
    dog, off, calm, up = Dog(robot), [], 0, 0
    top = 0
    for order in ORDERS:
        for warm in (False, True):
            dog.reset()
            for _ in range(100 if warm else 25):
                dog.tick(dog.policy.order(0.5 if warm else 0, 0, 0))
            told, did = dog.policy.order(*order), []
            for k in range(400):
                dog.tick(told)
                if dog.fell:
                    break
                if k >= 150:
                    did.append(dog.does)
            if dog.fell:
                continue
            mean = np.mean(did, axis=0)
            stuck = np.linalg.norm(told[:2]) > 0.1 and np.linalg.norm(mean[:2]) < 0.3 * np.linalg.norm(told[:2])
            calm += not stuck
            off.append(np.hypot(*(mean - told)[:2]))
            top = max(top, mean[0])
    for speed in (0, 0.6):
        for k in range(8):
            dog.reset()
            told = dog.policy.order(speed, 0, 0)
            for _ in range(125 + 3 * k):
                dog.tick(told)
            dog.shove(1.0, k * np.pi / 4)
            for _ in range(200):
                dog.tick(told)
                if dog.fell:
                    break
            up += not dog.fell
    return dog.name, dog.kg, top, calm, 2 * len(ORDERS), np.mean(off), up


print("| Robot | Weight | Top speed | Walks passed | Off the speed it was told | Shoves of 1 m/s it stood |\n|---|---|---|---|---|---|")
for robot in sys.argv[1:] or ROBOTS:
    name, kg, top, calm, of, off, up = exam(robot)
    print(f"| {name} | {kg:.1f} kg | {top:.2f} m/s | {calm} of {of} | {off:.2f} m/s | {up} of 16 |", flush=True)
