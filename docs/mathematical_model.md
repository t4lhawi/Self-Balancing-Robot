# Mathematical Model

[Project overview](../README.md) / [Architecture](architecture.md) / Mathematical model / [Policy interface](policy_interface.md)

**Learning notes.** Sections 1 through 5 cover the first experiment. The
remaining sections propose a simulator and sensor model for later work.
All dimensions, motor constants and reward weights are starting assumptions.

**First question:** If the body leans forward from rest and the motors exert
no torque, which way does the axle move? Sketch the answer before reading
the linearized equations in section 5.

## 1. Coordinate system and assumptions

The robot is represented as a rigid inverted pendulum supported by two driven
wheels on a horizontal surface. The analytical model describes symmetric,
straight-line motion (no yaw or roll), ideal rolling without slip, rigid parts,
and negligible external friction. A future PyBullet model may add
3D contact and joint damping. Compare its motion with this simpler model
under matching assumptions.

![Planar coordinate convention](images/planar_model.svg)

- X: forward; Y: left; Z: up; right-handed coordinate system.
- Positive pitch rotates about +Y: the upper body leans forward.
- Positive wheel rotation is about +Y for both wheels.
- Upright equilibrium: pitch zero.
- The axle is the origin of the body reference frame; the center of mass is
  above the axle.

## 2. Notation and nominal parameters

| Symbol | Quantity | Unit | V1 nominal |
|---|---|---|---:|
| m | Chassis (including assumed payload) mass | kg | 0.60 |
| m_w | Mass of one wheel | kg | 0.08 |
| l | Axle to chassis center-of-mass distance | m | 0.10 |
| r | Wheel radius | m | 0.04 |
| I_c | Chassis pitch inertia about its COM | kg·m² | 0.00330 |
| I_w | One wheel axial inertia | kg·m² | 0.000064 |
| g | Gravitational acceleration | m/s² | 9.81 |
| x | Axle displacement in world frame | m | — |
| θ | Body pitch, positive forward | rad | — |
| q_L, q_R | Wheel angle relative to chassis | rad | — |
| τ_L, τ_R | Joint-side motor torque | N·m | — |

For a first simulation, consider a 140 x 180 x 220 mm chassis box centered
100 mm above the axle, a 210 mm wheel-center track and 25 mm wheel widths.
The assumed total mass is 0.76 kg. Replace these values with measurements
and recompute the inertias when a physical design is available.

## 3. Wheel encoders and true displacement

A motor encoder measures wheel rotation relative to the body, not directly its
world-frame position. Define the mean relative wheel rotation:

$$
q = \frac{q_L+q_R}{2}.
$$

For planar motion without slip, the absolute mean wheel angle is
$\phi=q+\theta$ (up to the initial reference). Therefore,

$$
x-x_0 = r[(q-q_0)+(\theta-\theta_0)].
$$

The proposed policy uses two quantities derived from encoder readings.

$$
x_e=r(q-q_0),\qquad v_e=r\dot q.
$$

Use the initial wheel angles as the reference for each trial. Under ideal rolling,

$$
\dot x=v_e+r\dot\theta.
$$

Do not replace the actor's encoder proxy with world-frame translation without
retraining or verifying the changed observation definition. Wheel slip makes
even the ideal relationship imperfect.

## 4. Nonlinear analytical dynamics

Let the generalized coordinates be $x$ and $\theta$. The chassis COM lies at
$(x+l\sin\theta, r+l\cos\theta)$ in the X-Z plane. Define:

$$
M=m+2m_w+\frac{2I_w}{r^2},\qquad J=I_c+ml^2.
$$

Here M is the effective translating mass including wheel rotation and J is
the chassis inertia about the axle. The nominal values are M = 0.84 kg and
J = 0.00930 kg·m².

Kinetic and potential energy (up to an additive constant):

