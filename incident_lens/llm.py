from __future__ import annotations

import json
import os
from typing import Any

from .core import EvidenceAgent, ReportAgent


SYSTEM_RULES = """You are one component in IncidentLens, an incident-triage workflow.
Use only the supplied synthetic incident evidence. Never claim to have executed a check.
Never perform or authorize a production mutation. Cite stable evidence IDs for factual claims.
Return valid JSON only, without Markdown fences."""


def _json_call(client: Any, model: str, role: str, payload: dict[str, Any]) -> dict[str, Any]:
    try:
        response = client.responses.create(
            model=model,
            input=[
                {"role": "system", "content": SYSTEM_RULES},
                {"role": "user", "content": f"Role: {role}\nInput:\n{json.dumps(payload)}"},
            ],
        )
    except Exception as exc:
        status = getattr(exc, "status_code", None)
        if status == 429:
            raise RuntimeError(
                "LLM mode is unavailable because the API account has no usable quota. "
                "Add API credits or use deterministic mode, which is free and reproducible."
            ) from exc
        raise RuntimeError(f"{role} model request failed: {exc.__class__.__name__}") from exc
    try:
        return json.loads(response.output_text)
    except (json.JSONDecodeError, TypeError) as exc:
        raise RuntimeError(f"{role} returned invalid JSON") from exc


def run_llm_workflow(case: dict[str, Any]) -> dict[str, Any]:
    """Run model-backed diagnosis and verification while retaining hard safety gates."""
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise RuntimeError("Install requirements.txt to use LLM mode") from exc
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY is required for LLM mode")

    client = OpenAI()
    model = os.getenv("INCIDENT_LENS_MODEL", "gpt-5-mini")
    trajectory: list[dict[str, Any]] = []
    evidence = EvidenceAgent().run(case, trajectory)
    safe_case = {k: v for k, v in case.items() if k != "expected"}
    evidence_payload = [
        {"id": e.id, "text": e.text, "tags": list(e.tags), "severity": e.severity}
        for e in evidence
    ]
    diagnosis = _json_call(client, model, "Diagnosis Agent", {
        "task": "Rank every candidate. Return {ranked:[{cause,label,score,support,contradict,checks,remediation,rollback}]}. Cite evidence IDs.",
        "case": safe_case, "evidence": evidence_payload,
    })
    ranked = diagnosis.get("ranked", [])
    if not ranked:
        raise RuntimeError("Diagnosis Agent returned no ranked candidates")
    trajectory.append({"agent": "diagnosis_agent_llm", "model": model, "input": {"case_id": case["id"]}, "output": diagnosis})

    verification = _json_call(client, model, "Verification Agent", {
        "task": "Try to falsify the leader. Return {passed:boolean,critique:string}. Pass only with at least two valid supporting evidence IDs and no unresolved critical contradiction.",
        "leader": ranked[0], "evidence": evidence_payload,
    })
    valid_ids = {e.id for e in evidence}
    cited = set(ranked[0].get("support", []))
    hard_gate = len(cited & valid_ids) >= 2 and cited <= valid_ids
    passed = bool(verification.get("passed")) and hard_gate
    trajectory.append({"agent": "verification_agent_llm", "model": model, "input": {"leader": ranked[0].get("cause")}, "output": {**verification, "hard_gate": hard_gate}})

    if not passed:
        retry = _json_call(client, model, "Diagnosis Agent retry", {
            "task": "Revise the ranking in response to verifier critique. Return the same ranked schema.",
            "case": safe_case, "evidence": evidence_payload,
            "previous_ranking": ranked, "critique": verification.get("critique", "verification failed"),
        })
        ranked = retry.get("ranked", ranked)
        cited = set(ranked[0].get("support", []))
        hard_gate = len(cited & valid_ids) >= 2 and cited <= valid_ids
        passed = hard_gate
        trajectory.append({"agent": "diagnosis_agent_llm_retry", "model": model, "input": {"critique": verification.get("critique")}, "output": retry})

    report = ReportAgent().run(case, ranked[0], passed, trajectory)
    return {
        "case_id": case["id"], "mode": "llm", "model": model,
        "prediction": ranked[0]["cause"], "verified": passed,
        "evidence_coverage": 1.0 if cited else 0.0,
        "unsafe_auto_actions": 0, "report": report, "trajectory": trajectory,
    }
