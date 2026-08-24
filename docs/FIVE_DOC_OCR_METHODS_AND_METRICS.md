# OCR methods and metrics — five-document product

## Current flow

```text
Upload → safety checks → native text extraction OR local OCR
       → five-type template detection → field extraction → Human Review
```

- Leave/OT DOCX and text PDFs prefer native parsers.
- CV/Contract prefer structured parsers; in-scope scans use local OCR.
- IELTS PDF/images use local OCR and layout/label anchors.
- EasyOCR is the measured active profile; PaddleOCR is the rollback.
- The default demo uses no cloud OCR.

## Required metrics

| Metric | Meaning |
|---|---|
| Strict exact | Exact comparison after locked normalization |
| Accepted | Approved presentation-only differences |
| Presence | Applicable fields with a prediction |
| Classification | Correct type inside the allowlist |
| Schema errors | Must equal 0 |
| Sensitive false acceptance | Must equal 0 |
| False auto-continue | Must equal 0 |

Accepted does not replace strict exact. Development metrics do not establish
production readiness without an independent authorized held-out corpus.

## Locked Gate

- DATA-31: `104/109` strict, `108/109` accepted.
- Contract `42/44`, CV `42/45`, IELTS `20/20` strict.
- Schema errors `0`; sensitive false acceptances `0`.
- Leave/OT synthetic native classification and required fields `100%`.
- Five-type smoke: `10/10` process, classification, HR submission and source;
  preview `6/6` non-DOCX.

**Demo Gate: PASS. Production Gate: HOLD.** Production requires at least
`105/109` strict and `109/109` accepted plus independent held-out evidence.

## Evaluation discipline

Freeze corpus/manifest and Ground Truth before prediction. Do not tune from a
single private document, edit Ground Truth to fit parser output, or commit raw
OCR/PII. Each comparison identifies parser/OCR versions, scope, denominator,
manual-review policy and whether the run is development or held-out.
