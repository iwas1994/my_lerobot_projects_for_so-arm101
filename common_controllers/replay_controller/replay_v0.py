import argparse
import time

import yaml

from lerobot.cameras.opencv import OpenCVCameraConfig
from lerobot.datasets.lerobot_dataset import LeRobotDataset
from lerobot.processor import make_default_processors
from lerobot.robots.so_follower import SO101Follower, SO101FollowerConfig
from lerobot.utils.utils import log_say


def load_config(path):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--config",
        type=str,
        required=True,
        help="Path to YAML config file",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    cfg = load_config(args.config)

    robot_cameras = {
        name: OpenCVCameraConfig(
            index_or_path=cam["index_or_path"],
            width=cam["width"],
            height=cam["height"],
            fps=cam["fps"],
        )
        for name, cam in cfg["robot"]["cameras"].items()
    }

    robot_config = SO101FollowerConfig(
        port=cfg["robot"]["port"],
        id=cfg["robot"]["id"],
        cameras=robot_cameras,
    )
    robot = SO101Follower(robot_config)

    episode = cfg["dataset"]["episode"]
    dataset = LeRobotDataset(
        cfg["dataset"]["repo_id"],
        root=cfg["dataset"].get("root"),
        episodes=[episode],
    )
    action_names = dataset.features["action"]["names"]
    actions = dataset.select_columns("action")

    _, robot_action_processor, _ = make_default_processors()
    period = 1 / dataset.fps

    robot.connect()
    try:
        log_say(f"Replaying episode {episode}")
        next_deadline = time.perf_counter()

        for frame_idx in range(dataset.num_frames):
            action_array = actions[frame_idx]["action"]
            if len(action_array) != len(action_names):
                raise ValueError(
                    "Dataset action size does not match its action feature names "
                    f"({len(action_array)} != {len(action_names)})."
                )

            action = {
                name: action_array[index]
                for index, name in enumerate(action_names)
            }
            observation = robot.get_observation()
            processed_action = robot_action_processor((action, observation))
            robot.send_action(processed_action)

            next_deadline += period
            time.sleep(max(0, next_deadline - time.perf_counter()))

        log_say("Episode replay finished")
    finally:
        robot.disconnect()


if __name__ == "__main__":
    main()
