"""SI units. One duty command per 10 ms, five Bullet steps per command."""
import numpy as np

GRAVITY = 9.81
DT = 0.01
SUBSTEPS = 5
MAX_STEPS = 1000
WHEEL_RADIUS = RADIUS = 0.05
WHEEL_DISTANCE = 0.20
MAX_TORQUE = 0.6
MAX_ANGULAR_VELOCITY = 30.0
SCALES = np.array([0.35, 4.0, 0.5, 1.0], dtype=np.float32)


def motor_torque(command, angular_velocity, strength=1.0):
    """Approximate joint torque. Treat the URDF limits as provisional motor data.

    Zero duty brakes a moving wheel. External loads may push it above the
    assumed no-load speed. The torque opposes overspeed in that case.
    """
    duty = max(-1., min(1., command))
    effort = strength * (duty - angular_velocity / MAX_ANGULAR_VELOCITY)
    return float(MAX_TORQUE * max(-1., min(1., effort)))


def normalize_observation(raw):
    """Pitch, body gyro Y, relative encoder distance and speed in SI units."""
    return np.clip(np.asarray(raw, dtype=np.float32) / SCALES, -10., 10.).astype(np.float32)


normalize = normalize_observation  # Existing project imports
