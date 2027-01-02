"""The policy and the seventeen robots it walks: everything play.py and exam.py share.

`Policy` is the part to take along: what the robot feels goes in, where its
twelve joints are to go comes out, fifty times a second. All its numbers are in
robots/<robot>/policy.yaml.
"""
from pathlib import Path

import mujoco
import numpy as np
import onnxruntime
import yaml

HERE = Path(__file__).resolve().parent
ROBOTS = sorted(p.name for p in (HERE / "robots").iterdir() if p.is_dir())
NET = onnxruntime.InferenceSession(str(HERE / "policy.onnx"), providers=["CPUExecutionProvider"])


class Policy:
    def __init__(self, robot):
        self.it = yaml.safe_load((HERE / "robots" / robot / "policy.yaml").read_text())
        self.pace = self.it["speed_scale"]
        self.low, self.high = np.transpose([self.it["command"][k] for k in ("ahead", "left", "turn")])
        self.reset()

    def reset(self):
        self.last = np.zeros(12)  # its own last answer
        self.told = np.zeros(3)   # the order, as far as it has got through
        self.beat = 0.0           # where the metronome is, from 0 to 1

    def order(self, ahead, left, turn):
        """An order in the measure of Unitree's Go2, as m/s and rad/s of this robot: big ones walk faster and turn slower."""
        return np.array([ahead * self.pace, left * self.pace, turn / self.pace])

    def __call__(self, rot, ang_vel, joint_pos, joint_vel, command):
        """rot: the axes of the trunk as the columns of a 3 x 3, in the world. ang_vel: rad/s about those axes, what a
        gyro says. joint_pos, joint_vel: of the twelve joints, counted as in robot.xml. command: m/s ahead, m/s left, rad/s."""
        it, step = self.it, self.it["command"]["change"]
        want = np.clip(np.array(command) * [1 / self.pace, 1 / self.pace, self.pace], self.low, self.high)
        self.told += np.clip(want - self.told, -step, step)
        going = np.linalg.norm(self.told) > it["phase"]["from"]
        at = 2 * np.pi * self.beat
        feels = {
            "base_ang_vel": ang_vel, "projected_gravity": -rot[2], "velocity_command": self.told,
            "joint_pos": joint_pos, "joint_vel": joint_vel, "last_action": self.last,
            "phase": [np.sin(at), np.cos(at)] if going else [0, 0],
        }
        obs = np.concatenate([np.multiply(feels[h["name"]], h["scale"]) for h in it["observations"]]).astype(np.float32)
        out = NET.run(["actions"], {"obs": obs[None]})[0][0]
        self.last = np.clip(out, -it["actions"]["clip"], it["actions"]["clip"])
        self.beat = (self.beat + it["phase"]["hz"] / it["rate"]) % 1 if going else 0.0
        return it["actions"]["scale"] * self.last


class Dog:
    """One of the robots in MuJoCo, with the policy at its motors."""

    def __init__(self, robot):
        self.policy = Policy(robot)
        self.name = self.policy.it["robot"]
        self.model = mujoco.MjModel.from_xml_path(str(HERE / "robots" / robot / "robot.xml"))
        self.data = mujoco.MjData(self.model)
        motors = [j["name"] for j in self.policy.it["joints"]]
        self.q = [self.model.joint(m).qposadr[0] for m in motors]
        self.v = [self.model.joint(m).dofadr[0] for m in motors]
        self.u = [self.model.actuator(m).id for m in motors]
        self.steps = round(1 / self.policy.it["rate"] / self.model.opt.timestep)
        self.kg = self.model.body_subtreemass[1]

    def reset(self):
        mujoco.mj_resetData(self.model, self.data)
        self.policy.reset()

    @property
    def rot(self):
        """The axes of the trunk, out of the state itself."""
        rot = np.zeros(9)
        mujoco.mju_quat2Mat(rot, self.data.qpos[3:7])
        return rot.reshape(3, 3)

    @property
    def fell(self):
        return self.rot[2, 2] < 0.5

    @property
    def does(self):
        """m/s ahead, m/s left, rad/s about the vertical, seen from the trunk."""
        rot = self.rot
        go = rot.T @ self.data.qvel[:3]
        return np.array([go[0], go[1], (rot @ self.data.qvel[3:6])[2]])

    def shove(self, speed, yaw):
        """The whole robot suddenly moves so much faster, m/s, that way as it sees it."""
        rot = self.rot
        way = np.arctan2(rot[1, 0], rot[0, 0]) + yaw
        self.data.qvel[:2] += speed * np.array([np.cos(way), np.sin(way)])

    def tick(self, command):
        """One answer of the network and the 20 ms after it."""
        d = self.data
        d.ctrl[self.u] = self.policy(self.rot, d.qvel[3:6], d.qpos[self.q], d.qvel[self.v], command)
        for _ in range(self.steps):
            mujoco.mj_step(self.model, d)
