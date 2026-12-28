# Self-Balancing Robot Using Reinforcement Learning

A two-wheeled self-balancing robot designed to learn how to maintain its
equilibrium through **Reinforcement Learning (RL)**. The project explores
training a Proximal Policy Optimization (PPO) agent in a physics simulator
and deploying its learned policy on an Arduino Uno using embedded C++.

**Status:** In development — simulation-first prototype.

<p align="center">
  <img src="docs/images/robot-cad.png" alt="V1 CAD concept of the two-wheeled self-balancing robot" width="650"/>
</p>

## Overview

The robot is modeled as an inverted pendulum on two independently driven
wheels. Its objective is to remain upright by adjusting the wheel motion
in response to its orientation and encoder measurements.

Rather than implementing a conventional PID balancing controller, this
project investigates whether a compact RL policy can learn the balancing
behavior in simulation and run within the computational constraints of an
Arduino Uno.

The main objectives are to:

- Understand reinforcement learning, from tabular Q-learning to PPO.
- Develop a physics-based simulation of the robot.
- Train and evaluate a continuous-action balancing policy.
- Transfer the learned neural network to an embedded microcontroller.
- Investigate the simulation-to-reality gap through physical experiments.

## System Architecture

![System architecture](docs/images/system_architecture.svg)

Training takes place on a computer using Python, PyBullet and
Stable-Baselines3. After evaluation, the trained actor network is exported
to C++ for deterministic inference on the Arduino Uno.

The microcontroller reads the IMU and wheel encoders, estimates the robot's
state, executes the policy and sends the resulting command to both motors.
An independent safety layer disables actuation when unsafe conditions are
detected. PPO training is not performed on the Arduino.

## Reinforcement Learning Approach

| Element | Description |
|---|---|
| Algorithm | Proximal Policy Optimization (PPO) |
| Environment | Custom Gymnasium environment with PyBullet physics |
| Observation | Pitch, pitch rate, relative wheel displacement and wheel velocity |
| Action | One continuous signed command in [-1, 1], shared by both wheels |
| Reward | Upright balance, low drift, low velocity and smooth actuation |
| Actor | Compact fully connected neural network (4 → 8 → 8 → 1) |
| Deployment | Float32 C++ inference, with weights stored in flash |
| Control frequency | 100 Hz design target (10 ms period) |

![PPO actor network](docs/images/policy_network.svg)

The analytical model, observation conventions and reward function are
described in the [mathematical model](docs/mathematical_model.md).
The [policy interface](docs/policy_interface.md) specifies the exact
simulation-to-firmware contract.

The 121-parameter actor is intentionally small to accommodate the Uno's
limited resources. Timing, memory usage and real-world stability still
require measurement and validation.

## Hardware

| Component | Proposed configuration |
|---|---|
| Microcontroller | Arduino Uno R3 |
| IMU | MPU6050 breakout (verified Uno-compatible module required) |
| Motors | Two DC gearmotors with quadrature encoders |
| Motor driver | TB6612FNG candidate, subject to motor-current compatibility |
| Wheels | Two 80 mm diameter wheels |
| Chassis | Custom three-deck CAD design |
| Power supply | Protected battery, suitable voltage regulation and motor cutoff |

The mechanical design and wiring schematic are preliminary. Component
selection, electrical ratings, mounting dimensions and physical parameters
must be confirmed before assembly.

- [Mechanical design](hardware/mechanical/)
- [Electrical schematics](hardware/schematics/)
- [Bill of materials](hardware/BOM.md)

## Technologies

| Area | Tools |
|---|---|
| Reinforcement learning | Python, PyTorch, Stable-Baselines3 |
| Simulation | PyBullet, Gymnasium, URDF |
| Analysis and visualization | NumPy, Matplotlib, Jupyter |
| Embedded development | C++, Arduino, PlatformIO |
| Hardware design | CAD, KiCad |
| Version control | Git, GitHub |

## Repository Structure

The target repository is organized as follows. Some directories and
standalone scripts are planned as the prototype evolves.

