# Model Guide — five-document product

## Product boundary

The active registry contains exactly five document types: Leave, OT, CV,
probation Contract and IELTS. Native parsing is preferred for DOCX and PDF
with embedded text. Images and scanned PDFs inside this allowlist use local OCR.

## OCR policy

- `auto` selects an installed local backend; the verified runtime prefers
  EasyOCR and keeps PaddleOCR as the documented rollback.
- OCR output is evidence for Human Review, never a final business decision.
- IELTS markers such as `IELTS`, `test report form` and `overall band score`
  identify `CERTIFICATE`; unrelated identity-like noise must not override them.
- Filename and extension never decide the business type.
- Ground Truth, raw OCR, model weights and private corpus artifacts remain
  outside Git.

## Promotion rules

Every runtime change must pass the fixed development corpus without modifying
Ground Truth, then pass an independently authorized held-out gate. Report
strict exact, accepted comparison, field presence, classification, schema
errors, sensitive false acceptance and false auto-continue separately.

Current DATA-31 development evidence is frozen at:

| Slice | Strict | Accepted |
|---|---:|---:|
| Contract | 42/44 | — |
| CV | 42/45 | — |
| IELTS | 20/20 | 20/20 |
| Total | 104/109 | 108/109 |

Schema errors and sensitive false acceptances are `0`. This is development
evidence only. **Demo Gate: PASS. Production Gate: HOLD.**

## Runtime checks

Keep every five-type demo workflow in `MANUAL_REVIEW`. A new OCR backend,
preprocessing profile, crop rule or parser version is promoted only when it
improves the declared metric without regression and stays within measured
latency/memory limits.
