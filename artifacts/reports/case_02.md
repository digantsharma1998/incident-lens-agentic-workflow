# IncidentLens Report: case_02

## Symptom

POST returns 422 for a newly added form field

## Verified diagnosis

**Frontend/backend schema mismatch** — confidence 75%. Supported by [E1], [E2]. Verification status: PASS.

## Diagnostic checks

1. Compare generated TypeScript type with OpenAPI schema

## Proposed remediation

Align the field type and add contract tests.

**HUMAN APPROVAL REQUIRED:** A qualified engineer must validate the diagnosis and approve any production change.

## Rollback

Remove the new field behind its feature flag.
