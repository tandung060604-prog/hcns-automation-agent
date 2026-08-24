# Evaluation — five-document product

## Current decision

The active evaluation scope is Leave, OT, CV, probation Contract and IELTS.
All demo workflows require Human Review.

**Synthetic Demo Gate: PASS. Private Dataset Gate: NOT MEASURED. Cloudflare:
BLOCKED. Production Gate: HOLD.**

## Authorized dataset snapshot

The owner authorized local measurement of the private
`vinhris-document-ai-dataset` repository. Snapshot `2026-08-21`, commit
`94b8e50`, contains 103 active files; all 103 hashes match the manifest.

| Slice | Documents | Pages |
|---|---:|---:|
| DOCX native | 45 | 45 |
| PDF text native | 29 | 43 |
| PDF scan OCR | 14 | 28 |
| Image OCR | 15 | 15 |
| **Total** | **103** | **131** |

By family: Leave `15`, OT `15`, Contract `28`, CV `30`, IELTS `15`. The
dataset contains source documents and labels by directory, but no field Ground
Truth or OCR transcription. Therefore classification and operational metrics
can be measured immediately; field EM/CER/WER remain `NOT MEASURED` until a
sealed prediction-blind sidecar exists.

`BENCH-5DOC-001` preparation is complete: `74` source-equivalent business
groups are frozen into `62/20/21` documents with split digest
`sha256:8389827a...49bc585`. The private draft contains `1,307` field slots and
`43` OCR-page transcription slots, with `predictionsOpened=false`. It remains
`DRAFT` with zero confirmed fields/pages. Separate primary and secondary review
drafts exist outside Git; neither has an assigned reviewer. Baseline execution
is blocked until primary review, independent secondary review, reconciliation
and `verify --require-sealed` all pass.

Five development Contract sources have an exact SHA-256 match with previously
`CONFIRMED` historical Ground Truth and the same 14-field schema. Their 70
private values are prefilled as source-review suggestions only. Two matching
sources in validation/held-out are deliberately excluded; no historical or AI
prefill may alter an independent evaluation slice.

### Prediction-blind review workflow

Use `python -m scripts.review_five_doc_ground_truth` to run the local review
queue. Each role uses a distinct reviewer ID and private submission file. Both
reviewers confirm classification and independently transcribe every OCR page;
the primary reviews all `1,307` fields and the secondary reviews the preselected
`569` sensitive/ambiguous checks plus any field the primary flags ambiguous.
Prediction values are never returned by the review API.

`reconcile --seal` fails closed if a queue is incomplete, reviewer identities
match, source/split digests drift, or required values/transcriptions disagree.
Disagreement output contains identifiers only. Run the unchanged baseline only
after reconciliation and `prepare_five_doc_benchmark verify --require-sealed`.

## Demo Gate (2026-08-24)

The repository regression uses ten synthetic documents, two per active type,
covering DOCX, PDF, JPG and PNG without PII.

| Check | Result |
|---|---:|
| Process | 10/10 |
| Correct classification | 10/10 |
| HR submission | 10/10 |
| Source download | 10/10 |
| Preview for non-DOCX | 6/6 |
| IELTS PNG classification | `CERTIFICATE` |
| Schema errors | 0 |
| False auto-continue | 0 |

Leave and OT classification plus native required-field extraction are `100%`
on their synthetic Gate cases.

## Development quality evidence

DATA-31 Ground Truth and artifacts are unchanged. The latest locked aggregate
is `104/109` strict and `108/109` accepted; Contract `42/44`, CV `42/45`,
IELTS `20/20`; schema errors and sensitive false acceptances `0`.

This evidence is not a production promotion. Production remains blocked until
the fixed Gate reaches `105/109` strict and `109/109` accepted and a separately
authorized held-out corpus passes without parser/OCR regression.

## Measurement system

### Split and leakage control

Target split is development/validation/held-out `62/20/21`, stratified by
family and format. Before randomization, cluster exact/near-duplicate content
and cross-format versions of one business document; every cluster stays in one
split. Freeze the split manifest and SHA-256 before opening predictions.

Ground Truth lives outside Git. Every applicable field records `value`,
`notPresent` or `outOfScope`, provenance and reviewer status. A second reviewer
checks all sensitive/ambiguous fields plus at least 20% of remaining cases.
Report exact agreement for structured values and token-F1 agreement for long
text before sealing.

### Metrics

1. **Operational:** process success, classification accuracy/macro-F1,
   per-family precision/recall, confusion matrix, schema errors, source/preview,
   Human Review routing and false auto-continue.
2. **Extraction:** strict EM, accepted comparison, token F1 for long text,
   required/applicable presence, per-field precision/recall, hallucination and
   sensitive false acceptance.
3. **OCR-only:** CER, WER and field EM on the 43 OCR pages with independent
   transcription Ground Truth; never mix native pages into OCR accuracy.
4. **Calibration:** confidence reliability, risk-coverage curve and accepted
   precision at every proposed coverage level.
5. **Performance:** cold/warm p50/p95/p99 for intake, OCR, parser and total;
   peak RSS p95/p99; technical failure rate by source format.
6. **Statistics:** Wilson 95% CI for proportions; paired bootstrap 10,000
   samples for field metric deltas; McNemar test for paired classification.

### Cloudflare promotion Gate

| Gate | Required |
|---|---:|
| Process / classification | 103/103 |
| Source / non-DOCX preview | 103/103 and 58/58 |
| Human Review / false auto | 103/103 and 0 |
| Schema / sensitive false acceptance | 0 / 0 |
| Held-out strict / accepted | >=95% / >=99% |
| Strict per family | >=90% |
| Required-field presence | >=99% |
| OCR CER / WER | <=5% / <=10% |
| Warm OCR p95 / total p95 | <=20 s/page / <=30 s/document |
| RSS p95 | <=2 GB |
| Candidate regression | 0 at paired 95% CI |

The 21-case held-out set is evaluate-once. Failure in any safety, schema,
classification or regression Gate blocks Cloudflare regardless of aggregate
average.

## Upgrade and finetune order

1. Complete and seal the prepared five-family Ground Truth sidecar, including
   Leave/OT fields and OCR transcription.
2. Verify group-aware split and review independence with `--require-sealed`.
3. Run the unchanged baseline across all 103 documents; attribute every
   mismatch to classification, intake, OCR recognition, layout/ROI, parser,
   normalization/policy or annotation.
4. Fix native Leave/OT and native Contract/CV parser gaps before changing OCR.
5. Compare EasyOCR and Paddle profiles only on the fixed 43-page OCR subset;
   tune label crops/preprocessing on development and select on validation.
6. Finetune recognizer weights only if recognition errors remain the dominant
   residual and at least 1,000 transcribed line crops exist. The current 15
   IELTS images alone are insufficient for defensible finetuning.
7. Lock one candidate, replay all development/validation cases, then evaluate
   held-out once. Publish only aggregate metrics and versions.

## Evaluation protocol

1. Confirm corpus rights, retention and digest before prediction.
2. Seal Ground Truth without viewing predictions.
3. Run the pinned parser/OCR profile and record complete denominators.
4. Report strict, accepted, presence, classification, schema, sensitive false
   acceptance and Human Review routing separately.
5. Reject any candidate that regresses a locked slice or changes Ground Truth.
6. Store only aggregate evidence in Git; keep source, OCR and field-level PII
   in the approved private data root.
