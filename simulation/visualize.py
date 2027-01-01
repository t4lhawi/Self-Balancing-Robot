"""Run directly or use python -m simulation.visualize from the repository root."""
import argparse
from pathlib import Path
import sys
import time

import numpy as np

if not __package__:
    # Direct script launches put simulation/ on the search path instead of its parent.
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from simulation.environments.balancing_env import BalancingEnv
from simulation.physics import DT


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--checkpoint", type=Path, help="Trusted PPO checkpoint")
    mode.add_argument("--command", type=float, default=0., help="Constant duty in [-1,1]")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--angle", type=float, default=3., help="Initial forward pitch in degrees")
    parser.add_argument("--headless", action="store_true", help="Run without a window")
    parser.add_argument("--randomize", action="store_true")
    parser.add_argument("--episodes", type=int, default=1)
    parser.add_argument("--speed", type=float, default=.25, help="GUI playback speed")
    args = parser.parse_args()
    if not (-1 <= args.command <= 1 and 0 < args.speed and args.episodes > 0
            and abs(args.angle) <= 25):
        parser.error("Check command, positive speed, episode count and angle within ±25 degrees")
    model = None
    if args.checkpoint:
        from stable_baselines3 import PPO
        model = PPO.load(args.checkpoint, device="cpu")
    env = BalancingEnv(render_mode=None if args.headless else "human", randomize=args.randomize)
    try:
        for i in range(args.episodes):
            obs, _ = env.reset(seed=args.seed + i, options={"angle": np.deg2rad(args.angle)})
            if not args.headless:
                time.sleep(.75)
            total = 0.
            while True:
                action = model.predict(obs, deterministic=True)[0] if model else [args.command]
                obs, reward, failed, timeout, info = env.step(action)
                total += reward
                if not args.headless:
                    time.sleep(DT / args.speed)
                if failed or timeout:
                    break
            pitch = np.rad2deg(info["raw_state"][0])
            print(f"Episode {i+1} | {env.steps*DT:.2f} s | pitch {pitch:.2f} deg | "
                  f"return {total:.2f} | {'failure threshold' if failed else 'time limit'}")
            if not args.headless:
                time.sleep(1.5)
    finally:
        env.close()


if __name__ == "__main__":
    main()
