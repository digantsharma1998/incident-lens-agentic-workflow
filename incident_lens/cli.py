import argparse
import json
from pathlib import Path

from .core import run_workflow


def main() -> None:
    parser = argparse.ArgumentParser(description="Run IncidentLens")
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run")
    run.add_argument("case")
    args = parser.parse_args()
    case = json.loads(Path(args.case).read_text())
    result = run_workflow(case)
    print(result["report"])
    print(f"\nPrediction: {result['prediction']} | Verified: {result['verified']}")


if __name__ == "__main__":
    main()

