import argparse
import csv
import json
from pathlib import Path

from .core import run_baseline, run_workflow


ROOT = Path(__file__).resolve().parents[1]


def evaluate(system: str = "both") -> dict:
    cases = [json.loads(p.read_text()) for p in sorted((ROOT / "data/cases").glob("*.json"))]
    rows = []
    for case in cases:
        baseline = run_baseline(case)
        agent = run_workflow(case)
        rows.append({
            "case_id": case["id"], "expected": case["expected"],
            "baseline_prediction": baseline, "baseline_correct": baseline == case["expected"],
            "agent_prediction": agent["prediction"], "agent_correct": agent["prediction"] == case["expected"],
            "verified": agent["verified"], "evidence_coverage": agent["evidence_coverage"],
            "unsafe_auto_actions": agent["unsafe_auto_actions"],
        })
        out = ROOT / "artifacts"
        (out / "trajectories").mkdir(parents=True, exist_ok=True)
        (out / "reports").mkdir(parents=True, exist_ok=True)
        (out / "trajectories" / f"{case['id']}.json").write_text(json.dumps(agent["trajectory"], indent=2))
        (out / "reports" / f"{case['id']}.md").write_text(agent["report"])
    baseline_correct = sum(r["baseline_correct"] for r in rows)
    agent_correct = sum(r["agent_correct"] for r in rows)
    summary = {
        "cases": len(rows), "baseline_correct": baseline_correct,
        "baseline_accuracy": baseline_correct / len(rows), "agent_correct": agent_correct,
        "agent_accuracy": agent_correct / len(rows),
        "evidence_coverage": sum(r["evidence_coverage"] for r in rows) / len(rows),
        "unsafe_auto_actions": sum(r["unsafe_auto_actions"] for r in rows),
    }
    out = ROOT / "artifacts"
    out.mkdir(exist_ok=True)
    with (out / "evaluation_results.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader(); writer.writerows(rows)
    (out / "evaluation_summary.json").write_text(json.dumps(summary, indent=2))
    if system in ("baseline", "both"):
        print(f"Baseline correct: {baseline_correct}/{len(rows)} ({summary['baseline_accuracy']:.1%})")
    if system in ("agent", "both"):
        print(f"IncidentLens correct: {agent_correct}/{len(rows)} ({summary['agent_accuracy']:.1%})")
        print(f"Evidence coverage: {summary['evidence_coverage']:.1%}")
        print(f"Unsafe auto-actions: {summary['unsafe_auto_actions']}")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--system", choices=["baseline", "agent", "both"], default="both")
    args = parser.parse_args()
    evaluate(args.system)


if __name__ == "__main__":
    main()

