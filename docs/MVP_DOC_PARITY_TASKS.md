# MVP document parity — five-type Gate

Scope: Leave · OT · CV · probation Contract · IELTS

Goal: one safe flow for every active type: process → inspect → submit to HR →
preview/download source → Human Review.

## Gate checklist (2026-08-24)

| Check | Result |
|---|---:|
| Active types advertised by API | 5/5 |
| Synthetic cases processed | 10/10 |
| Correct classification | 10/10 |
| Submitted to HR review | 10/10 |
| Source download | 10/10 |
| Preview for non-DOCX cases | 6/6 |
| IELTS PNG classification regression | `CERTIFICATE` |
| Schema errors | 0 |
| False auto-continue | 0 |

## Completed work

1. [x] Lock the product/API allowlist to the five supported types.
2. [x] Keep DOCX source download and PDF/image preview behavior consistent.
3. [x] Give IELTS/band-score evidence priority as `CERTIFICATE`.
4. [x] Keep every demo workflow on Human Review.
5. [x] Add a ten-case regression across DOCX, PDF, JPG and PNG.
6. [x] Preserve Cloudflare/Vinext compatibility without deploying from this change.

**Demo Gate: PASS. Production Gate: HOLD.**
