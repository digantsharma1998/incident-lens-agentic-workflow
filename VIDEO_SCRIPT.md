# 5-Minute Demo Script

## 0:00-0:35 — Problem

“Full-stack incidents rarely live in one place. A UI symptom, an API error, a database log, and a recent config change may each tell only part of the story. On-call engineers lose time assembling that evidence, and quick AI answers often anchor on the loudest error. IncidentLens creates a verified, evidence-linked diagnosis while keeping production changes under human control.”

## 0:35-1:05 — Baseline

Show `python -m incident_lens.evaluate --system baseline`.

“Our fair baseline gets the same twelve cases and candidate causes. It uses keyword matching, similar to quick search-based triage. It reaches 7 out of 12, or 58.3%. It fails when a visible symptom is downstream of a less obvious cause.”

## 1:05-2:55 — Real execution

Open `data/cases/case_12.json`. In Postman, import the included collection and send `Analyze case 12 - deterministic`, or run:

```bash
python -m incident_lens.cli run data/cases/case_12.json
```

“Case 12 is deliberately challenging. Requests time out and the database reports acquisition failures, but the recent retry change and active connections indicate pool exhaustion. The Evidence Agent assigns stable IDs. The Diagnosis Agent scores every candidate using both support and contradiction. The Verification Agent checks that the leader explains at least two independent observations and has no unresolved critical contradiction. The Report Agent then gives the engineer a cited diagnosis, confidence, checks, remediation, rollback, and a human approval gate. It does not execute a change.”

Show the generated report and trajectory JSON.

Briefly show the optional `mode: llm` request, explaining that offline mode is used for fair reproducibility while the same evidence, verification, and safety contracts can run with a real model.

## 2:55-3:40 — Results

Run `python -m incident_lens.evaluate`.

“Across the exact same cases, IncidentLens reaches 12 out of 12. All diagnosis claims cite evidence, and no production action is automatic. The primary improvement is 41.7 percentage points in root-cause accuracy.”

## 3:40-4:30 — Changelog

Show the README changelog.

“Evidence normalization and contradiction scoring moved the ablation to 10 out of 12. The verification gate produced the largest gain, reaching 12. We also tried two diagnosis agents voting. It added steps but no accuracy, so we removed it.”

## 4:30-5:00 — Insight and reproduction

“Our hot take is that the most valuable extra agent is not another opinion; it is an agent allowed to reject the first answer. Anyone can reproduce the project with Python 3.11, no packages, network, or API keys. The repository includes exact commands, all synthetic cases, evaluation results, and trajectories.”
