# Project State

Current milestone: Camunda SLA timeout for reupload / FinalHR
Checkpoint task: `CAMUNDA-UPLOADAGAIN-FINALHR-SLA-5M`
Next action: smoke a REQUEST_REUPLOAD case and confirm Cockpit ends after ~5 minutes
Archive: `docs/archive/PROJECT_STATE_HISTORY_2026-08-20.md`

## Verified current result

- BPMN `hr_document_agent_mvp_v2` versionTag `2.5.0-shadow` (deployed local v16):
  `UploadAgainSla` / `FinalHRSla` = `PT5M` → reject → `NotifyRejected` → end.
- Ending process (incl. SLA reject) does **not** delete private-storage files,
  OCR text, or result references; Camunda only holds opaque refs + history TTL 30d.
- Asset contract tests: `tests.test_camunda_assets` OK.

## Residual / notes

- Only **new** process instances use v16; old instances keep prior definition.
- Technical OCR incidents (`retries=0`) are outside this SLA path.
- UX still should complete `UploadAgain` from dashboard; SLA is safety net.
