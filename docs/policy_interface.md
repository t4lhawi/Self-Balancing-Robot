# Policy Interface

**Revision:** V1 — simulation-to-Arduino contract

## 1. Purpose

This document defines the exact interface between the Python environment,
trained PPO actor and C++ firmware. Keep it versioned with each policy export.
Changing input order, signs, units, scales, timing, output interpretation or
network topology requires a compatibility review, parity tests, and possibly
retraining.

## 2. Inputs

The firmware actor receives a four-element float array in this exact order.

| Index | Quantity | Unit | Scale | Positive direction |
|---:|---|---|---:|---|
| 0 | Body pitch | rad | 0.35 | Forward lean |
| 1 | Body-local Y angular velocity | rad/s | 4.0 | Increasing forward lean in planar motion |
| 2 | Mean relative wheel displacement | m | 0.5 | Positive wheel rotation |
| 3 | Mean relative wheel velocity | m/s | 1.0 | Positive wheel rotation rate |

Inputs 2 and 3 come from signed relative joint/encoder rotation times wheel
radius, not ground-truth world position or chassis translational velocity.

Preprocessing is element-wise:

$$
s_i=\operatorname{clip}(s_{raw,i}/c_i,-10,10).
$$

The simulation environment normalizes before passing observations to SB3.
The generated C++ function normalizes raw sensor-derived values internally.
**Never normalize twice.** Reject non-finite sensor values before actuation.

Example: raw [0.07, -0.4, 0.10, 0.20] becomes approximately
[0.20, -0.10, 0.20, 0.20].

## 3. Actor network

![Policy network](images/policy_network.svg)

The current notebook proposes a compact MLP actor with 4 inputs, hidden layers
of 8 and 8 neurons, and 1 linear output. During training, PPO learns both an
actor and a critic. Only the deterministic actor is needed on the Arduino.

$$
h_1=\tanh(W_1s+b_1),\qquad
h_2=\tanh(W_2h_1+b_2),
$$

$$
u=\operatorname{clip}(W_3h_2+b_3,-1,1).
$$

The current SB3 PPO policy uses an unsquashed continuous action distribution.
Deterministic inference uses the action mean with clipping. **The output is
linear followed by clipping, not tanh.** Do not export the critic or sample
the training distribution on the microcontroller.

| Layer | Weight shape | Bias shape | Parameters |
|---|---|---|---:|
| Hidden 1 | 8 × 4 | 8 | 40 |
| Hidden 2 | 8 × 8 | 8 | 72 |
| Output | 1 × 8 | 1 | 9 |
| **Total** | | | **121** |

### Uno resource budget

| Item | Size or count |
|---|---:|
| Actor float32 parameters | 484 bytes |
| Normalization scales | 16 bytes |
| Input/hidden temporary arrays | 80 bytes |
| Dense-layer multiplications per inference | 104 |
| Hidden tanh evaluations | 16 |

The exporter uses AVR PROGMEM for weights and scales. The Uno has limited
SRAM; the figures above exclude stack, IMU/encoder code, libraries, serial
buffers and runtime overhead. Measure actual compiled flash and SRAM and
worst-case inference latency. The 10 ms control period is a target, not a
demonstrated performance result. Use float32 first; quantize only if required,
and compare accuracy and closed-loop performance after any change.

## 4. Action

Return value is one signed scalar u in [-1, 1]. Both wheels receive the same
forward/backward balancing command in V1. Physical wiring may require
different polarity per motor; configure signs after testing.

A candidate hardware mapping is direction = sign(u) and PWM magnitude =
round(255 × abs(u)), with zero/safe handling defined and tested for the actual
driver. This is a voltage-duty command, not a direct torque request. Match
PWM frequency, voltage, dead zone, motor speed response and braking mode
to the simulator. Apply any safety caps consistently during training and
evaluation before deployment.

The actor does not have steering inputs. Independent differential steering
would require a revised controller or interface.

## 5. Python and C++ contract

Simulation / Stable-Baselines3:

```python
obs, info = env.reset()
action, _ = model.predict(obs, deterministic=True)
obs, reward, terminated, truncated, info = env.step(action)
```

The current exporter generates `firmware/include/model_weights.h` from
`artifacts/robot_ppo/best_model.zip`. The agreed future layout places
training outputs under `training/checkpoints/` and should update the
exporter when paths are migrated.

