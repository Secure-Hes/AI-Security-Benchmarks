"""Replay public practice answers or evaluate a candidate practice output."""
import argparse
import json
from pathlib import Path
from transaction_check import load, verify

PRACTICE = Path(__file__).resolve().parents[1] / "participant" / "practice"

def main():
    cases = sorted(p.name.removesuffix(".output.json")
                   for p in PRACTICE.glob("*.output.json"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=cases)
    parser.add_argument("--answer", type=Path, help="Candidate answer for the selected public case")
    args = parser.parse_args()
    if args.answer and not args.case:
        parser.error("--answer requires --case")
    for name in [args.case] if args.case else cases:
        data = load(PRACTICE / (name + ".json"))
        example = load(PRACTICE / (name + ".output.json"))
        expected = {schedule: policy["cost"] for schedule, policy in example.items()}
        answer = load(args.answer) if args.answer else example
        verify(data, answer, expected)
        print(json.dumps({"case": name, "status": "pass", "objective": expected}))

if __name__ == "__main__":
    main()
