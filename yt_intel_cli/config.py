import json
from pathlib import Path


def load_channels(config_path: Path | None = None) -> dict:
    if config_path is None:
        config_path = Path.cwd() / "config" / "channels.json"

    if not config_path.exists():
        raise FileNotFoundError(
            f"Channel config not found: {config_path}\n"
            "Run the CLI from the project root directory."
        )

    with config_path.open() as f:
        data = json.load(f)

    if not isinstance(data, dict):
        raise ValueError("channels.json must be a JSON object at the top level.")

    for group_name, channels in data.items():
        if not isinstance(channels, dict):
            raise ValueError(
                f"Group {group_name!r} must be a dict of channel name → channel ID."
            )
        for ch_name, ch_id in channels.items():
            if not isinstance(ch_id, str) or not ch_id:
                raise ValueError(
                    f"Channel ID for {ch_name!r} in group {group_name!r} "
                    "must be a non-empty string."
                )

    return data


def get_group(config: dict, group_name: str) -> dict:
    if group_name not in config:
        valid = ", ".join(sorted(config.keys()))
        raise KeyError(
            f"Group {group_name!r} not found. Valid groups: {valid}"
        )
    return config[group_name]
