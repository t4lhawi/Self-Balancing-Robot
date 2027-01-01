<h4 align="center">

[English](README.md) | [Français](README.fr.md)

</h4>

---

<div align="center">

# Self-Balancing Robot with Reinforcement Learning

**From CartPole to Two-Wheel Balance Control on Arduino Uno**

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-F37626?logo=jupyter&logoColor=white)
![Stable-Baselines3](https://img.shields.io/badge/Stable--Baselines3-PPO-6042a6)
![Arduino](https://img.shields.io/badge/Arduino-Uno-00979D?logo=arduino&logoColor=white)
[![MIT](https://img.shields.io/badge/License-MIT-2ea44f)](LICENSE)

</div>

---

<div align="center">
  <img src="docs/images/robot-cad.png" width="560" alt="Preliminary CAD concept of the two-wheeled robot" />
  <br/>
  <em>Preliminary CAD concept of the two-wheeled robot</em>
</div>

---

## Table of Contents

- **[Overview](#overview)**
- **[CartPole Results](#cartpole-results)**
- **[Objectives](#objectives)**
- **[Robot Controller](#robot-controller)**
- **[Methodology](#methodology)**
- **[Project Structure](#project-structure)**
- **[Getting Started](#getting-started)**
- **[Limitations](#limitations)**
- **[Documentation](#documentation)**
- **[Author](#author)**
- **[License](#license)**

---

## Overview

When a two-wheeled robot leans forward, its wheels need to move under its center of mass. How far should they move, and when should they slow down? This project explores whether a small neural network trained in simulation can make those decisions on an **Arduino Uno**.

**Current status** · You can [train and evaluate PPO on CartPole](#getting-started) today. The robot has a mathematical model, a proposed controller and a firmware skeleton. The simulator, training pipeline and exporter are still pending.

## CartPole Results

[Notebook 01](notebooks/01_cartpole_ppo.ipynb) compares Proximal Policy Optimization (PPO) with random actions on `CartPole-v1`. Both policies start from the same 20 initial conditions. Each step earns one point, up to 500 per episode.

<div align="center">

| Policy | Mean steps | Standard deviation | Episodes reaching 500 |
|---|---:|---:|---:|
| Random | 25.15 | 13.05 | 0/20 |
| **PPO** | **500** | **0** | **20/20** |

</div>

One CPU run with seed 42 completed 50,176 training steps for a requested budget of 50,000. Evaluation used seeds 1000–1019 and deterministic PPO actions.

CartPole offers two actions, left and right. The proposed robot controller must also choose the strength of each correction. Balance duration on the robot remains unmeasured.

## Objectives

- Verify the dynamics of an inverted pendulum on two wheels.
- Compare PPO with a PID or LQR controller using identical starting conditions.
- Measure whether the Uno can read the sensors, run the network and update the motors within **10 ms**.

## Robot Controller

The proposed controller uses four measurements. The wheel encoders measure rotation relative to the body, so the simulator must reproduce what the encoders would report.

| Source | Inputs in network order | Units |
|---|---|---|
| Inertial measurement unit (IMU) | Pitch, angular velocity about the body Y axis | rad, rad/s |
| Wheel encoders | Mean relative wheel displacement, mean relative wheel speed | m, m/s |

<div align="center">
  <img src="docs/images/policy_network.svg" width="900" alt="Four scaled inputs feed two eight-unit layers and one clipped motor command" />
</div>

The proposed actor has **121 parameters**. Its output ranges from `−1` to `+1` and drives both wheels together. The sign selects the direction and the magnitude sets the PWM duty cycle. This first design leaves steering for later.

## Methodology

**First experiment** · Start with the [planar equations](docs/mathematical_model.md). Define positive pitch, wheel rotation and torque. Release the simulated robot from equal and opposite leans with zero motor command. Plot pitch and axle displacement over time. Under symmetric conditions the traces should mirror each other. Then apply a short motor pulse and check the direction of motion.

| Next stage | Evidence to collect |
|---|---|
| Feedback control | Recovery plots for PID or LQR |
| PPO training | Learning curves and repeatable evaluation trials |
| Controller comparison | Time upright, pitch error and wheel drift under matched disturbances |
| Embedded inference | Python and C++ prediction differences, flash, SRAM and worst observed loop time |
| Physical trials | Sensor calibration, motor response and trajectories paired with simulated runs |

## Project Structure

```text
Self-Balancing-Robot/
├── docs/               Design notes and diagrams
├── notebooks/          CartPole exercise and robot training outline
├── simulation/         Dynamics and Gymnasium environment (planned)
├── policy/             Shared conventions (planned)
├── training/           Robot training and evaluation (planned)
├── deployment/         C++ export (planned)
├── firmware/           PlatformIO configuration and Arduino skeleton
├── hardware/           CAD and wiring diagrams (planned)
├── tests/              Automated checks (planned)
├── experiments/        Simulation and hardware logs (planned)
├── requirements.txt    Python dependencies
├── README.md           English
└── README.fr.md        French
```

## Getting Started

For the CartPole exercise you need Git and Python with pip. You can run it on a CPU without robot hardware.

```bash
git clone https://github.com/t4lhawi/Self-Balancing-Robot.git
cd Self-Balancing-Robot
python -m venv .venv
```

**Windows (PowerShell)**

```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
source .venv/bin/activate
```

Install the CartPole dependencies and open the notebook.

```bash
python -m pip install numpy matplotlib jupyter gymnasium torch stable-baselines3
python -m jupyter lab notebooks/01_cartpole_ppo.ipynb
```

Choose **Run → Run All Cells**. The notebook plots training rewards, prints the evaluation table values and graphs the pole angle for a separate episode. To try a different learning rate, change `learning_rate` and rerun with the same seeds.

The full [requirements.txt](requirements.txt) also includes PyBullet and PyYAML for the planned simulation workflow.

## Limitations

- [Notebook 02](notebooks/02_robot_training.ipynb) outlines robot training and depends on modules that still need to be built.
- The [Arduino sketch](firmware/src/main.cpp) has empty `setup()` and `loop()` functions. It cannot compile until the exporter generates `firmware/include/model_weights.h`. Motor control and fault handling are still pending.

## Documentation

| Design note | What it covers |
|---|---|
| [Mathematical model](docs/mathematical_model.md) | Coordinates, equations and checks for the first experiment |
| [System architecture](docs/architecture.md) | Simulation, deployment and checks before physical trials |
| [Policy interface](docs/policy_interface.md) | Input scaling, motor commands and the Uno memory budget |

## Author

**Mohamed Talhaoui** · [@t4lhawi](https://github.com/t4lhawi)

## License

[MIT License](LICENSE)
