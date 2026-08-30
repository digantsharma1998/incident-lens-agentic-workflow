# IncidentLens Report: case_09

## Symptom

Workers process the same message more than once

## Verified diagnosis

**Consumer is not idempotent under at-least-once delivery** — confidence 85%. Supported by [E1], [E2], [E3]. Verification status: PASS.

## Diagnostic checks

1. Replay one message ID twice in a sandbox

## Proposed remediation

Add an idempotency key and transactional inbox record.

**HUMAN APPROVAL REQUIRED:** A qualified engineer must validate the diagnosis and approve any production change.

## Rollback

Disable the new consumer and replay from checkpoint.
