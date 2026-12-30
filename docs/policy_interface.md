# Policy Interface

[Project overview](../README.md) / [Architecture](architecture.md) / [Mathematical model](mathematical_model.md) / Policy interface

**Proposed interface.** The policy, exporter and embedded predictor still
need to be built. This document describes the values they should exchange
and gives examples to test as each part is implemented.

## 1. Purpose

A controller trained on a forward lean of 0.07 radians should see the same
input when a physical sensor reports that lean. Agree on signs, units,
order and scaling before training. Record the convention with each model
and repeat the comparison whenever it changes.

## 2. Inputs

The planned firmware actor takes a four-element float array in this exact order.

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

Normalize exactly once on each path. In Python, the environment should
scale the inputs before calling Stable-Baselines3 (SB3). In C++, the
predictor should accept raw readings and scale them internally.

### Worked example

| Quantity | Raw value | Calculation | Network input |
|---|---:|---:|---:|
| Pitch | 0.07 rad | 0.07 / 0.35 | 0.20 |
| Angular velocity | -0.4 rad/s | -0.4 / 4 | -0.10 |
| Encoder displacement | 0.10 m | 0.10 / 0.5 | 0.20 |
| Encoder velocity | 0.20 m/s | 0.20 / 1 | 0.20 |

The body leans forward but is rotating back toward upright. The wheels
are still turning forward relative to the body. Use this example as a
first test of input order and signs before comparing network outputs.

## 3. Actor network

![Policy network](images/policy_network.svg)

The proposed design uses a compact MLP actor with 4 inputs, hidden layers
of 8 and 8 neurons, and 1 linear output. During training, PPO learns both an
actor and a critic. Only the deterministic actor is needed on the Arduino.

$$
h_1=\tanh(W_1s+b_1),\qquad
h_2=\tanh(W_2h_1+b_2),
$$

$$
u=\operatorname{clip}(W_3h_2+b_3,-1,1).
$$

This design assumes an unsquashed continuous action distribution.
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

Plan to store weights and scales in AVR PROGMEM. These estimates exclude stack, IMU/encoder code, libraries, serial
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

These examples illustrate the intended calls. They depend on a future environment, trained model and generated header.

### Python simulation

```python
obs, info = env.reset()
action, _ = model.predict(obs, deterministic=True)
obs, reward, terminated, truncated, info = env.step(action)
```

### C++ prediction

The future exporter should generate `firmware/include/model_weights.h`
from an evaluated checkpoint. The current firmware skeleton references
this header, so it cannot build on its own yet.

```cpp
#include "model_weights.h"

float raw[4] = {pitch_rad, gyro_y_rad_s,
                encoder_position_m, encoder_velocity_m_s};
float action = rl::predict(raw);
```

Reject invalid readings before inference and check the output before
actuation. Include invalid inputs in tests of the fault handler.

The planned separation in firmware is:

- IMU and attitude estimation
- encoder counting and velocity estimation
- generated policy inference
- motor driver abstraction
- safety state machine and deadline monitoring
- real-time loop and optional low-rate telemetry

## 6. Tentative pin assignment

This is a planning example. No wiring schematic is currently included.
Review the mapping against the actual components before use.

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

## 8. How to check a future export

1. Save the evaluated checkpoint, code revision, training settings, input
   conventions, control period and motor mapping together.
2. Compare deterministic SB3 predictions with an independent NumPy
   calculation and the compiled C++ predictor. Give each path the same
   physical measurements, applying scaling at the boundary in section 2.
3. Include upright rest, the worked example, sign reversals, clipping
   boundaries and recorded trajectories. Report the largest absolute
   difference and the input that produced it.
4. Compare closed-loop trials separately. Matching predictions alone
   cannot establish that the robot balances.

## 9. What to measure on the Uno

Record compiled flash and SRAM use, inference latency and worst observed
duration of the complete sensor-to-command cycle. Compare the latter with
the 10 ms target. Test reset and fault behavior separately using the
[physical trial checklist](architecture.md#before-physical-trials).

### References

- [Stable-Baselines3 PPO](https://stable-baselines3.readthedocs.io/en/master/modules/ppo.html)
- [Arduino Uno Rev3](https://docs.arduino.cc/hardware/uno-rev3/)
- [PlatformIO documentation](https://docs.platformio.org/)
