# IncidentLens Report: case_03

## Symptom

API latency spikes only on filtered searches

## Verified diagnosis

**Missing composite database index** — confidence 75%. Supported by [E1], [E3]. Verification status: PASS.

## Diagnostic checks

1. Run EXPLAIN ANALYZE with production-like cardinality

## Proposed remediation

Add a reviewed composite index concurrently.

**HUMAN APPROVAL REQUIRED:** A qualified engineer must validate the diagnosis and approve any production change.

## Rollback

Drop the new index concurrently.
