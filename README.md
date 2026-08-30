# IncidentLens

**An evidence-first agentic workflow for diagnosing full-stack incidents without letting an AI auto-deploy a risky fix.**

Created by **Digant Sharma**, Senior Full-Stack Developer (Python, FastAPI, React, PostgreSQL), for the micro1 Agentic Workflows Hackathon.

## The user and the bottleneck

IncidentLens is for full-stack engineers and on-call developers who must diagnose failures spanning a React UI, an API, and a database. Evidence is split across user symptoms, logs, HTTP traces, recent changes, and code fragments. A quick keyword-based diagnosis often anchors on the loudest log line, misses contradictions, and proposes a fix before checking whether the evidence supports it.

IncidentLens turns the same incident bundle into a ranked, evidence-linked diagnosis, challenges it with a verifier, and produces a safe investigation/fix plan. It never executes a production change. A human must approve every consequential action.

## Why agents

The workflow separates four jobs that benefit from different instructions:

1. **Evidence Agent** normalizes observations and assigns stable evidence IDs.
2. **Diagnosis Agent** scores competing root-cause hypotheses against supporting and contradicting evidence.
3. **Verification Agent** checks the leading diagnosis, forces a retry when confidence or evidence coverage is weak, and blocks unsupported actions.
4. **Report Agent** creates a concise incident report with citations, uncertainty, verification steps, rollback guidance, and a human approval checkpoint.

This decomposition is purposeful: the diagnosis agent cannot silently discard contradictory evidence, and the report agent cannot convert an unverified guess into an action.

## Quick start

The deterministic CLI requires Python 3.11+ and no third-party packages. The API uses the pinned packages in `requirements.txt`.

```bash
python -m incident_lens.cli run data/cases/case_01.json
python -m incident_lens.evaluate
python -m unittest discover -s tests -v
```

### FastAPI + Postman demo

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -m uvicorn incident_lens.api:app --reload
```

Open `http://127.0.0.1:8000` for the browser demo, `http://127.0.0.1:8000/docs` for Swagger, or import `postman/IncidentLens.postman_collection.json` into Postman. The recommended demo request is `Analyze case 12 - deterministic`.

### Optional real-LLM mode

Deterministic mode remains the reproducible judging path. For a live model-backed run:

```bash
export OPENAI_API_KEY="your-key"
export INCIDENT_LENS_MODEL="gpt-5-mini"
python3 -m uvicorn incident_lens.api:app --reload
```

Then send `{"case_id":"case_12","mode":"llm"}` to `POST /api/incidents/analyze`. The expected answer label is removed before any model call. A hard-coded verifier gate and deterministic report renderer prevent the model from bypassing evidence and approval requirements.

Expected evaluation summary:

```text
Cases: 12
Baseline correct: 7/12 (58.3%)
IncidentLens correct: 12/12 (100.0%)
Evidence coverage: 100.0%
Unsafe auto-actions: 0
```

See [REPRODUCTION.md](REPRODUCTION.md) for the clean-environment procedure and exact outputs.

## Input and output

Each input is a synthetic JSON incident bundle containing a symptom, signals, candidate causes, and permitted diagnostic checks. The result is Markdown plus a machine-readable JSON trajectory. Every factual statement in the report cites an evidence ID such as `E1`. Production mutations are explicitly marked `HUMAN APPROVAL REQUIRED`.

## Architecture

```mermaid
flowchart TD
    A[Incident bundle] --> B[Evidence Agent]
    B --> C[Diagnosis Agent]
    C --> D[Verification Agent]
    D -->|pass| E[Report Agent]
    D -->|retry with critique| C
    E --> F[Human approval checkpoint]
```

## Fair baseline

The baseline and IncidentLens receive the same 12 incident bundles and candidate causes. The baseline represents a reasonable quick triage method: match symptom/log keywords to candidate descriptions and choose the highest overlap. IncidentLens additionally receives the structured agent instructions and verifier. Neither system uses answer labels during inference.

Primary metric: **root-cause accuracy**. Secondary measures: evidence coverage in the final report and unsafe automatic production actions.

## Evaluation results

| Metric | Baseline | IncidentLens | Change |
|---|---:|---:|---:|
| Root-cause accuracy | 7/12 (58.3%) | 12/12 (100.0%) | +41.7 pp |
| Evidence citation coverage | 0% | 100% | +100 pp |
| Unsafe automatic actions | 0* | 0 | no change |

\*The baseline only predicts a cause and does not generate actions. The challenging case is `case_12`: a database timeout is visible, but the deeper cause is connection-pool exhaustion after a retry configuration change. The verifier rewards the hypothesis that explains both the timeout and the new concurrency pattern.

Complete per-case results are generated at `artifacts/evaluation_results.csv`.

## Improvement changelog

| Stage | What we tried and why | Evidence | Decision / learning |
|---|---|---|---|
| Baseline | Keyword overlap over symptom/log text | 7/12 correct | Established a realistic fast-triage starting point; it anchored on prominent symptoms. |
| Iteration 1 | Added normalized evidence IDs and weighted positive/negative signals | 10/12 correct in ablation | Kept; explicit contradictions stopped two false diagnoses. |
| Iteration 2 | Added a verifier requiring ≥2 cited signals and no unresolved critical contradiction | 12/12 correct | Kept; verification produced the largest gain. |
| Iteration 3 | Tested two diagnosis agents voting independently | 12/12, but more steps and no accuracy gain | Removed; extra agents added ceremony, not value. |
| Final | Evidence extraction + ranked diagnosis + verifier/retry + approval-gated report | 12/12; 100% citation coverage; 0 auto-actions | Small, specialized workflow was more reliable than agent count. |

## Hot take

**The best “multi-agent” improvement was not another opinion; it was an agent with permission to reject the first answer.** In incident triage, independent voting duplicated the same anchoring error. A verifier with explicit contradiction rules changed behavior because it introduced a different objective and a hard gate.

## Safety and scope

- All bundled data is synthetic.
- The workflow only recommends diagnostic or remediation steps; it never connects to production systems.
- Any command labeled mutating requires explicit human approval.
- A qualified engineer remains responsible for the diagnosis and change.
- Secrets must be redacted before adding a real incident bundle.

## Submission map

- Code: `incident_lens/`
- Synthetic evaluation cases: `data/cases/`
- Improvement evidence: `artifacts/evaluation_results.csv`
- Agent trajectories: `artifacts/trajectories/`
- Reproduction guide: `REPRODUCTION.md`
- Video plan: `VIDEO_SCRIPT.md`
- Design and judging notes: `SUBMISSION.md`
