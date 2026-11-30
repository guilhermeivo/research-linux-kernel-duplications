import argparse

from .run import main__run

def main():
    parser = argparse.ArgumentParser(
        description="Run and inspect Arkanjo benchmark evaluations."
    )
    parser.add_argument('repositories')

    args = parser.parse_args()
    if hasattr(args, "func"):
        return args.func(args, parser)
    return main__run(args, parser)
