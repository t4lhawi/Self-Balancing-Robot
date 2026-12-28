# System Architecture

**Project:** Self-Balancing-Robot-RL  
**Revision:** V1 — simulation-first prototype

## 1. Objective

Build a two-wheel robot that learns to balance using reinforcement learning (RL).
Train a Proximal Policy Optimization (PPO) agent on a computer, then deploy its
small neural-network actor to an Arduino Uno using C++ and PlatformIO.

The primary balancing controller is RL, not PID. A separate safety layer
disables the motors when conditions are unsafe; it does not compute balancing
commands. PID may later serve as an optional experimental baseline.

## 2. Overall architecture

![Training and deployment architecture](images/system_architecture.svg)

| Layer | Responsibility | Technology |
|---|---|---|
| Learning | Understand Q-learning, PPO and robot training | Python, Jupyter |
| Simulation | Model body, wheels, contact and motor torque | PyBullet, URDF, Gymnasium |
| Training | Learn and evaluate the policy on a computer | Stable-Baselines3, PyTorch |
| Deployment | Extract the actor and verify numerical equivalence | Python, NumPy, C++ |
| Firmware | Read sensors, infer action, drive motors and check safety | Arduino Uno, PlatformIO |
| Hardware | Physical robot, motor driver, sensing and power | CAD, KiCad, DC gearmotors |

Training is computationally expensive and takes place off-device. The Uno performs
only sensor processing, deterministic inference and actuation. It does not run
PyTorch, backpropagation, PPO updates or an online replay buffer.

## 3. Repository organization

The agreed target layout follows below. Paths marked by their purpose are
planned interfaces; not every file has been implemented.