$$
T=\frac{1}{2}M\dot x^2+ml\cos\theta\,\dot x\dot\theta
+\frac{1}{2}J\dot\theta^2,
$$

$$
V=mgl\cos\theta.
$$

Let $\tau_\Sigma=\tau_L+\tau_R$. Each joint motor acts on a wheel and
exerts an equal and opposite reaction on the chassis. With ideal rolling,
virtual work is $\tau_\Sigma(\delta x/r-\delta\theta)$.
Using the Euler–Lagrange equations with $L=T-V$ gives:

$$
M\ddot x+ml\cos\theta\,\ddot\theta
-ml\sin\theta\,\dot\theta^2=\frac{\tau_\Sigma}{r},
$$

$$
J\ddot\theta+ml\cos\theta\,\ddot x
-mgl\sin\theta=-\tau_\Sigma.
$$

This includes motor reaction torque on the body. It explains why the robot
must actively move its wheels to recover from a tilt. With no actuation,
the upright equilibrium is unstable.

## 5. Linearization near upright

For small pitch, $\sin\theta\approx\theta$,
$\cos\theta\approx1$ and second-order products are neglected:

$$
\begin{bmatrix}M&ml\\ml&J\end{bmatrix}
\begin{bmatrix}\ddot x\\\ddot\theta\end{bmatrix}
=\begin{bmatrix}\tau_\Sigma/r\\mgl\theta-\tau_\Sigma\end{bmatrix}.
$$

Writing $\Delta=MJ-(ml)^2$,

$$
\ddot x= -\frac{m^2gl^2}{\Delta}\theta
+\frac{J/r+ml}{\Delta}\tau_\Sigma,
$$

$$
\ddot\theta=\frac{Mmgl}{\Delta}\theta
-\frac{M+ml/r}{\Delta}\tau_\Sigma.
$$

For the analytical state $X=[x,\dot x,\theta,\dot\theta]^T$ and torque
input $\tau_\Sigma$, these define a linear state-space system
$\dot X=AX+B\tau_\Sigma$. Its open-loop pitch acceleration is proportional
to positive pitch when torque is zero. Use this result to check a future simulator.

### First experiment

1. Start at $x=0$, $\theta=+0.05$ rad and zero velocities. Set both motor torques to zero.
2. With the nominal parameters, $\Delta=0.004212$. The linear model predicts
   $\ddot\theta\approx+5.87$ rad/s² and $\ddot x\approx-0.42$ m/s².
   The body falls forward while the axle initially moves backward.
3. Repeat at $-0.05$ rad. Both initial accelerations should reverse sign.
   Plot the two pitch traces and the two axle traces against time.
4. Halve the integration step and compare the early trajectories. Check
   the signs and units if the result changes substantially.

Zero torque isolates gravity. For a second trial, set the **command** to
zero with the motor model in section 6.2 enabled. Once the wheels spin,
that model applies braking torque. Label the two trials separately.

## 6. Proposed reinforcement learning environment

A future simulator could expose four observations and one continuous action.
Noise, hidden dynamics and the previous action in the reward mean that the
four inputs may omit information needed to predict the next transition.

### 6.1 Observation

$$
s_{raw}=[\theta,\omega_y,x_e,v_e]^T
$$

Here $\omega_y$ is body-local Y angular velocity; in the planar case it
equals $\dot\theta$. The policy receives element-wise scaled and clipped
values using the constants in [policy_interface.md](policy_interface.md).

### 6.2 Action and motor model

The PPO action $u\in[-1,1]$ controls both wheels identically.
A candidate model for each wheel at each physics substep is

$$
\tau_i=0.24\,k_m\,\operatorname{clip}
\left(u-\frac{\dot q_i}{35},-1,1\right)\quad\mathrm{N\,m}.
$$

