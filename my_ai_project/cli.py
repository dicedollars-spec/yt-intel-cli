import argparse


def main():
    parser = argparse.ArgumentParser(
        prog="my-ai-project",
        description="A simple AI-powered command-line tool",
    )
    parser.add_argument(
        "--name",
        default="World",
        help="Name to greet (default: World)",
    )
    args = parser.parse_args()
    print(f"Hello, {args.name}!")


if __name__ == "__main__":
    main()
