# System architecture

[Project overview](../README.md) / Architecture / [Mathematical model](mathematical_model.md) / [Policy interface](policy_interface.md)

**Design stage.** The notebooks, diagrams and firmware skeleton are available.
The simulation, training and export folders contain placeholders. The
[robot notebook](../notebooks/02_robot_training.ipynb) depends on modules
that still need to be written. The [firmware skeleton](../firmware/src/main.cpp)
has empty setup and loop functions and references a missing model header.

## Start with the falling robot

The first experiment needs only a model, an initial lean and a way to plot
motion. Use the [planar equations](mathematical_model.md) to predict which
way the body and axle will move. Repeat with the opposite lean. Record the
initial conditions and both trajectories under [simulation experiments](../experiments/simulation/).

Keep the physical state separate from the measurements a controller can
use. For example, the simulator can track the axle in world coordinates,
while a wheel encoder reports rotation relative to the chassis. Recording
both makes it possible to check the conversion before training.

## Planned system

![Proposed path from simulation through training to the physical robot](images/system_architecture.svg)

The computer will run experiments and train the controller. The Arduino
will use the trained actor to choose a motor command from sensor readings.
The diagram shows the intended destination. Each stage can be tested separately.

| Stage | What to build | How to check it |
|---|---|---|
| Dynamics | Model the body, wheels and motor response in [simulation](../simulation/) | Compare initial acceleration with the planar equations |
| Observations | Define units, signs and scaling in [policy](../policy/) | Reproduce the [worked input example](policy_interface.md#2-inputs) |
| Feedback | Try a PID or LQR controller | Plot recovery from the same positive and negative leans |
| Learning | Explore [CartPole](../notebooks/01_cartpole_ppo.ipynb), then train PPO in [training](../training/) | Compare PPO and the baseline on identical held-out trials |
| Export | Translate the actor into C++ in [deployment](../deployment/) | Compare Python and C++ outputs for the same inputs |
| Firmware | Connect sensor estimation, inference and driver control in [firmware](../firmware/) | Measure the complete cycle and test fault handling |

Save repeatable checks in [tests](../tests/). For every comparison, record
the model parameters, controller version, start angles, random seeds and
trial duration. Report falls alongside pitch error and wheel travel so that
a short failed trial cannot look better just because it ended early.

## Hardware concept

![Preliminary three-deck robot concept](images/robot-cad.png)

The [hardware folders](../hardware/) are reserved for future CAD and
schematics. The image is a design reference. Component choices and dimensions
still need to be checked against the physical build.

| Component | Proposed V1 choice | Responsibility |
|---|---|---|
| Microcontroller | Arduino Uno R3 | Control loop and actor inference |
| IMU | MPU6050 breakout compatible with Uno I/O | Pitch and angular velocity |
| Actuators | Two DC gearmotors with quadrature encoders | Wheel torque and feedback |
| Motor driver | TB6612FNG candidate module | Two H-bridges and standby |
| Wheels | 80 mm nominal diameter | Contact with ground |
| Chassis | Three-deck mechanical concept | Component attachment |
| Power | Protected, appropriately rated battery and regulator | Logic and motor supply |

Before selecting parts, document motor stall current, driver limits, power
requirements and sensor voltage compatibility. Record measured mass, wheel
radius and center of mass alongside the model assumptions.

## Planned control loop

![Embedded feedback loop](images/control_loop.svg)

The goal is one update every 10 ms (100 Hz). Timing remains unmeasured.

1. Read timestamped IMU and encoder data.
2. Estimate pitch, pitch rate, relative wheel displacement and velocity.
3. Check readiness, sensor validity, timing and safety limits.
4. Run the deterministic actor using four raw SI-valued inputs.
5. Convert its signed continuous action to shared wheel commands.
6. Apply commands only if armed and safe. Log measurements at a lower rate.

Read the IMU and encoder feedback without blocking the real-time loop
unnecessarily. Measure worst-case execution time including communication,
interrupts and inference. A missed deadline or stale sensor must not leave an
old motor command active indefinitely. See [policy interface](policy_interface.md).

## Before physical trials

Verify sensor signs, calibration, driver disable behavior and the independent
motor cutoff with the robot supported. Test stale readings and missed
deadlines. Record the results in [physical experiments](../experiments/real_robot/).
The [proposed fault states](policy_interface.md#7-safety-state-machine)
describe behavior that still needs implementation and testing.

### References

- [PPO paper — Schulman et al.](https://arxiv.org/abs/1707.06347)
- [Gymnasium environment API](https://gymnasium.farama.org/api/env/)
- [Stable-Baselines3 PPO](https://stable-baselines3.readthedocs.io/en/master/modules/ppo.html)
- [Arduino Uno Rev3](https://docs.arduino.cc/hardware/uno-rev3/)
