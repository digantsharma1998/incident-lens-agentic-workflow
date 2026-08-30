# IncidentLens Report: case_11

## Symptom

A feature flag is enabled but only some pods serve the feature

## Verified diagnosis

**Runtime configuration drift across pods** — confidence 75%. Supported by [E1], [E2]. Verification status: PASS.

## Diagnostic checks

1. Compare resolved configuration fingerprints per pod

## Proposed remediation

Roll pods with one immutable configuration version.

**HUMAN APPROVAL REQUIRED:** A qualified engineer must validate the diagnosis and approve any production change.

## Rollback

Roll back to the prior consistent configuration.