The illustrative nominal joint torque coefficient is 0.24 N·m and relative
speed scale is 35 rad/s. The motor strength multiplier is $k_m=1$ nominally.
These are not validated motor specifications or constant torque at every
speed. In particular, zero action in the model produces speed-dependent
braking torque. Match the real driver mode and measured motor behavior
before training the final policy.

Try a 0.01 s control period with five 0.002 s physics substeps per action.
At that rate, 1000 actions span 10 seconds.

### 6.3 Reward

The proposed reward uses the true raw simulation observations (without added sensor
noise or clipping), scaled as $z=s_{raw}/[0.35,4,0.5,1]$ element-wise:

$$
\begin{aligned}
R_t=1-&\big(1.5z_0^2+0.12z_1^2+0.15z_2^2+0.08z_3^2\\
&+0.02u_t^2+0.02(u_t-u_{t-1})^2\big).
\end{aligned}
$$

Previous action starts at zero. A terminal failure subtracts 20. A non-finite
reward is replaced with -100. The reward encourages upright pose, low
velocity, low drift and smooth control. It is a design choice, not an
experimentally optimized objective.

### 6.4 Reset, termination and randomization

| Setting | Candidate value |
|---|---|
| Initial pitch | Uniform from -0.08 to +0.08 rad, optionally overridden |
| Failure: absolute pitch | Greater than 0.44 rad (~25.2°) |
| Failure: absolute roll | Greater than 0.35 rad (~20.1°) |
| Failure: absolute encoder displacement | Greater than 1.5 m |
| Failure: other | Non-finite raw observation |
| Time limit | 1000 steps, returned as truncation |
| Lateral friction setting | 0.85 nominal; uniform [0.55, 1.05] randomized, ground and wheels |
| Motor strength | 1 nominal; uniform [0.8, 1.2] randomized |
| Observation noise | Independent Gaussian std [0.003 rad, 0.025 rad/s, 0.001 m, 0.02 m/s] when randomized |
| Wheel rolling friction setting | 0.001 |

Episode termination and time truncation are distinct Gymnasium signals.
The friction entries are PyBullet material settings, not measured effective
tire-floor friction. Simulation failure thresholds are not hardware safety
limits.

## 7. Sensor model and calibration

For a calibrated IMU aligned with X forward, Y left, Z up, and reporting
proper acceleration in SI units, an illustrative pitch estimate under
quasi-static conditions is:

$$
\theta_{acc}=\operatorname{atan2}(-a_x,a_z).
$$

A complementary filter may combine this estimate with bias-corrected gyroscope
Y rate:

$$
\hat\theta_k=\alpha(\hat\theta_{k-1}+\omega_y\Delta t)
+(1-\alpha)\theta_{acc}.
$$

This is sensor fusion, not PID balancing. Linear acceleration affects the
accelerometer, and alpha must be chosen and validated for the actual filter,
sampling rate and sensor configuration. Convert degrees to radians if needed.

For signed cumulative encoder counts $n_L,n_R$, and actual decoded counts
per wheel revolution $N_L,N_R$:

$$
x_e=\pi r\left(\frac{n_L-n_{L,0}}{N_L}
+\frac{n_R-n_{R,0}}{N_R}\right).
$$

A timestamped difference (optionally filtered) estimates $v_e$. Encoder
resolution depends on gearbox ratio and decoding strategy. Verify both
directions and avoid count races and overflow in firmware.

## 8. Model validation before sim-to-real

Measure total mass, chassis COM, wheel radius, motor speed/torque response,
encoder resolution, dead zone, sensor bias/noise and control latency.
Estimate inertias using CAD with realistic materials or suitable measurements.
Update simulation and document uncertainty before retraining. Compare
predicted and measured supported tests, then compare held-out randomized
simulation with real behavior.

Use these equations as a reference when debugging the simulation. A future
PPO controller would use its trained network to select a command at runtime.

### References

- [PyBullet project](https://github.com/bulletphysics/bullet3)
- [Gymnasium environment API](https://gymnasium.farama.org/api/env/)
