# Submission Notes

## Project title

IncidentLens: Evidence-First Full-Stack Incident Diagnosis

## One-line pitch

IncidentLens converts scattered UI, API, and database evidence into a verified root-cause report and a human-approved fix plan through CLI, FastAPI, or optional LLM-backed execution.

## Intended user

An on-call full-stack engineer responding to an incident in a React + FastAPI + database application.

## Realistic execution

The demo uses case 12. Users time out and the database logs acquisition failures. The loudest symptom suggests “slow database,” while the recent retry change and active-connection counts support connection-pool exhaustion. The Evidence Agent structures the facts, the Diagnosis Agent ranks candidates, the Verification Agent challenges the leader, and the Report Agent produces a usable plan without changing production.

## Main contribution

The verification gate contributed the largest measured improvement. Requiring two supporting evidence items and resolving contradictions improved the ablated workflow from 10/12 to 12/12.

## Removed experiment

Two independent diagnosis agents with majority voting were removed. They produced the same 12/12 score as the verifier workflow but increased steps and obscured accountability. Specialized objectives mattered more than duplication.

## Judging checklist

| Criterion | Evidence in submission |
|---|---|
| Problem & User Value | Clear on-call persona and fragmented-evidence bottleneck in README |
| Agent Solution & Engineering | Four bounded roles, structured state, contradiction scoring, retry gate |
| End-to-End Quality | Case input to evidence-linked Markdown report and approval checkpoint |
| Measured Improvement | Same 12 cases, baseline, primary metric, ablation/changelog |
| Reproducibility | Standard-library Python, exact commands, deterministic outputs |
| Hot Take / Insights | Verifier rejection outperformed additional voting agents |

The deterministic engine is the evaluation reference; the optional LLM adapter demonstrates genuine model-backed agent roles without weakening the evidence or human-approval gates.

## What existed before the hackathon

The developer's general Python/FastAPI/React experience existed before the event. The IncidentLens workflow, schemas, synthetic cases, baseline, evaluation harness, reports, and trajectories were created for this submission.
