"""Headless checks. Run with python -m simulation.check."""
import numpy as np
import pybullet as p
from gymnasium.utils.env_checker import check_env

from simulation.environments.balancing_env import BalancingEnv
from simulation.physics import DT, MAX_STEPS, WHEEL_DISTANCE, WHEEL_RADIUS


def main():
    for randomized in (False, True):
        env = BalancingEnv(randomize=randomized)
        try:
            check_env(env, skip_render_check=True)
            env.reset(seed=42, options={"angle": 0.})
            client = env.client
            count = p.getNumJoints(env.robot, physicsClientId=client)
            assert count == 6 and len(env.joints) == 2
            mass = sum(p.getDynamicsInfo(env.robot, j, physicsClientId=client)[0]
                       for j in range(-1, count))
            assert np.isclose(mass, 1.31)
            left, right = [p.getLinkState(env.robot, j, physicsClientId=client)[0]
                           for j in env.joints]
            assert np.isclose(left[1] - right[1], WHEEL_DISTANCE)
            assert np.isclose(left[2], WHEEL_RADIUS)
            for duty in (-.3, .3):
                env.reset(seed=42, options={"angle": 0.})
                speed = env.step([duty])[4]["raw_state"][3]
                assert speed * duty > 0
            print(f"Gymnasium, geometry and wheel direction passed (randomized={randomized})")
            if not randomized:
                env.reset(seed=42, options={"angle": np.deg2rad(3.)})
                for step in range(1, MAX_STEPS + 1):
                    _, _, failed, timeout, info = env.step([0.])
                    if failed or timeout:
                        break
                assert failed and abs(info["raw_state"][0]) > .44
                print(f"Zero duty crossed the pitch threshold after {step * DT:.2f} s")
        finally:
            env.close()


if __name__ == "__main__":
    main()