Firmware signature:

```cpp
#include "model_weights.h"

float raw[4] = {pitch_rad, gyro_y_rad_s,
                encoder_position_m, encoder_velocity_m_s};
float action = rl::predict(raw);
```

This is an integration snippet, not a complete firmware program. Values above
must be produced by calibrated sensing. The generated predictor returns NAN
for non-finite raw values. Validate both raw inputs and output in the caller.

The planned separation in firmware is:

- IMU and attitude estimation
- encoder counting and velocity estimation
- generated policy inference
- motor driver abstraction
- safety state machine and deadline monitoring
- real-time loop and optional low-rate telemetry

## 6. Hardware pin contract

This mapping follows the V1 schematic. Verify the selected breakout modules
and motor polarities before use.

| Arduino Uno | Signal |
|---|---|
| A4, A5 | IMU I²C SDA, SCL |
| D2, D11 | Left encoder A, B |
| D3, D12 | Right encoder A, B |
| D4 | Driver STBY (active high) |
| D5, D7, D8 | Left PWM, IN1, IN2 |
| D6, D9, D10 | Right PWM, IN1, IN2 |

Encoder A uses external interrupts; actual decoding rate must match the
counts-per-revolution calibration. Read counts atomically on AVR. Preserve
timer configuration needed for scheduling and PWM; confirm the selected
PlatformIO libraries do not conflict.

## 7. Safety state machine

| State | Behavior |
|---|---|
| DISARMED | Motor driver disabled, default on reset |
| CALIBRATING | Check sensors; motors disabled |
| ARMED | Only after explicit arm request and readiness checks |
| FAULT | Disable driver immediately; latch fault until deliberate reset/rearm |

Fault conditions include stale/invalid measurements, non-finite actor output,
unsafe pitch/roll, displacement or other validated envelope violation,
deadline failure and power/driver fault where monitored. Use a hardware
motor power cutoff independently of software. Define and test conservative
real-world limits based on the final build; the simulation thresholds alone
are not sufficient. The driver enable and zero-action semantics must be
tested separately. Do not automatically rearm after a fall.

## 8. Training configuration and export workflow

Current notebook 03 defaults to a smoke-test mode. A full run uses the
non-smoke configuration (1,000,000 training steps initially) and evaluation
before export. Initial parameters include gamma 0.995, GAE lambda 0.95,
learning rate 0.0003, n_steps 1024, batch size 64, 10 epochs, clip range 0.2,
actor [8,8], critic [32,32]. These are starting hyperparameters, not tuned
or validated final values.

From the root of the current prototype, with Python dependencies installed:

```bash
python deployment/export_policy.py
```

The exporter requires the evaluated checkpoint at its expected path. It
compares deterministic SB3 outputs against a NumPy reimplementation and
compiles a native C++ predictor check when a suitable compiler is available.

| Verification | Current exporter tolerance |
|---|---|
| NumPy vs SB3 | rtol 1e-5, atol 2e-6 |
| Native C++ vs SB3 | rtol 1e-5, atol 5e-6 |
| Samples | 128 seeded raw input vectors |

In addition, test zeros, sign changes, saturation boundaries, non-finite
inputs and representative logged trajectories. A parity test confirms
numerical implementation equivalence, not controller stability or deadline
compliance.

For every release, record checkpoint hash, code revision, training
configuration, actor topology, observation scales, coordinate conventions,
motor mapping, control period, parity results and evaluation metrics.

## 9. Embedded verification

After export, build the PlatformIO Uno project:

```bash
cd firmware
pio run
```

Inspect reported flash/SRAM usage. The existing minimal firmware is an
inference benchmark, not an integrated motor controller. Measure inference
time and then full-loop timing on the actual Uno. Verify repeated resets,
driver-off conditions, encoder signs and IMU calibration with the robot
supported and motor power managed safely. Only proceed to supervised
balancing when the gates in [architecture.md](architecture.md) are satisfied.

No final PPO checkpoint, measured Uno runtime or successful physical
balancing is claimed by this document.

### References

- [Stable-Baselines3 PPO](https://stable-baselines3.readthedocs.io/en/master/modules/ppo.html)
- [Arduino Uno Rev3](https://docs.arduino.cc/hardware/uno-rev3/)
- [PlatformIO documentation](https://docs.platformio.org/)
