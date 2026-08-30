# IncidentLens Report: case_05

## Symptom

Chart doubles every value after enabling live updates

## Verified diagnosis

**Missing frontend listener cleanup** — confidence 75%. Supported by [E1], [E2]. Verification status: PASS.

## Diagnostic checks

1. Inspect effect cleanup and listener counts

## Proposed remediation

Return a cleanup function and make subscription idempotent.

**HUMAN APPROVAL REQUIRED:** A qualified engineer must validate the diagnosis and approve any production change.

## Rollback

Disable live updates.
