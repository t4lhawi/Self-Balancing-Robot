# Self-Balancing Robot with Reinforcement Learning

Can a small neural network trained in simulation keep a two-wheeled robot upright on an Arduino Uno?

I'm building this project step by step to understand how the mechanics, controller, and embedded software work together. The plan is to model the robot, train a controller using Proximal Policy Optimization (PPO), and compare its behavior in simulation with measurements from the physical robot.

**Current status:** The repository contains the project structure, design notes, learning notebooks, and an Arduino firmware skeleton. The robot simulator, training pipeline, and policy exporter still need to be built. The robot training notebook depends on those missing modules, and the firmware references a generated header that is absent.

<p align="center">
  <img src="docs/images/robot-cad.png" alt="Preliminary CAD concept of the two-wheeled robot" width="560"/>
  <br/>
  <em>Preliminary design concept</em>
</p>

## First milestone

Start with the [mathematical model](docs/mathematical_model.md). Treat the body as an inverted pendulum and explore how a small initial lean affects its motion.

1. Define the positive directions for pitch, wheel rotation, and motor torque.
2. Simulate the robot with zero motor command from equal forward and backward leans.
3. Plot pitch and wheel displacement over time. Check that the two falls mirror each other under symmetric conditions.
4. Apply a short motor command and compare the direction of motion with the model's prediction.

The milestone is complete when I can explain the plots and reproduce them from the same initial conditions.

## Learning roadmap

| Stage | Question | Evidence to collect |
| --- | --- | --- |
| Mechanics and simulation | Does the simulated robot move as predicted? | Equations, parameter values, and free-fall plots |
| Feedback control | Can a classical controller recover from a lean? | A PID or LQR baseline with recovery plots |
| Reinforcement learning | How does PPO learn to balance? | CartPole experiments, then robot training curves |
| Evaluation | How does PPO compare with the baseline? | Matched trials measuring balance duration, pitch error, and wheel drift |
| Embedded inference | Can the Uno run the learned policy within a 10 ms control period? | Python and C++ output comparisons, memory use, and timing measurements |
| Physical testing | Where does the real robot differ from the simulation? | Sensor calibration, motor response, and matched trial logs |

## Repository guide

The folders below show where each part of the project will live. Several currently contain only placeholders.

| Directory | Purpose |
| --- | --- |
| [docs/](docs/) | Equations, design decisions, and diagrams |
| [notebooks/](notebooks/) | Learning exercises and exploratory experiments |
| [simulation/](simulation/) | Robot dynamics, PyBullet model, and Gymnasium environment |
| [policy/](policy/) | Shared input order, units, normalization, and action conventions |
| [training/](training/) | PPO training and controller evaluation |
| [deployment/](deployment/) | Actor export and Python-to-C++ verification |
| [firmware/](firmware/) | Arduino sensor processing, inference, motor control, and fault handling |
| [hardware/](hardware/) | Mechanical design and electrical schematics |
| [tests/](tests/) | Automated checks for individual components and their interfaces |
| [experiments/](experiments/) | Simulation results and physical measurements |

## Design notes and notebooks

The design notes describe the intended system. Some examples refer to files from an earlier implementation.

- [System architecture](docs/architecture.md) maps the path from simulation to the Arduino.
- [Policy interface](docs/policy_interface.md) defines how sensor readings become network inputs and how the output maps to a motor command.
- [CartPole PPO](notebooks/01_cartpole_ppo.ipynb) introduces reinforcement learning on a simpler balancing problem.
- [Robot training](notebooks/02_robot_training.ipynb) outlines the planned workflow for the two-wheeled robot.

## License

[MIT License](LICENSE)
