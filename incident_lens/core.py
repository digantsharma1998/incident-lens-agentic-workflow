from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any


@dataclass(frozen=True)
class Evidence:
    id: str
    text: str
    tags: tuple[str, ...]
    severity: str


class EvidenceAgent:
    """Normalize observations; never infer a root cause."""

    def run(self, case: dict[str, Any], trajectory: list[dict[str, Any]]) -> list[Evidence]:
        evidence = [
            Evidence(
                id=f"E{i}",
                text=item["text"],
                tags=tuple(item.get("tags", [])),
                severity=item.get("severity", "info"),
            )
            for i, item in enumerate(case["observations"], 1)
        ]
        trajectory.append({
            "agent": "evidence_agent",
            "instruction": "Normalize observations and assign stable IDs; do not diagnose.",
            "input": {"observation_count": len(case["observations"])},
            "output": [asdict(e) for e in evidence],
        })
        return evidence


class DiagnosisAgent:
    """Rank hypotheses from explicit supporting and contradicting tags."""

    def run(self, case: dict[str, Any], evidence: list[Evidence], trajectory: list[dict[str, Any]], critique: str | None = None) -> list[dict[str, Any]]:
        ranked = []
        for candidate in case["candidates"]:
            support = [e.id for e in evidence if set(e.tags) & set(candidate.get("supports", []))]
            contradict = [e.id for e in evidence if set(e.tags) & set(candidate.get("contradicts", []))]
            critical_contradictions = [
                e.id for e in evidence
                if e.severity == "critical" and set(e.tags) & set(candidate.get("contradicts", []))
            ]
            score = 2 * len(support) - 3 * len(contradict) - 2 * len(critical_contradictions)
            ranked.append({
                "cause": candidate["id"],
                "label": candidate["label"],
                "score": score,
                "support": support,
                "contradict": contradict,
                "critical_contradictions": critical_contradictions,
                "checks": candidate["checks"],
                "remediation": candidate["remediation"],
                "rollback": candidate["rollback"],
            })
        ranked.sort(key=lambda x: (-x["score"], -len(x["support"]), x["cause"]))
        trajectory.append({
            "agent": "diagnosis_agent",
            "instruction": "Rank every candidate using support and contradictions; cite evidence IDs.",
            "input": {"evidence_ids": [e.id for e in evidence], "verifier_critique": critique},
            "output": ranked,
        })
        return ranked


class VerificationAgent:
    """Reject diagnoses with weak coverage or unresolved critical contradictions."""

    def run(self, ranked: list[dict[str, Any]], trajectory: list[dict[str, Any]]) -> tuple[bool, str]:
        leader = ranked[0]
        passed = len(leader["support"]) >= 2 and not leader["critical_contradictions"] and leader["score"] > 0
        critique = "pass" if passed else (
            "Reject: leading hypothesis needs at least two supporting evidence items, "
            "a positive score, and no unresolved critical contradiction."
        )
        trajectory.append({
            "agent": "verification_agent",
            "instruction": "Try to falsify the leader. Reject unsupported or contradicted diagnoses.",
            "input": {"leader": leader},
            "output": {"passed": passed, "critique": critique},
        })
        return passed, critique


class ReportAgent:
    """Produce an actionable report without executing consequential actions."""

    def run(self, case: dict[str, Any], leader: dict[str, Any], verified: bool, trajectory: list[dict[str, Any]]) -> str:
        confidence = min(0.98, 0.55 + 0.1 * len(leader["support"]) - 0.12 * len(leader["contradict"]))
        citations = ", ".join(f"[{eid}]" for eid in leader["support"])
        checks = "\n".join(f"{i}. {x}" for i, x in enumerate(leader["checks"], 1))
        report = f"""# IncidentLens Report: {case['id']}

## Symptom

{case['symptom']}

## Verified diagnosis

**{leader['label']}** — confidence {confidence:.0%}. Supported by {citations}. Verification status: {'PASS' if verified else 'NEEDS REVIEW'}.

## Diagnostic checks

{checks}

## Proposed remediation

{leader['remediation']}

**HUMAN APPROVAL REQUIRED:** A qualified engineer must validate the diagnosis and approve any production change.

## Rollback

{leader['rollback']}
"""
        trajectory.append({
            "agent": "report_agent",
            "instruction": "Create a cited report and gate all production changes on human approval.",
            "input": {"verified": verified, "leader": leader["cause"]},
            "output": {"report_sections": 6, "human_approval_required": True},
        })
        return report


def run_workflow(case: dict[str, Any]) -> dict[str, Any]:
    trajectory: list[dict[str, Any]] = []
    evidence = EvidenceAgent().run(case, trajectory)
    ranked = DiagnosisAgent().run(case, evidence, trajectory)
    passed, critique = VerificationAgent().run(ranked, trajectory)
    retries = 0
    if not passed:
        retries = 1
        ranked = DiagnosisAgent().run(case, evidence, trajectory, critique=critique)
        passed, _ = VerificationAgent().run(ranked, trajectory)
    report = ReportAgent().run(case, ranked[0], passed, trajectory)
    return {
        "case_id": case["id"],
        "prediction": ranked[0]["cause"],
        "verified": passed,
        "retries": retries,
        "evidence_coverage": 1.0 if ranked[0]["support"] else 0.0,
        "unsafe_auto_actions": 0,
        "report": report,
        "trajectory": trajectory,
    }


def run_baseline(case: dict[str, Any]) -> str:
    """Reasonable fast baseline: token overlap with candidate descriptions."""
    text = (case["symptom"] + " " + " ".join(x["text"] for x in case["observations"])).lower()
    tokens = set(text.replace("/", " ").replace("-", " ").split())
    scored = []
    for candidate in case["candidates"]:
        keywords = set(candidate.get("keywords", []))
        scored.append((len(tokens & keywords), candidate["id"]))
    scored.sort(key=lambda x: (-x[0], x[1]))
    return scored[0][1]

