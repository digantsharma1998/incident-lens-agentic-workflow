# IncidentLens Report: case_04

## Symptom

Users intermittently receive 401 after token refresh

## Verified diagnosis

**Token refresh race condition** — confidence 75%. Supported by [E1], [E2]. Verification status: PASS.

## Diagnostic checks

1. Trace refresh request ordering

## Proposed remediation

Use a single-flight refresh promise and reject stale responses.

**HUMAN APPROVAL REQUIRED:** A qualified engineer must validate the diagnosis and approve any production change.

## Rollback

Restore prior auth client.