```text
Self-Balancing-Robot-RL/
├── notebooks/
│   ├── 01_q_learning.ipynb
│   ├── 02_cartpole_ppo.ipynb
│   └── 03_robot_training.ipynb
├── simulation/
│   ├── models/
│   ├── environments/
│   ├── physics.py
│   └── visualize.py
├── training/
│   ├── train.py
│   ├── evaluate.py
│   ├── configs/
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

## Getting Started

### 1. Set up the Python environment

From the repository root, using Python 3.11:

```bash
python -m venv .venv
```

Activate the environment on macOS/Linux:

```bash
source .venv/bin/activate
```

Or on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies and launch Jupyter:

```bash
python -m pip install -r requirements.txt
jupyter notebook
```

Alternatively, open the notebooks in VS Code and select the virtual
environment as the Python kernel.

### 2. Run the learning notebooks

| Notebook | Objective |
|---|---|
| [01 — Q-learning](notebooks/01_q_learning.ipynb) | Implement tabular Q-learning on FrozenLake. |
| [02 — CartPole PPO](notebooks/02_cartpole_ppo.ipynb) | Learn PPO and evaluate an inverted-pendulum balancing agent. |
| [03 — Robot Training](notebooks/03_robot_training.ipynb) | Validate the two-wheel simulator, train PPO and evaluate the learned policy. |

Run the notebooks in order. Notebook 03 defaults to a short smoke test
for checking the training pipeline. Set `SMOKE_TEST = False` for the
full training configuration and evaluate the checkpoint before deployment.

### 3. Export the trained policy

After a successful training run and evaluation:

```bash
python deployment/export_policy.py
```

In the current notebook prototype, the exporter reads
`artifacts/robot_ppo/best_model.zip` and generates
`firmware/include/model_weights.h`. The target training folder will
require a corresponding checkpoint-path update.

The exporter checks agreement between Stable-Baselines3 and NumPy and
supports native C++ parity testing when a C++ compiler is installed.

### 4. Build the embedded firmware

Install PlatformIO, then run:

```bash
cd firmware
pio run
```

The initial firmware is an inference benchmark, not a complete motor
controller. Verify memory usage, inference latency and sensor integration
on the Uno before attempting closed-loop tests. Calibrate the actual
hardware, adapt the simulation parameters and validate the independent
motor cutoff with the robot mechanically supported.

## Evaluation

The following metrics will be used to evaluate the policy in simulation
and on the physical robot:

- Balancing duration and episode success rate.
- Root-mean-square and peak pitch error.
- Wheel displacement and control effort.
- Robustness to parameter variation and disturbances.
- Embedded inference latency and full-loop execution time.

No final training results or successful physical balancing measurements
are claimed yet. Results, plots and experiment configurations will be
added as they become available.

## Roadmap

- [x] Define project architecture and learning objectives.
- [x] Prepare Q-learning, CartPole PPO and robot training notebooks.
- [x] Prepare preliminary URDF and simulation environment.
- [x] Create V1 mechanical CAD and electrical schematic.
- [x] Document mathematical model and policy interface.
- [ ] Validate the simulation and train the full PPO policy.
- [ ] Select hardware and measure physical parameters.
- [ ] Verify policy export and inference on the Arduino Uno.
- [ ] Implement sensor processing, motor control and safety logic.
- [ ] Evaluate sim-to-real performance on the physical robot.

## Documentation

- [System architecture](docs/architecture.md)
- [Mathematical model](docs/mathematical_model.md)
- [Policy interface](docs/policy_interface.md)

## References

- Schulman et al., [Proximal Policy Optimization Algorithms](https://arxiv.org/abs/1707.06347), 2017.
- [Stable-Baselines3 — PPO](https://stable-baselines3.readthedocs.io/en/master/modules/ppo.html)
- [Gymnasium](https://gymnasium.farama.org/)
- [PyBullet](https://github.com/bulletphysics/bullet3)
- [Arduino Uno Rev3](https://docs.arduino.cc/hardware/uno-rev3/)
- [PlatformIO](https://docs.platformio.org/)

## License

See the repository's `LICENSE` file once selected and added.
