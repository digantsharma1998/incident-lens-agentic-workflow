# IncidentLens Report: case_08

## Symptom

Deployment is healthy but new API route returns 404

## Verified diagnosis

**Router was not registered** — confidence 75%. Supported by [E1], [E2]. Verification status: PASS.

## Diagnostic checks

1. Inspect app.include_router calls

## Proposed remediation

Register the router and add a route-presence test.

**HUMAN APPROVAL REQUIRED:** A qualified engineer must validate the diagnosis and approve any production change.

## Rollback

Revert router registration.
