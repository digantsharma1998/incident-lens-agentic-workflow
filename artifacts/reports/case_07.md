# IncidentLens Report: case_07

## Symptom

Newest records sometimes disappear from paginated results

## Verified diagnosis

**Non-deterministic pagination ordering** — confidence 85%. Supported by [E1], [E2], [E3]. Verification status: PASS.

## Diagnostic checks

1. Add ID as a tie-breaker and repeat boundaries

## Proposed remediation

Use deterministic keyset pagination over created_at and ID.

**HUMAN APPROVAL REQUIRED:** A qualified engineer must validate the diagnosis and approve any production change.

## Rollback

Restore offset query.