```text
Self-Balancing-Robot-RL/
├── notebooks/
│   ├── 01_q_learning.ipynb
│   ├── 02_cartpole_ppo.ipynb
│   └── 03_robot_training.ipynb
├── simulation/
│   ├── __init__.py
│   ├── models/robot.urdf
│   ├── environments/
│   │   ├── __init__.py
│   │   └── balancing_env.py
│   ├── physics.py
│   └── visualize.py
├── training/
│   ├── train.py
│   ├── evaluate.py
│   ├── configs/ppo.yaml
│   ├── checkpoints/
│   └── logs/
├── deployment/
│   ├── export_policy.py
│   ├── verify_policy.py
│   └── quantize.py
├── firmware/
│   ├── platformio.ini
│   ├── include/
│   ├── src/
│   ├── lib/
│   └── test/
├── hardware/
│   ├── schematics/
│   ├── mechanical/
│   └── BOM.md
├── experiments/
│   ├── simulation/
│   └── real_robot/
├── docs/
│   ├── architecture.md
│   ├── mathematical_model.md
│   ├── policy_interface.md
│   └── images/
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

### Current prototype versus target

The simplified notebook package already contains
`simulation/robot_env.py`, `simulation/robot.urdf`,
`deployment/export_policy.py` and a minimal firmware inference benchmark.
Notebook 03 currently writes checkpoints to `artifacts/robot_ppo/`.
When refactoring to the target structure, update imports, URDF paths and checkpoint
paths together. Move shared training/evaluation logic into scripts rather than
maintaining two independent implementations.

Keep quantization optional: first verify float32 inference and measure actual
timing and memory on the Uno. A generated header must correspond to a specific
evaluated checkpoint, not a placeholder model.

## 4. Hardware architecture

![V1 mechanical CAD concept](images/robot-cad.png)

The V1 CAD and schematic packages define a preliminary configuration, not a
validated production design.

| Component | Proposed V1 choice | Responsibility |
|---|---|---|
| Microcontroller | Arduino Uno R3 | Control loop and actor inference |
| IMU | MPU6050 breakout compatible with Uno I/O | Pitch and angular velocity |
| Actuators | Two DC gearmotors with quadrature encoders | Wheel torque and feedback |
| Motor driver | TB6612FNG candidate module | Two H-bridges and standby |
| Wheels | 80 mm nominal diameter | Contact with ground |
| Chassis | Three-deck mechanical concept | Component attachment |
| Power | Protected, appropriately rated battery and regulator | Logic and motor supply |

Arduino logic and motor power share a common reference; motor supply does not
come from the Uno 5 V pin. The preliminary schematic uses regulated 7.5 V at
VIN, independent motor power cutoff, and a standby pull-down. Validate the
actual power budget, battery protection, voltages, motor stall current, motor
driver thermal/current ratings and I/O voltage compatibility before procurement
or energizing anything. Do not assume every MPU6050 breakout is 5 V compatible.
The module and connector pinout must match the schematic.

The V1 pin mapping is documented in
`hardware/schematics/pin_mapping.csv`; the CAD measurements template is
`hardware/mechanical/measurement_template.json`. The motor mounts, mass
distribution and electrical choices may change once the actual components are
selected.

## 5. Runtime control loop

![Embedded feedback loop](images/control_loop.svg)

Target schedule: 100 Hz (one update every 10 ms). This is a design target,
not a measured timing result. Each update:

1. Read timestamped IMU and encoder data.
2. Estimate pitch, pitch rate, relative wheel displacement and velocity.
3. Check readiness, sensor validity, timing and safety limits.
4. Run the deterministic actor using four raw SI-valued inputs.
5. Convert its signed continuous action to shared wheel commands.
6. Apply commands only if armed and safe; log measurements at a lower rate.

Read the IMU and encoder feedback without blocking the real-time loop
unnecessarily. Measure worst-case execution time including communication,
interrupts and inference. A missed deadline or stale sensor must not leave an
old motor command active indefinitely. See [policy interface](policy_interface.md).

## 6. Learning and experiment workflow

| Stage | Work | Acceptance gate |
|---|---|---|
| 01 | Tabular Q-learning on FrozenLake | Explain state, action, reward, exploration and Q update |
| 02 | PPO on CartPole | Train and evaluate on separate episodes |
| 03 | PPO on two-wheel PyBullet robot | Evaluate nominal and randomized dynamics; compare zero-action baseline |
| 04 | Refactor and reproduce | Seeded scripts, recorded config and held-out evaluation |
| 05 | Export actor | SB3, NumPy and native C++ parity |
| 06 | Hardware measurements | Update model parameters and test motor/encoder signs |
| 07 | Embedded integration | Verify timing, memory, safe shutdown and sensor behavior |
| 08 | Sim-to-real testing | Supported low-energy tests, then supervised free balancing |

For each policy save: code revision, dependency versions, config, random seeds,
checkpoint identifier, normalization constants, reward definition, evaluation
metrics and raw logs. Keep large generated artifacts out of Git unless
deliberately versioned using appropriate storage. Commit scripts and configs.

Suggested evaluation metrics: survival time, fraction of full episodes, pitch
RMS and peak, relative displacement, command effort, and failure reason.
Evaluate deterministic policies on fixed held-out seeds and report variability,
not only the best run. A completed smoke test is not evidence of a learned
balancing policy.

## 7. Safety and integration checkpoints

- Calibrate the IMU with motors disabled; verify axis and unit conventions.
- Verify encoder counting direction and resolution, and motor sign with the
  robot mechanically supported and wheels clear.
- Confirm the motor-off state at power-up, reset, loss of sensor data and fault.
- Verify the independent physical motor power cutoff before balancing tests.
- Keep the robot supported for initial closed-loop tests; restrict command
  authority and use conservative, experimentally validated limits.
- Stop tests if current, temperature, supply voltage, timing or behavior is
  abnormal. Investigate before rearming.
- Match simulator and physical motor behavior, particularly braking/coasting,
  speed-dependent torque, dead zone and latency.

## 8. Status

The existing assets establish the educational notebooks, a simulation
prototype, CAD concept, and a schematic design. The full training run,
physical component validation, Uno runtime measurements and successful
real-world balancing are not yet established.

Further reading: [mathematical model](mathematical_model.md) ·
[policy interface](policy_interface.md).

### References

- [PPO paper — Schulman et al.](https://arxiv.org/abs/1707.06347)
- [Gymnasium environment API](https://gymnasium.farama.org/api/env/)
- [Stable-Baselines3 PPO](https://stable-baselines3.readthedocs.io/en/master/modules/ppo.html)
- [Arduino Uno Rev3](https://docs.arduino.cc/hardware/uno-rev3/)
