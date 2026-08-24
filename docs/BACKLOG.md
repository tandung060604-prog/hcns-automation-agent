# Backlog

Project closeout date: `2026-08-24`. There are no READY tasks.

| Task | Final status | Evidence / reopening condition |
|---|---|---|
| FIVE-DOC-DEMO-GATE | DONE / PASS | Ten-case HTTP E2E is `10/10`; all five families route to Human Review. |
| FINAL-README-E2E-MENTOR-HANDOFF | DONE | Final README, report, state and standalone mentor HTML delivered. |
| CCCD | CLOSED / PAUSED | Reopen only with a separate owner, schedule, authorized independent corpus and the Gate in the archived closeout. |
| DATA-31-QUALITY | HOLD | Frozen at `104/109` strict and `108/109` accepted; no Ground Truth retune. |
| BENCH-5DOC-001 | PAUSED / DRAFT PREPARED | Inventory, grouping and `62/20/21` split are ready; private GT is not sealed. |
| BENCH-5DOC-001-REVIEW | PAUSED / NOT STARTED | Requires two different human reviewers outside Git. Historical prefills do not count. |
| BENCH-5DOC-002..004 | PAUSED / NOT RUN | Baseline, upgrade comparison and held-out evaluate-once remain unexecuted. |
| CLOUDFLARE-HANDOFF | BLOCKED | Open only after the private dataset Gate passes and owner merges the reviewed revision. |

## Final acceptance boundary

- Active allowlist: `LEAVE_REQUEST`, `OVERTIME_REQUEST`, `CV`,
  `EMPLOYMENT_CONTRACT`, `CERTIFICATE`.
- Human Review is mandatory; false auto-continue is `0`.
- No PII, raw OCR, private paths, DATA-31 artifact, GT or secret belongs in Git
  or the public demo.
- **Demo Gate: PASS. Private Dataset Gate: NOT MEASURED. Cloudflare: BLOCKED.
  Production Gate: HOLD.**

Historical task detail remains available through Git history and `docs/archive`.
