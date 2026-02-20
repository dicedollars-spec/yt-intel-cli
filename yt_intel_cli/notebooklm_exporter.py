import os
import subprocess
import webbrowser
from datetime import datetime, timezone


def _get_notebook_url() -> str:
    url = os.environ.get("NOTEBOOKLM_URL", "").strip()
    if not url:
        raise RuntimeError(
            "NOTEBOOKLM_URL environment variable is not set or is empty."
        )
    return url


def generate_markdown(videos: list[dict], group_name: str, since: datetime) -> str:
    generated = datetime.now(tz=timezone.utc).isoformat(timespec="seconds")
    since_str = since.isoformat(timespec="seconds")

    lines = [
        f"# YouTube Intelligence Report — {group_name}",
        f"Since (UTC): {since_str}",
        f"Generated (UTC): {generated}",
        "",
        "---",
    ]

    for video in videos:
        lines += [
            "",
            f"## [{video['channel_name']}] {video['title']}",
            f"- Published: {video['published_at']}",
            f"- URL: {video['url']}",
        ]

    lines += [
        "",
        "---",
        f"Total: {len(videos)} video(s)",
    ]

    return "\n".join(lines)


def copy_to_clipboard(markdown: str) -> None:
    try:
        subprocess.run(
            ["pbcopy"],
            input=markdown,
            text=True,
            check=True,
        )
    except FileNotFoundError:
        raise RuntimeError("pbcopy not available. This feature requires macOS.")
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"pbcopy failed with exit code {exc.returncode}.")


def open_notebook(url: str) -> None:
    webbrowser.open(url)
