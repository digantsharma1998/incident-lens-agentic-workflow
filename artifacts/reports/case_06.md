# IncidentLens Report: case_06

## Symptom

File download succeeds locally but returns 403 in cloud

## Verified diagnosis

**Cloud IAM policy missing object permission** — confidence 75%. Supported by [E1], [E2]. Verification status: PASS.

## Diagnostic checks

1. Simulate the role policy for the exact ARN

## Proposed remediation

Grant least-privilege GetObject access to the export prefix.

**HUMAN APPROVAL REQUIRED:** A qualified engineer must validate the diagnosis and approve any production change.

## Rollback

Remove the added policy statement.
