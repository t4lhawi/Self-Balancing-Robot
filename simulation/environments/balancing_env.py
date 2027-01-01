"""Gymnasium environment for the seven-link balance_bot URDF."""
from pathlib import Path

import gymnasium as gym
from gymnasium import spaces
import numpy as np
import pybullet as p

from simulation.physics import (
    DT, GRAVITY, MAX_STEPS, SCALES, SUBSTEPS, WHEEL_RADIUS,
    motor_torque, normalize_observation,
)

URDF = Path(__file__).resolve().parents[1] / "models" / "robot.urdf"
WHEELS = ("left_wheel_joint", "right_wheel_joint")


class BalancingEnv(gym.Env):
    """One signed motor command drives both wheels. Positive pitch leans forward."""

    metadata = {"render_modes": ["human"], "render_fps": round(1 / DT)}

    def __init__(self, render_mode=None, randomize=False):
        super().__init__()
        if render_mode not in (None, "human"):
            raise ValueError("Use None for training or 'human' for the GUI")
        self.render_mode = render_mode
        self.randomize = randomize
        self.observation_space = spaces.Box(-10., 10., (4,), dtype=np.float32)
        self.action_space = spaces.Box(-1., 1., (1,), dtype=np.float32)
        self.client = p.connect(p.GUI if render_mode == "human" else p.DIRECT)
        if self.client < 0:
            raise RuntimeError("Cannot connect to PyBullet")

    def _call(self, fn, *args, **kwargs):
        return fn(*args, physicsClientId=self.client, **kwargs)

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        self._call(p.resetSimulation)
        self._call(p.setGravity, 0, 0, -GRAVITY)
        self._call(p.setTimeStep, DT / SUBSTEPS)
        plane = self._call(p.createCollisionShape, p.GEOM_PLANE)
        ground = self._call(p.createMultiBody, baseMass=0, baseCollisionShapeIndex=plane)
        if self.render_mode == "human":
            self._call(p.resetDebugVisualizerCamera, 0.85, 35, -19, [0, 0, 0.14])
            self._call(p.configureDebugVisualizer, p.COV_ENABLE_GUI, 0)
            for i in range(-10, 11):
                for a, b in [([i*.1,-1,.001],[i*.1,1,.001]), ([-1,i*.1,.001],[1,i*.1,.001])]:
                    self._call(p.addUserDebugLine, a, b, [.55,.60,.65])

        angle = float((options or {}).get("angle", self.np_random.uniform(-.08, .08)))
        q = p.getQuaternionFromEuler([0, angle, 0])
        self.robot = self._call(p.loadURDF, str(URDF), [0, 0, WHEEL_RADIUS], q,
                                flags=p.URDF_USE_INERTIA_FROM_FILE)
        # Four fixed joints also appear in the URDF. Only actuate the two wheels.
        ids = {}
        for i in range(self._call(p.getNumJoints, self.robot)):
            info = self._call(p.getJointInfo, self.robot, i)
            if info[2] == p.JOINT_REVOLUTE:
                ids[info[1].decode()] = i
        if not all(name in ids for name in WHEELS):
            raise ValueError(f"Missing revolute wheel joints. Found {list(ids)}")
        self.joints = [ids[name] for name in WHEELS]
        friction = float(self.np_random.uniform(.55, 1.05)) if self.randomize else .85
        self.motor_scale = float(self.np_random.uniform(.8, 1.2)) if self.randomize else 1.
        self._call(p.changeDynamics, ground, -1, lateralFriction=friction)
        for j in self.joints:
            self._call(p.changeDynamics, self.robot, j, lateralFriction=friction, rollingFriction=.001)
            self._call(p.setJointMotorControl2, self.robot, j, p.VELOCITY_CONTROL, force=0)
        self.steps = 0
        self.previous = 0.
        raw, _ = self._raw()
        return self._obs(raw), {"raw_state": raw}

    def _raw(self):
        _, q = self._call(p.getBasePositionAndOrientation, self.robot)
        roll, pitch, _ = p.getEulerFromQuaternion(q)
        _, omega = self._call(p.getBaseVelocity, self.robot)
        rotation = np.asarray(p.getMatrixFromQuaternion(q)).reshape(3, 3)
        gyro_y = np.dot(omega, rotation[:, 1])
        left, right = self._call(p.getJointStates, self.robot, self.joints)
        # Joint readings are relative to the chassis, like signed encoder counts.
        distance = WHEEL_RADIUS * (left[0] + right[0]) / 2
        speed = WHEEL_RADIUS * (left[1] + right[1]) / 2
        return np.array([pitch, gyro_y, distance, speed], dtype=np.float32), roll

    def _obs(self, raw):
        if self.randomize:
            raw = raw + self.np_random.normal(0, [.003, .025, .001, .02])
        return normalize_observation(raw)

    def step(self, action):
        values = np.asarray(action)
        if values.size != 1 or not np.isfinite(values).all():
            raise ValueError("Expected one finite wheel command")
        u = float(np.clip(values.item(), -1., 1.))
        for _ in range(SUBSTEPS):
            wheels = self._call(p.getJointStates, self.robot, self.joints)
            for j, state in zip(self.joints, wheels):
                torque = motor_torque(u, state[1], self.motor_scale)
                self._call(p.setJointMotorControl2, self.robot, j, p.TORQUE_CONTROL, force=torque)
            self._call(p.stepSimulation)
        self.steps += 1
        raw, roll = self._raw()
        info = {"raw_state": raw, "action": u, "roll": roll}
        truncated = self.steps >= MAX_STEPS
        if not np.all(np.isfinite(raw)) or not np.isfinite(roll):
            info["reason"] = "invalid_state"
            return np.zeros(4, dtype=np.float32), -100., True, truncated, info
        failed = abs(raw[0]) > .44 or abs(roll) > .35 or abs(raw[2]) > 1.5
        pitch, rate, distance, speed = raw / SCALES
        cost = (1.5*pitch**2 + .12*rate**2 + .15*distance**2 + .08*speed**2
                + .02*u**2 + .02*(u-self.previous)**2)
        self.previous = u
        reward = 1. - cost - (20. if failed else 0.)
        return self._obs(raw), float(reward), bool(failed), truncated, info

    def close(self):
        if self.client is not None:
            if p.isConnected(self.client):
                p.disconnect(self.client)
            self.client = None
