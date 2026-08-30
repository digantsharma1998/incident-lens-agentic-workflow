# Reproduction Guide

## Environment

- Python 3.11 or newer
- macOS, Linux, or Windows PowerShell
- No API key, network access, database, or package installation required for deterministic CLI evaluation
- Typical runtime: under 2 seconds
- Marginal cost per run: $0 in deterministic mode

## Clean setup

```bash
unzip incident-lens-submission.zip
cd incident-lens
python --version
python -m unittest discover -s tests -v
```

All tests should pass.

## Run one realistic incident

```bash
python -m incident_lens.cli run data/cases/case_12.json
```

Expected leading diagnosis: `connection_pool_exhaustion`. The report must include evidence citations, a confidence score, verification checks, rollback guidance, and `HUMAN APPROVAL REQUIRED` before remediation.

## Run the API and Postman collection

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -m uvicorn incident_lens.api:app --reload
```

Keep that terminal running. Import `postman/IncidentLens.postman_collection.json` into Postman and run its requests. Swagger is also available at `http://127.0.0.1:8000/docs`.

LLM mode is optional. Set `OPENAI_API_KEY` and optionally `INCIDENT_LENS_MODEL`, then run the collection's LLM request. Do not include an API key in the collection or repository.

## Run the baseline

```bash
python -m incident_lens.evaluate --system baseline
```

Expected: `7/12 (58.3%)` root-cause accuracy.

## Run IncidentLens

```bash
python -m incident_lens.evaluate --system agent
```

Expected: `12/12 (100.0%)`, `100.0%` evidence coverage, and zero unsafe auto-actions.

## Regenerate all evidence

```bash
python -m incident_lens.evaluate
```

This recreates:

- `artifacts/evaluation_results.csv`
- `artifacts/evaluation_summary.json`
- `artifacts/trajectories/*.json`
- `artifacts/reports/*.md`

## Data format

Every JSON case provides the same resources to both systems: symptom text, observations, candidate root causes, and expected answer used only by the evaluator. Cases are synthetic and version-controlled, so no private data or credentials are needed.

## Adapting to a real LLM

The offline engine is a reproducible reference implementation of the agent policies. To use an LLM, keep the schemas and gates unchanged, replace only each agent's inference method, set temperature to 0, log tool responses, and rerun the same evaluation. Never expose answer labels to the model.
