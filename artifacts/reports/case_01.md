# IncidentLens Report: case_01

## Symptom

Dashboard shows stale data after navigation

## Verified diagnosis

**Frontend query cache is not invalidated** — confidence 75%. Supported by [E1], [E2]. Verification status: PASS.

## Diagnostic checks

1. Inspect query staleTime and navigation lifecycle
2. Invalidate the dashboard key on successful mutation

## Proposed remediation

Invalidate or refetch the dashboard query when the route becomes active.

**HUMAN APPROVAL REQUIRED:** A qualified engineer must validate the diagnosis and approve any production change.

## Rollback

Restore the previous query-client configuration.
