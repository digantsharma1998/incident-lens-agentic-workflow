# IncidentLens Report: case_12

## Symptom

Requests time out and logs show database connection acquisition failures

## Verified diagnosis

**Connection pool exhaustion amplified by retries** — confidence 85%. Supported by [E1], [E2], [E4]. Verification status: PASS.

## Diagnostic checks

1. Graph pool wait time against retry concurrency
2. Restore retry count to one in a sandbox and load test

## Proposed remediation

Cap retries with exponential backoff and right-size the pool after load testing.

**HUMAN APPROVAL REQUIRED:** A qualified engineer must validate the diagnosis and approve any production change.

## Rollback

Restore the previous retry and pool configuration.
