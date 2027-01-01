# Balance bot simulation

Replace the previous simulation directory. Run these commands from its parent
directory in a Python 3.11 environment.

```bash
python -m pip install "numpy>=1.24,<2" "gymnasium>=0.29,<2" pybullet==3.2.7
python -m simulation.check
python -m simulation.visualize --episodes 3
```

The desktop GUI uses quarter-speed playback. Each episode starts at 3 degrees
and stops when a failure threshold or the 10 second time limit is reached.
A zero command brakes rotating wheels. It does not stabilize the body.
Use --headless without a display. Compare signed commands with the same starting pose.

```bash
python -m simulation.visualize --angle 0 --command 0.3
python -m simulation.visualize --angle 0 --command -0.3
```

For PPO, use the root project's requirements and train again with this model.
Then replay a trusted checkpoint.

```bash
python -m simulation.visualize --speed 1 --checkpoint training/checkpoints/robot_ppo/best_model.zip
```

## Model changes

The new URDF supersedes earlier 40 mm wheel and 0.76 kg model assumptions in
the notebook text and project docs. It has 50 mm wheel radius, 200 mm track,
1.31 kg total mass and a 1.15 kg fixed body with its center of mass about
135.4 mm above the axle. Motor collision cylinders were added. Four joints
are fixed. Only left_wheel_joint and right_wheel_joint receive torque.

The actuator approximation treats the URDF effort and velocity limits as
a 0.6 N m per-wheel torque cap and a 30 rad/s nominal no-load speed.
These need measurements. The latter is not a hard speed limiter.
The simulator estimates pitch and gyro Y directly from rigid-body state.
Randomization adds observation noise and varies friction and motor strength.
Actual IMU delay, bias and sensor fusion are outside this model.

The four raw signals in info["raw_state"] are pitch (rad), body gyro Y
(rad/s), mean relative encoder distance (m) and speed (m/s). The environment
returns normalized observations. One action in [-1,1] drives both wheels at
100 Hz. Positive pitch is forward. The simulator ends a trial when absolute
pitch exceeds 0.44 rad, roll exceeds 0.35 rad or encoder travel exceeds 1.5 m.
