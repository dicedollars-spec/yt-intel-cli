import argparse
import sys

from yt_intel_cli.config import get_group, load_channels
from yt_intel_cli.time_utils import since_utc
from yt_intel_cli.youtube_client import fetch_group_videos


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="yt-intel-cli",
        description="YouTube Intelligence CLI",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    fetch = subparsers.add_parser("fetch", help="Fetch channel data for a group")
    fetch.add_argument("--group", required=True, help="Channel group name")
    fetch.add_argument("--since", required=True, help="Lookback duration (e.g. 14d, 2h)")
    fetch.add_argument(
        "--notebook", action="store_true",
        help="Copy results as markdown and open NotebookLM",
    )

    return parser


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    try:
        config = load_channels()
        channels = get_group(config, args.group)
        cutoff = since_utc(args.since)
    except (ValueError, KeyError, FileNotFoundError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    print(f"Group: {args.group}")
    print(f"Since (UTC): {cutoff.isoformat(timespec='seconds')}")
    print(f"Fetching {len(channels)} channel(s)...")
    print()

    try:
        videos = fetch_group_videos(channels, cutoff)
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    for video in videos:
        print(f"[{video['channel_name']}] \"{video['title']}\" — {video['published_at']}")
        print(f"  {video['url']}")
        print()

    print(f"Total: {len(videos)} video(s) found.")

    if args.notebook:
        from yt_intel_cli.notebooklm_exporter import (
            _get_notebook_url,
            copy_to_clipboard,
            generate_markdown,
            open_notebook,
        )
        try:
            md = generate_markdown(videos, args.group, cutoff)
            copy_to_clipboard(md)
            url = _get_notebook_url()
            open_notebook(url)
        except RuntimeError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            sys.exit(1)
        print("Markdown copied to clipboard.")
        print("NotebookLM opened in browser.")
        print("Paste into a new source to begin analysis.")
