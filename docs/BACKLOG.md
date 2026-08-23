# Backlog

## ALG-003 / DATA-31 — IMPLEMENTED / QUALITY HOLD (2026-08-18)

Canonical parser `structured-hr/family-layout/2.1.1` recovers numbered Contract
labels, split dates, separated identity numbers, professional job-title labels,
multiline workplace text and the observed weekly-hours OCR separator error. The
authorized Contract reaches `14/14` fields present, `13/14` strict and `14/14`
accepted under Template-first + EasyOCR `vi-greedy`; manual review remains
mandatory. Private DATA-31 was sealed before prediction with 13 documents and
126 fields, but its latest valid canonical replay (v2) reached only `59/126` strict and `64/126`
accepted. It is not promoted, localhost remains on immutable DATA-29, and
CAM-001 remains blocked.

## PDF-001A-HIRES-SCAN-GATE — DONE / NOT PROMOTED (2026-08-18)

On one authorized DATA-29 PDF_SCAN, EasyOCR 1.7.2 `vi-greedy` with parser
`structured-hr/family-layout/2.1.1` was measured with one cold and 30 warm
isolated samples per profile. Baseline 150 DPI / 1280 canvas scored `9/10`
strict and `10/10` accepted; warm total p95 was `12.500 s` and RSS p95
`1.266 GB`. Hires 200 DPI / 2560 canvas scored `8/10` strict and `10/10`
accepted; warm total p95 was `50.657 s` and RSS p95 `3.485 GB`. Both completed
without failure and retained manual review. Candidate quality regressed and
resource cost increased, so the product profile remains 150/1280.

## PDF-001B-SCAN-PROFILE-RECOVERY — DONE / NOT PROMOTED (2026-08-18)

The bounded `content-roi-autocontrast-v1` profile was implemented for
benchmark-only review. On the authorized Contract, the default profile scored
`14/14` present, `13/14` strict and `14/14` accepted; the candidate scored
`13/14` present, `10/14` strict and `12/14` accepted. Both remained
`MANUAL_REVIEW`. The candidate is rejected for quality regression; the product
remains at 150 DPI / 1280 / `none`. One duplicated isolated benchmark was
discarded and is not evidence.

## PDF-001C-SCAN-COHORT-EXPANSION — QUALITY HOLD (2026-08-18)

The private cohort contains 7 authorized PDF scans and 98 fields. Baseline
150/1280/`none` reached `96/98` present, `67/98` strict and `82/98` accepted;
all 7 remained manual review. The 14 DOCX and 7 native PDF controls processed
without technical errors. Scan p95/RAM was not measured because the long run
was stopped before completion; no partial evidence is used.

## ALG-004-CONTRACT-SCAN-ERROR-ANALYSIS — DONE / QUALITY HOLD (2026-08-18)

Private replay reproduced all 31 strict mismatches and classified them as
`15` normalization/policy-accepted, `10` parser boundary, `6` OCR recognition
and `0` Ground Truth review. The accepted group contains 7 full-token-coverage
cases and 8 over-extractions. The report is aggregate-only; no OCR profile or
product route changed.

## ALG-005-CONTRACT-SCAN-PARSER-RECOVERY — DONE / QUALITY HOLD (2026-08-18)

Parser `2.1.2` fixes the confirmed OCR label and salary boundaries with
synthetic regression coverage. The 7-scan replay reached `98/98` present,
`69/98` strict and `84/98` accepted, with zero technical errors and mandatory
manual review. Four competing job-title labels remain intentionally unresolved
because role precedence regresses the authorized Contract 23; no OCR profile
was changed.

## ALG-006-CONTRACT-JOB-TITLE-POLICY — DONE / QUALITY HOLD (2026-08-19)

Pinned one canonical mapping: prefer `Chức danh chuyên môn`; use
`Chức vụ/Vị trí` only when the professional-title value is missing. Parser and
manifest are `2.1.3`; synthetic policy regression passed. The private replay
remained `98/98` present, `69/98` strict, `84/98` accepted, 0 technical errors
and 7/7 manual review. No document-specific exception or OCR profile changed.
CAM-001 remains blocked because the scan strict gate is below 80% and DATA-31
is below its gate.

## PDF-001D-SCAN-OCR-RECOVERY — DONE / QUALITY HOLD (2026-08-19)

Parser `2.1.4` repairs the observed allowance-label/unit, employer-token and
person-name OCR variants without private values or document-specific branches.
The seven-scan replay improved `69/98` → `78/98` strict and `84/98` → `93/98`
accepted; OCR-recognition mismatches fell `10` → `0`, with 0/7 technical errors
and 7/7 manual review. EasyOCR `vi-greedy` 150/1280/`none` remains active;
beamsearch, `vi-en` and ROI were not promoted. One job-title item remains a
policy/role-title Ground Truth conflict, so CAM-001 stays blocked.

## PDF-001E-CONTRACT-JOB-TITLE-RECONCILIATION — DONE / QUALITY HOLD (2026-08-19)

Reconcile the locked professional-title precedence with the cohort's role-title
Ground Truth using an independent review and non-regression gate. Do not add a
document-specific exception or change the product route before evidence shows
an improvement on the fixed cohort and no Contract 23 regression.

The aggregate-only counterfactual report is private at
`D:\document_ai_hr_dataset\.reviews\PDF-001C\pdf001e-job-title-policy.json`.
Professional-first remains `78/98` strict and `93/98` accepted. Role-first
reaches `77/98` strict and `98/98` accepted but loses Contract 23 strict exact;
no role-first case wins strict exact. No parser, Ground Truth or product-route
change is promoted.

## PDF-001F-INDEPENDENT-ROLE-TITLE-GT-REVIEW — DONE / DECISION HOLD (2026-08-19)

The five conflict PDFs were visually reviewed. All contain both legitimate
title labels; Ground Truth selects the role title in `5/5`, while Contract 23
selects the professional title. This is a schema/label-policy conflict, not an
OCR or missing-data error. No parser, Ground Truth or route change is promoted.
Aggregate-only evidence is private at
`D:\document_ai_hr_dataset\.reviews\PDF-001F\pdf001f-independent-business-review.json`.

## PDF-001G-JOB-TITLE-SCHEMA-DECISION — DONE / VALIDATION HOLD (2026-08-19)

Accepted separate `professional_title` and `role_title` fields. Runtime
`job_title` maps to `role_title` for HR/Camunda; Contract 23 keeps historical
professional-title parity in the new field. Contract template `2.1`, schema
`2.1.0`, parser `2.2.0`; private replay is `97/98` present, `82/98` strict,
`96/98` accepted, 0 technical errors and 7/7 manual review. Historical
DATA-29/DATA-31 reports are unchanged and CAM-001 remains blocked.

## PDF-001H-DATA-31-SCHEMA-REPLAY — DONE / QUALITY HOLD (2026-08-19)

DATA-31 was replayed privately through the promoted Template-first + EasyOCR
service with the additive title schema and frozen 126-field comparator. The
current result is `97/126` present, `55/126` strict and `60/126` accepted, with
`schemaErrors=0`. Title checks are professional `4/4`, role `1/4`, runtime
`job_title` → `role_title` `4/4`, and Contract 23 parity `PASS`.

The required gate is `121/126` strict and `126/126` accepted, so the decision is
`HOLD`. Ground Truth and historical DATA-29/DATA-31 reports were not rewritten;
prediction/report/summary remain private outside Git. CAM-001 remains blocked.

## PDF-001I-DATA31-QUALITY-RECOVERY — DONE / QUALITY HOLD (2026-08-19)

Parser `structured-hr/family-layout/2.2.1` adds general IELTS recovery for
inline labels, embedded form numbers, inline band scores and dates inside OCR
blocks. Synthetic regression passed. Private DATA-31 replay reached `111/126`
present, `58/126` strict and `63/126` accepted, with `schemaErrors=0`.

Aggregate diagnoses are 38 prediction-for-absent-GT fields, 17 recognized
parser mismatches, 3 parser-missed, 2 OCR-not-recognized and 3 below-80%
partials. The remaining IELTS identifier/type semantics and sparse Contract/CV
Ground Truth require a schema/coverage decision; no speculative parser mapping
was promoted. GT coverage is `78/126` populated and `48/126` empty; CAM-001
remains blocked.

## PDF-001J-DATA31-SCHEMA-COVERAGE-DECISION — DONE / PRIVATE COMPLETE

The localhost DATA-31 coverage tab is implemented against the authorized
private corpus. It shows all 13 real documents, the 48 missing Ground Truth
slots, the source preview, and a per-field choice between entering Ground Truth
and `OUT_OF_SCOPE`. IELTS semantics are shown as a locked reference; all four
IELTS cases currently have no missing Ground Truth.

The UI writes only a private `coverage-decision.json` overlay and does not
rewrite the SEALED Ground Truth or historical reports. The owner completed
`48/48` decisions: `31` Ground Truth values and `17` `OUT_OF_SCOPE` fields.
The fixed-126 replay remains available as historical evidence; the next gate
uses the active scope only.

## DATA-31-SCOPE-AWARE-REPLAY — DONE / QUALITY HOLD

The replay runner now applies the private overlay in memory, validates case and
source identity, preserves the complete prediction schema, and excludes
`OUT_OF_SCOPE` fields from matching and denominators per case. The active scope
is `109` fields; the preserved strict ratio requires `105/109` and accepted
requires `109/109`. Scope-aware evaluation reached `72/109` strict and `80/109`
accepted with `schemaErrors=0`, so the gate is `HOLD`. The existing private
prediction uses Template-first + EasyOCR parser `2.2.1`; a fresh OCR rerun was
`NOT MEASURED` because EasyOCR warm-up exited before writing a new artifact.
CAM-001 remains blocked and no production side effect is enabled.

## DATA-31-QUALITY-RECOVERY-R2 — DONE / QUALITY HOLD (2026-08-20)

Aggregate-only analysis confirmed `37` strict mismatches across the active
scope: Contract `13`, CV `7`, IELTS `17`. A fresh private replay of all `13`
documents through Template-first + EasyOCR parser `2.2.2` completed with
`72/109` strict, `80/109` accepted and `schemaErrors=0`. No document-specific
parser rule was promoted; Ground Truth, historical reports and Camunda remain
unchanged. CAM-001 stays blocked until the `105/109` and `109/109` gates pass.

## DATA-31-QUALITY-RECOVERY-R2-FINAL — DONE / QUALITY HOLD (2026-08-20)

Parser `structured-hr/family-layout/2.2.4` now has only general recovery rules
for multi-word IELTS name labels, Form Number decoys, employee-party title
boundaries, printed certificate type, grouped score rows and Vietnamese written
dates. The private overlay records 12 confirmed IELTS semantic values without
rewriting sealed Ground Truth. The final 13-document replay is `86/109` strict,
`94/109` accepted, `105/109` present and `schemaErrors=0`; the required
`105/109` + `109/109` gate is `HOLD`. CAM-001 remains blocked.

## DATA-31-RESIDUAL-STRICT-AUDIT — DONE / QUALITY HOLD (2026-08-20)

The 15 rejected strict residuals are classified without changing code or
Ground Truth: Contract `6` (role-title policy, native label/GT boundaries and
one scan OCR case), CV `3` (native presentation/field boundaries and one scan
objective-versus-role schema case), IELTS `6` (TRF/Form Number OCR, recipient
OCR and overall-score OCR). A private EasyOCR `canvas_size=2560` diagnostic
raised the IELTS slice from `14/20` to `15/20` exact and `20/20` present, but it
does not pass the full DATA-31 gate and is not promoted. CAM-001 stays blocked.

Next READY task: `DATA-31-IELTS-OCR-CROP-GATE`, requiring private crop-level
evidence, p95/RAM measurement and a full 13-document replay before any runtime
profile promotion.

## DATA-31-IELTS-OCR-RECOVERY-R3 — DONE / QUALITY HOLD (2026-08-20)

Parser `structured-hr/family-layout/2.2.5` now recovers the labelled IELTS
TRF/Form Number with conservative structural OCR repair, using the same-form
Candidate Number only as evidence. Synthetic parser/version/OCR tests passed.
The fresh private 13-document replay reached `90/109` strict, `98/109`
accepted and `105/109` present, with zero schema errors and zero parser
regressions. IELTS improved to `18/20` strict; one family name and one Overall
Band remain unrecognized by the default 1280 EasyOCR pass. A 2560 direct probe
recovered the Overall score once but is not promoted or used as gate evidence.
CAM-001 remains blocked until `105/109 strict` and `109/109 accepted` both pass.

## DATA-31-QUALITY-RECOVERY-R4 — DONE / QUALITY HOLD (2026-08-20)

Parser `structured-hr/family-layout/2.2.6` and bounded `label-crop-v1` recovery
in the existing EasyOCR adapter cleared the
IELTS residuals without a full-document second pass. The fresh private replay
reached `93/109` strict, `100/109` accepted and `106/109` present, with zero
schema errors, parser regressions and sensitive false acceptances. Family totals
are Contract `34/44`, CV `39/45` and IELTS `20/20`. The DATA-31 gate remains
HOLD; CAM-001 remains blocked.

Next READY task: `DATA-31-QUALITY-RECOVERY-R5`.

## DATA-31-QUALITY-RECOVERY-R5 — DONE / QUALITY HOLD (2026-08-21)

Parser `structured-hr/family-layout/2.2.7` keeps multi-line CV objective
narratives intact when the text carries general career-intent markers. The
change is general and synthetic-tested; no Contract title/field-boundary
policy, Ground Truth, OCR engine or DATA-29 artifact was changed. The private
13-document replay reached `93/109` strict, `101/109` accepted and `106/109`
present, with zero schema errors, parser regressions and sensitive false
acceptances. Contract remains `34/44`, CV `39/45` and IELTS `20/20` exact.
The required `105/109` + `109/109` gate is still `HOLD`; CAM-001 remains
blocked.

Next READY task: `DATA-31-QUALITY-RECOVERY-R6`, requiring Product/HR decisions
for the remaining Contract/CV semantic and Ground Truth boundary differences
before another parser change.

## DATA-31-QUALITY-RECOVERY-R7 — DONE / QUALITY HOLD (2026-08-21)

Parser `structured-hr/family-layout/2.2.8` now uses a general
`role_title`-first, `professional_title`-fallback rule and preserves an
unlabelled `Phần mềm` CV skill prefix. Private replay reached `104/109`
strict, `108/109` accepted and `109/109` present; Contract `42/44`, CV `42/45`
and IELTS `20/20` exact. One dual-title Contract remains a Ground Truth
boundary conflict; four long-field differences remain accepted manual-review
partials. CAM-001 remains blocked.

Evidence: private `D:\document_ai_hr_dataset\.reviews\DATA-31\` artifacts
`prediction-r7-20260821.json`, `report-r7-20260821.json` and
`summary-r7-20260821.json`. Targeted validation: `113 passed`; template
version governance, compile, diff-check and LongRun state passed. No commit,
push or PR.

R8 was resolved in the 2026-08-23 checkpoint below; the quality gate and
CAM-001 hold remain unchanged.

## DATA-31-QUALITY-RECOVERY-R8 — DONE / QUALITY HOLD (2026-08-23)

Product/HR decision A is recorded: keep `job_title` role-first for HR/Camunda
downstream, preserve `professional_title` and `role_title` as separate
additive Contract fields, and treat the remaining sealed Ground Truth
professional-title match as a product-boundary/manual-review case. Do not
rewrite Ground Truth or add a document-specific parser exception.

The existing parser `structured-hr/family-layout/2.2.8` and title-policy tests
already implement this decision. No runtime code, OCR policy or private
evidence changed in R8. DATA-31 remains `104/109` strict and `108/109`
accepted; CAM-001 stays blocked until its independent quality gates pass.

## DATA-31-QUALITY-RECOVERY-R6 — DONE / QUALITY HOLD (2026-08-21)

Product/HR confirmed the R6 semantic and Ground Truth-boundary policy. Matching
policy `2.1.0` now ignores approved presentation differences without changing
the parser or sealed Ground Truth. One independently verified CV name correction
was added only to the private overlay. Full replay reached `100/109` strict,
`105/109` accepted and `106/109` present; Contract `39/44`, CV `41/45` and
IELTS `20/20` exact. The gate remains `HOLD` because strict requires `105/109`
and accepted requires `109/109`. CAM-001 remains blocked.

Next READY task: `DATA-31-QUALITY-RECOVERY-R7`, requiring an explicit decision
whether the role-only title ADR may be superseded; otherwise the four missing
Contract `job_title` fields remain manual-review quality debt.

## DATA-31-IELTS-OCR-CROP-GATE — DONE / NOT PROMOTED (2026-08-20)

The fresh private IELTS baseline at EasyOCR `canvas=1280`, `mag=1.3`,
`preprocess=none` reached `18/20` strict, `18/20` accepted and `19/20`
present, with `30/30` warm runs completed. Warm p95 was `18.800 s` total,
`17.994 s` OCR and `1.263 GB` RSS. The `canvas=2560` candidate produced no
aggregate report after more than ten minutes and exceeded `2.2 GB` observed
RSS, so it was stopped and not promoted. CAM-001 remains blocked.

Next READY task: `DATA-31-QUALITY-RECOVERY-R4`.

## PDF-001 — DONE / VERIFIED / LOCAL HOLD (2026-08-14)

PDF scan intake now classifies page content as native, scan or mixed. Mixed PDFs
are routed through the bounded scan/manual-review path so an image page is not
silently lost. PyMuPDF rasterization is consumed page-by-page, and the canonical
EasyOCR adapter uses `canvas_size=1280` and `mag_ratio=1.3`, the settings already
verified by the ALG-002 replay.

The authorized DATA-29 PDF gate completed one cold plus 30 warm isolated samples
without failure. Warm total p50/p95 is `9.378/12.532 s`; OCR p50/p95 is
`7.918/10.945 s`; peak RSS p95 is `1.694 GB`. The real PDF_SCAN case scored
`9/10` exact required fields (`90%`), `10/10` accepted, `9/9` applicable fields
present, and remained `MANUAL_REVIEW`. Native/scan/mixed classification is
covered by parser tests; the authorized corpus contained 2 native and 1 scan
PDF, while mixed was verified with a PII-free regression fixture. Aggregate
artifacts remain outside Git; promotion is still disabled.

## ALG-002 — DONE / VERIFIED (2026-08-14)

Template-first upload and DATA-29 now call one Contract/CV/IELTS parser,
`structured-hr/family-layout/2.1.0`. The full authorized DATA-29 replay uses
EasyOCR offline with the local VietOCR configuration and Paddle only for the
IELTS OCR branch. It reproduced `107/112` strict and `112/112` accepted under
matching policy `2.0.0`: Contract `42/42`, CV `45/50`, IELTS `20/20`.
The replay produced 12 documents (`3` Contract, `5` CV, `4` IELTS), no schema
errors, no parser regressions, no sensitive false acceptance and no raw report
artifact in Git. The report remains `HOLD` because promotion is intentionally
disabled; this is a quality replay result, not a production promotion.

## IELTS-OCR-001 — DONE / CLOSED (2026-08-14)

Restored reproducible offline execution without modifying the private corpus:
the broken EasyOCR venv is no longer used as the parent runtime, private
site-packages are isolated to the EasyOCR child, local VietOCR `base.yml` and
`vgg-seq2seq.yml` are loaded explicitly, and CV skill sections bypass noisy
VietOCR line replacement while other narrative lines remain refined. The full
replay completed without a crash or residual replay process. Generated
prediction/report/marker files remain in local Temp only.

## PERF-001-STAGE-TIMING — DONE / LOCAL HOLD (2026-08-13)

Safe stage timing and a resumable aggregate-only runner are implemented. One
cold plus 30 warm DATA-29 runs completed for DOCX, PDF text, PDF scan and image.
Native p95 is below `0.3 s`; image p95 is `28.5 s` and the pre-PDF-001 PDF scan
p95 was `67.5 s`.
Camunda timing smoke passed, but its p50/p95 is `NOT_MEASURED` to avoid creating
31 pending review cases. Quality remains DATA-29 `107/112` strict and `112/112`
accepted. PDF-001A is complete and not promoted; PDF-001B is the next candidate.
CCCD, Contract-image expansion and CAM-001 remain closed.


## M5-CAM-009-THREE-FAMILY-LOCAL-SHADOW-E2E — IN PROGRESS (2026-08-13)

Localhost bridge and status UI now support CV, probation contract and IELTS with
opaque UUID/scalar-only variables and mandatory Human Review. DATA-29 Explorer
shows the full 3/5/4 corpus and no longer mixes upload-session history. Remaining
live Camunda 7.13 acceptance has completed for one authorized CV and one
authorized IELTS upload with Human Review, zero incidents and simulated side
effects. The remaining acceptance item is one user-uploaded probation contract;
DATA-29 must not be substituted. Production pilot, real side effects and metric
promotion remain closed.

## FINAL-PROJECT-CHECKPOINT - DONE (2026-08-11)

PR #30 is merged at `14b78bc`; the final docs checkpoint is `77d47d6`, with
post-merge CI and Pages successful. Main is
clean/synchronized, localhost shows M5-CAM-007 `PASS · READ-ONLY`, and the
optional unconfigured M5-CAM-002 panel is hidden. Workstream is closed without
new data, gate changes, GroundTruth/evaluate-once changes, or effectful Camunda.

## M5-CAM-008-UI-STATUS-CLEANUP - DONE / LOCAL (2026-08-11)

Hide the optional M5-CAM-002 panel when its report is not configured, while
keeping unexpected runtime errors visible. M5-CAM-007 remains the authoritative
read-only smoke status.

## M5-CAM-007-LOCALHOST-UI-READ-ONLY-SMOKE-AGGREGATE - DONE / PASS (2026-08-11)

Added a GET-only aggregate panel for the existing M5-CAM-006 Phase15 bridge smoke
report. The panel exposes only safe counters and safety flags; POST/DELETE are
blocked, `promotionAllowed=false`, and no GroundTruth/evaluate-once, Camunda,
HRIS, notification, or real-cohort action is available. No raw or private artifact
was added to Git or cloud.

## M5-CAM-006-LOCALHOST-API-BRIDGE-READ-ONLY-SMOKE — DONE / PASS (2026-08-11)

Đã kiểm tra GET localhost `/user/phase15-business` → Phase15 bridge bằng hai
fixture synthetic. Scalar/opaque-only, MANUAL_REVIEW và auto-continue false đều
pass; không POST, không start Camunda, không side effect và không mở real cohort.

## M5-CAM-005-SCALAR-OPAQUE-HANDOFF-CONTRACT-REGRESSION — DONE / PASS (2026-08-11)

Đã khóa regression API fixture synthetic → Phase15 bridge → Camunda boundary
bằng hai fixture leave/overtime. Scalar/opaque-only, MANUAL_REVIEW và
`autoContinueEnabled=false` đều pass; `7/7` field/OCR/path/raw payload bị từ
chối, idempotency và schema whitelist pass. Không start process, không side
effect, không mở real cohort.

## M5-CAM-004-SYNTHETIC-MANUAL-REVIEW-REHEARSAL — DONE / PASS (2026-08-11)

Hai fixture synthetic leave/overtime đã chạy qua Camunda local review-first;
scalar/opaque-reference handoff, MANUAL_REVIEW, idempotency và rollback gates
đều pass. Không có real cohort hoặc side effect.

## M5-CAM-003-POST-MERGE-LOCALHOST-ACCEPTANCE — DONE / PASS (2026-08-10)

Đã xác nhận `main` sau merge PR #24, API shadow aggregate-only và panel
localhost. Safety gates pass; không mở Camunda effectful hoặc real cohort.

## M5-CAM-002-UI-ONLY-LOCAL — DONE / LOCAL HOLD (2026-08-10)

Đã thêm panel localhost và read-only API route cho aggregate-only M5 shadow
report. UI chỉ hiển thị manual-review/safety counters; raw values, Camunda,
HRIS/notification và real cohort vẫn bị khóa.

## M5-CAM-001D-LOCAL-SHADOW-REVIEW-ONLY — DONE / LOCAL HOLD (2026-08-10)

Projection-only review đã kiểm tra 70 record private hiện có bằng opaque
reference/scalar variables. Tất cả giữ `MANUAL_REVIEW`; idempotency, raw
exposure, auto-continue, process start và side effect đều bằng 0. Không đọc
Ground Truth/evaluate-once và không cho phép promotion. Báo cáo aggregate-only
ở private root, không commit raw artifact.

## DATA-30B-LOCAL-BENCHMARK-METRIC-CHECKPOINT — REVIEW (2026-08-10)

The localhost benchmark cards now load the sealed DATA-29 development
aggregate: Contract `42/42`, CV `45/50`, IELTS `20/20` strict, with accepted
reported separately. They show benchmark counts `3/5/4` and local prediction-
only counts `30/30/10`; prediction-only records never contribute to metrics.
DATA-17 and DATA-24 remain immutable. No new data, GroundTruth rerun or
evaluate-once was performed. Commit `8756678` is pushed to PR #22 and CI run
`31392937914` passed Python 3.10, Python 3.12 and OCR Lab Web.

## DATA-30A-LOCAL-PRIVATE-REPLAY-REVIEW — DONE / HOLD (2026-08-10)

Localhost exposes the existing private DATA-22 development replay: `70`
documents (`30/30/10`), `68` prediction records and `2` explicit unsupported
format records. All `27` scans remain `MANUAL_REVIEW`; no GroundTruth,
evaluate-once or Camunda side effect was opened. The private projection stays
outside Git/cloud. Promotion and strict scoring remain `HOLD` because this
projection is prediction-only.

## DATA-30-MAIN-RECONCILIATION-AND-DEVELOPMENT-FREEZE — DONE / DEVELOPMENT COMPLETE / HELD-OUT HOLD (2026-08-10)

Đã đồng bộ checkout với `origin/main` tại checkpoint DATA-30, cập nhật README tiếng
Việt và ghi nhận metrics DATA-29 hiện hành: strict `107/112`, accepted
`112/112`, applicable completeness `99/99`, classification `12/12`, schema
errors `0`, parser regression `0`, scan `5/5 MANUAL_REVIEW`. Không thêm data,
không sửa parser, không rerun DATA-24 và không promote fallback. Held-out
generalization tiếp tục `HOLD`.

## DATA-29-CV-RESIDUAL-RECOVERY — DONE / DEV HOLD (2026-08-10)

Development-only recovery on the existing five CV documents. Strict improved to
`107/112` overall and `45/50` for CV; Contract stayed `42/42`, IELTS stayed
`20/20`, completeness stayed `99/99`, schema errors and parser regression stayed
zero, and all five scan documents remain `MANUAL_REVIEW`. The remaining five
CV accepted-partial fields are `experience`; `skills` and `desired_role` are
exact under policy v2. No new data, GroundTruth lookup, held-out rerun, fallback
promotion or evaluate-once change is allowed. Aggregate-only artifact:
`C:\tmp\data29-cv-residual-recovery-20260810.json`.

> Backlog có một task `IN_PROGRESS` tại mỗi workstream. Chi tiết trạng thái thực
> tế nằm ở [PROJECT_STATE.md](PROJECT_STATE.md); dữ liệu private không ghi ở đây.

| ID | Trạng thái | Mục tiêu | Phụ thuộc | Ưu tiên |
|---|---|---|---|---|
| ALG-003 | IMPLEMENTED / QUALITY HOLD | Recover Contract scan parser failures; authorized case is 14/14 present, 13/14 strict and 14/14 accepted | ALG-002, PDF-001 | P0 |
| DATA-31 | HOLD / NOT PROMOTED | Canonical 13-document replay is 59/126 strict and 64/126 accepted; keep DATA-29 immutable | ALG-003 | P0 |
| PDF-001A-HIRES-SCAN-GATE | DONE / NOT PROMOTED | Hires 200/2560 regressed PDF_SCAN strict quality 9/10 → 8/10 and raised p95/RSS; keep baseline 150/1280 | ALG-003 | P0 |
| PDF-001B-SCAN-PROFILE-RECOVERY | DONE / NOT PROMOTED | Bounded preprocessing/ROI experiment rejected after Contract quality regression; default unchanged | PDF-001A-HIRES-SCAN-GATE | P0 |
| PDF-001C-SCAN-COHORT-EXPANSION | QUALITY HOLD | 7 PDF scans: 67/98 strict and 82/98 accepted; controls processed with zero technical errors; scan p95/RAM not measured | PDF-001B-SCAN-PROFILE-RECOVERY | P0 |
| ALG-004-CONTRACT-SCAN-ERROR-ANALYSIS | DONE / QUALITY HOLD | 31 mismatches classified before field-scoped review; no OCR profile change | PDF-001C-SCAN-COHORT-EXPANSION | P0 |
| ALG-005-CONTRACT-SCAN-PARSER-RECOVERY | DONE / QUALITY HOLD | Parser 2.1.2: 98/98 present, 69/98 strict, 84/98 accepted; four job-title label conflicts remain | ALG-004-CONTRACT-SCAN-ERROR-ANALYSIS | P0 |
| ALG-006-CONTRACT-JOB-TITLE-POLICY | DONE / QUALITY HOLD | Prefer professional title, role title is fallback only; no document-specific exception | ALG-005-CONTRACT-SCAN-PARSER-RECOVERY | P0 |
| PDF-001D-SCAN-OCR-RECOVERY | DONE / QUALITY HOLD | Parser 2.1.4: 78/98 strict, 93/98 accepted; OCR mismatches 10 → 0; product profile unchanged | ALG-006-CONTRACT-JOB-TITLE-POLICY | P0 |
| PDF-001E-CONTRACT-JOB-TITLE-RECONCILIATION | DONE / QUALITY HOLD | Role-first improves accepted coverage but regresses strict exact and Contract 23; professional-first retained | PDF-001D-SCAN-OCR-RECOVERY | P0 |
| PDF-001F-INDEPENDENT-ROLE-TITLE-GT-REVIEW | DONE / DECISION HOLD | Five PDF conflicts are valid dual-label documents; Ground Truth semantics are inconsistent with Contract 23 | PDF-001E-CONTRACT-JOB-TITLE-RECONCILIATION | P0 |
| PDF-001G-JOB-TITLE-SCHEMA-DECISION | DONE / VALIDATION HOLD | Accepted two title fields; runtime job_title maps to role_title; private replay 82/98 strict and Contract 23 boolean parity passes | PDF-001F-INDEPENDENT-ROLE-TITLE-GT-REVIEW | P0 |
| PDF-001H-DATA-31-SCHEMA-REPLAY | DONE / QUALITY HOLD | Template-first replay: 97/126 present, 55/126 strict, 60/126 accepted, schemaErrors 0; title schema and Contract 23 parity pass | PDF-001G-JOB-TITLE-SCHEMA-DECISION | P0 |
| PDF-001I-DATA31-QUALITY-RECOVERY | DONE / QUALITY HOLD | Parser 2.2.1 IELTS inline-layout recovery; 111/126 present, 58/126 strict, 63/126 accepted, schemaErrors 0 | PDF-001H-DATA-31-SCHEMA-REPLAY | P0 |
| PDF-001J-DATA31-SCHEMA-COVERAGE-DECISION | DONE / PRIVATE COMPLETE | Resolve authorized Ground Truth coverage and IELTS identifier/type semantics without opening Camunda | PDF-001I-DATA31-QUALITY-RECOVERY | P0 |
| DATA-31-SCOPE-AWARE-REPLAY | DONE / QUALITY HOLD | Apply private coverage overlay per case; 109 active fields, 72 strict, 80 accepted, schemaErrors 0 | PDF-001J-DATA31-SCHEMA-COVERAGE-DECISION | P0 |
| CAM-001 | BLOCKED | Resume existing Contract reupload E2E only after Contract 14/14 strict and DATA-31 gate pass | PDF-001B-SCAN-PROFILE-RECOVERY, DATA-31 | P0 |
| PERF-001-STAGE-TIMING | DONE / LOCAL HOLD | Đo cold/warm p50/p95 cho intake, OCR, template, persistence và instrument Camunda bằng aggregate-only evidence | ALG-001 | P0 |
| ALG-002 | DONE / VERIFIED | Canonical parser + full offline hybrid replay đạt 107/112 strict và 112/112 accepted; 12 documents, parser drift/schema/raw exposure đều 0 | PERF-001-STAGE-TIMING, IELTS-OCR-001 | P0 |
| IELTS-OCR-001 | DONE / CLOSED | Isolated EasyOCR child, local VietOCR config, CV skill refinement guard và replay cleanup đã được xác minh | ALG-002 | P0 |
| PDF-001 | DONE / VERIFIED / LOCAL HOLD | Tối ưu memory/latency PDF scan và chạy lại quality/performance gate | ALG-002 | P0 |
| DATA-31-RESIDUAL-STRICT-AUDIT | DONE / QUALITY HOLD | Classify 15 rejected strict residuals; no safe parser or Ground Truth change | DATA-31 | P0 |
| DATA-31-IELTS-OCR-CROP-GATE | DONE / NOT PROMOTED | IELTS baseline 18/20 strict; 2560 candidate exceeded resource budget without a report | DATA-31-RESIDUAL-STRICT-AUDIT | P0 |
| DATA-31-QUALITY-RECOVERY-R4 | DONE / QUALITY HOLD | Bounded IELTS label-crop recovery; replay 93/109 strict, 100/109 accepted, IELTS 20/20 | DATA-31-IELTS-OCR-CROP-GATE | P0 |
| DATA-31-QUALITY-RECOVERY-R5 | DONE / QUALITY HOLD | General CV multi-line objective recovery; private replay 93/109 strict, 101/109 accepted, no regression | DATA-31-QUALITY-RECOVERY-R4 | P0 |
| DATA-31-QUALITY-RECOVERY-R6 | DONE / QUALITY HOLD | Apply approved semantic/layout boundaries and one independently verified private GT correction; replay 100/109 strict, 105/109 accepted | DATA-31-QUALITY-RECOVERY-R5 | P0 |
| DATA-31-QUALITY-RECOVERY-R7 | DONE / QUALITY HOLD | Add role-first/professional-title fallback and preserve unlabelled CV skill prefixes; replay 104/109 strict and 108/109 accepted | DATA-31-QUALITY-RECOVERY-R6 | P0 |
| DATA-31-QUALITY-RECOVERY-R8 | DONE / QUALITY HOLD | Keep `job_title` role-first; preserve both title fields and classify the remaining dual-title Ground Truth mismatch as a product boundary/manual review | DATA-31-QUALITY-RECOVERY-R7 | P0 |
| LONGRUN-MAINT-001 | DONE | Chốt checkpoint, archive evidence cũ và kiểm tra nhất quán state/handoff | Current branch state | P1 |
| OCR-HO-V2-011 | REVIEW | Deterministic address ROI replay failed exact-improvement/DER gate; keep shadow-only and restore secondary recognizer runtime before next replay | OCR-HO-V2-009 | P0 |
| OCR-HO-V2-012 | REVIEW | Restored full secondary recognizers; v11.9.1 passes development gate but remains shadow-only pending explicit promotion decision | OCR-HO-V2-011 | P0 |
| OCR-HO-V2-013 | REVIEW | Promotion review and localhost canary for v11.9.1; no primary-runtime promotion until all 15 local shadow decisions are recorded | OCR-HO-V2-012 | P0 |
| OCR-EVIDENCE-LOCAL-001 | DONE (LOCAL HOLD) | Unified localhost evidence view for real prediction vs Ground Truth; keep Camunda closed until prediction artifacts and OCR gates are complete | OCR-HO-V2-013, DATA-10-R1 | P0 |
| DATA-13 | DONE (HOLD) | OCR scope allowlist and evaluate-once artifact for visual HR families; promotion remains disabled | DATA-12 | P0 |
| DATA-14 | DONE (DEV HOLD) | Recover CV/contract/certificate fields with shared layout-aware parsers; keep visual OCR manual-review and evaluate only on a new development split | DATA-13 | P0 |
| DATA-15 | DONE (DEV HOLD) | Seal independent Ground Truth for the user-provided Contract/CV/IELTS development split and run a separate aggregate comparison; promotion remains disabled | DATA-14 | P0 |
| OCR-HO-V2-007 | REVIEW | Tinh chinh ROI que quan/noi thuong tru va Unicode; replay development khong co exact improvement nen giu shadow | OCR-HO-V2-006 | P0 |
| OCR-HO-V2-008 | DONE | Token-alignment cho address đạt development gate; giữ shadow-only, chưa promote hoặc đổi held-out | OCR-HO-V2-007 | P0 |
| OCR-HO-V2-001 | REVIEW | Đã seal prediction ẩn trên 15 CCCD held-out; chờ xác nhận Ground Truth để evaluate-once | Manifest v2, policy 11.6 | P0 |
| OCR-HO-V2-002 | DONE | Review Ground Truth độc lập, loại ảnh mặt sau, khóa queue và evaluate đúng một lần trên 14 ảnh | OCR-HO-V2-001 | P0 |
| OCR-HO-V2-003 | DONE | Local inspector đối chiếu Ground Truth và output Phase 11.5/11.6 sau evaluate-once | OCR-HO-V2-002 | P1 |
| OCR-HO-V2-004 | REVIEW | OCR-HO v1.1 fixed-0° parser boundary fixes; development regression gate failed, so not promoted | OCR-HO-V2-003 | P0 |

| OCR-HO-V2-015 | DONE / HOLD | Canonical CCCD 15-document/120-field diagnostic; snapshot mismatch and automatic ROI misses keep promotion and held-out blocked | OCR-HO-V2-014 | P0 |
| OCR-HO-V2-016A | DONE / HOLD | Kept residence anchor value lines with one boundary rule; fresh 15/120 AUTO_DETECTOR replay remains below ROI/exact/DER gates | OCR-HO-V2-015A | P0 |
| OCR-HO-V2-016A-R1 | DONE / HOLD | Independent sealed-line oracle diagnostic; oracle ROI 100%, parser contamination is the provisional 016B layer but exact/DER remain below gate | OCR-HO-V2-016A | P0 |
| OCR-HO-V2-016B | DONE / HOLD | Parser-only candidate 11.10.2 replayed; exact regression remains 1 and DER 14.62%, so no next layer or promotion | OCR-HO-V2-016A-R1 | P0 |
| OCR-HO-V2-017A | DONE / HOLD | Restored and lock-verified the existing private EasyOCR/VietOCR runtime; single-document smoke passed without changing primary runtime | OCR-HO-V2-016B | P0 |
| OCR-HO-V2-017B | DONE / HOLD | Full 15/120 secondary replay: exact 63.33%, ASCII 69.17%, CER 32.02%, DER 16.21%; DER regression and residence/ROI gates remain | OCR-HO-V2-017A | P0 |
| OCR-HO-V2-017C | DONE / HOLD | DER/profile attribution selected recognizer profile-selector/consensus as the only next layer; parser/ROI/primary runtime unchanged | OCR-HO-V2-017B | P0 |
| OCR-HO-V2-017D | DONE / HOLD | Selector-only counterfactual worsened DER 41 to 43 and retained exact regressions; no runtime change or replay promotion | OCR-HO-V2-017C | P0 |
| OCR-HO-V2-017E | DONE / HOLD | Defined strict unanimous exact-NFC/profile consensus with current-candidate fallback; target DER unchanged and no fields switched | OCR-HO-V2-017D | P0 |
| OCR-HO-V2-017F | DONE / HOLD | Selector-only replay changed 0/45 target fields; DER stayed 40/228 and exact regression stayed 0, so no gain or promotion | OCR-HO-V2-017E | P0 |
| OCR-HO-V2-017G | DONE / HOLD | Reviewed no-gain selector replay; selected ROI boundary/line-selection as the one next bounded layer | OCR-HO-V2-017F | P0 |
| OCR-HO-V2-017H | DONE / HOLD | AUTO_DETECTOR ROI diagnostic: `27/45` hits, `18` boundary misses, no boundary cause reached the `50%` patch threshold; no runtime patch | OCR-HO-V2-017G | P0 |
| OCR-HO-V2-017I | DONE / HOLD | Profile/variant oracle diagnostic over 15/120: 4 profiles and 4 variants; residence ceiling `2/15`; no runtime or promotion change | OCR-HO-V2-017H | P0 |
| OCR-HO-V2-017J | DONE / HOLD | Reviewed 017I and prior selector evidence; no counterfactual authorized because residence ceiling is `2/15`, 017D worsened DER, and 017E/017F had no eligible switch | OCR-HO-V2-017I | P0 |
| OCR-HO-V2-017K | DONE / HOLD | Aggregate-only line/token evidence: recognizer disagreement `291/630 = 46.19%`, below the 50% rule threshold; no selector/runtime change | OCR-HO-V2-017J | P0 |
| OCR-HO-V2-017L | DONE / HOLD | Reviewed 017K; no class reached 50%, so proposed one aggregate-only `LINE_TOKEN_COHORT_SEPARATION` diagnostic without authorizing selector/runtime changes | OCR-HO-V2-017K | P0 |
| OCR-HO-V2-017M | DONE / HOLD | Separated AUTO_REGION_MISS line-id failures from AUTO_REGION_HIT recognizer disagreement; no selector/runtime/replay change | OCR-HO-V2-017L | P0 |
| OCR-HO-V2-017N | DONE / HOLD | Global boundary cause stayed below 50%; residence bottom-boundary was 3/5 and remains candidate-only; no runtime patch | OCR-HO-V2-017M | P0 |
| OCR-HO-V2-017O | DONE / HOLD | Residence bottom-boundary is `3/5 = 60%`, all from geometry line segmentation; candidate-only, no ROI/runtime patch | OCR-HO-V2-017N | P0 |
| OCR-HO-V2-017P | DONE / HOLD | Geometry review found common residence band, bottom overflow `2/3`, sealed line-ID overlap `0`; candidate-only, no ROI patch | OCR-HO-V2-017O | P0 |
| OCR-HO-V2-017Q | DONE / HOLD | Reviewed bottom-only extension capped at 15 pixels; line-ID remap disabled; no patch or replay authorization | OCR-HO-V2-017P | P0 |
| OCR-HO-V2-017R | DONE / HOLD | Bounded 15-pixel rule passes shape review, but line-ID evidence gate is HOLD at overlap `0`; no patch/replay | OCR-HO-V2-017Q | P0 |
| OCR-HO-V2-017S | DONE / HOLD | Independent phase13.3 line-index/bbox evidence covers 15/15 documents with sealed line-ID overlap 61/61; no patch/replay | OCR-HO-V2-017R | P0 |
| OCR-HO-V2-017T | DONE / HOLD | Reconciled bounded 15px rule with independent 61/61 line-ID evidence; quality improvement unproven and explicit patch approval still required | OCR-HO-V2-017S | P0 |
| OCR-HO-V2-017U | DONE / HOLD | Authorization review found no independent patch approval record; patch/replay/selector/primary runtime remain closed | OCR-HO-V2-017T | P0 |
| OCR-HO-V2-017V | DONE / HOLD | Accepted a private local-only record matching source digest/rule for patch review only; no patch or replay | OCR-HO-V2-017U | P0 |
| OCR-HO-V2-017W | DONE / HOLD | Reviewed the bounded 15px residence surface; no runtime patch, replay, selector or promotion | OCR-HO-V2-017V | P0 |
| OCR-HO-V2-017X | DONE / HOLD | Reviewed minimal implementation; geometry source is assigned after bbox selection, so no runtime patch | OCR-HO-V2-017W | P0 |
| OCR-HO-V2-017Y | DONE / HOLD | Resolved insertion between selected-line filtering and geometry bbox call; no code applied | OCR-HO-V2-017X | P0 |
| OCR-HO-V2-017Z | DONE / HOLD | Accepted private development-only patch authorization matching 017Y digest/scope; no code, replay or promotion | OCR-HO-V2-017Y | P0 |
| OCR-HO-V2-018A | DONE / HOLD | Applied/reviewed authorized minimal shadow patch; primary runtime, replay, selector and promotion remain closed | OCR-HO-V2-017Z | P0 |
| OCR-HO-V2-018B | DONE / HOLD | Accepted private development replay authorization matching 018A digest/scope; replay not executed; held-out/evaluate-once closed | OCR-HO-V2-018A | P0 |
| OCR-HO-V2-018C | DONE / HOLD | Ran authorized 15/120 AUTO_DETECTOR replay on an isolated private copy; metrics match prior 017B, exact/ASCII/CER improve baseline but DER/address gates remain HOLD; no promotion/held-out/evaluate-once | OCR-HO-V2-018B | P0 |
| OCR-HO-V2-018D | DONE / HOLD | Reviewed 018C gate failures and selected exactly one aggregate-only layer: DETECTOR_CROP automatic line-mapping/boundary reconciliation; no replay/patch/selector/promotion | OCR-HO-V2-018C | P0 |
| OCR-HO-V2-018E | DONE / HOLD | Reconciled 018C ROI with automatic boundary evidence; global dominant boundary rate 44.44% stays below patch threshold, residence geometry case 3/5; no replay/patch | OCR-HO-V2-018D | P0 |
| OCR-HO-V2-018F | DONE / HOLD | Aggregate-only attribution: AUTO_REGION_HIT recognizer disagreement `291/375 = 77.6%`; token mismatch `11`, line-order mismatch `72`; no selector/runtime/replay/promotion; owner review required | OCR-HO-V2-018E | P0 |
| OCR-HO-V2-018G | DONE / HOLD | Reviewed 018F for selector opening; recognizer dominance passes but prior DER worsens `+0.007905`, diacritic errors `+2`, strict exact `-1`, and 017E/017F have zero switches; counterfactual denied | OCR-HO-V2-018F | P0 |
| OCR-HO-V2-018H | DONE / HOLD | Safety-evidence review finds non-regression, eligible-switch and replay-change evidence missing; explicit authorization absent; counterfactual/runtime/replay/promotion remain closed | OCR-HO-V2-018G | P0 |
| OCR-HO-V2-018I | DONE / HOLD | Intake accepted private authorization matching 018H digest/scope for safety review only; selector change/counterfactual/replay/held-out/evaluate-once/runtime/promotion remain false | OCR-HO-V2-018H | P0 |
| OCR-HO-V2-018J | DONE / HOLD | Aggregate safety evidence collected from sealed 018I/018H/018G; DER non-regression FAIL, zero eligible switches and zero replay changes; selector/counterfactual/replay/runtime/promotion remain closed | OCR-HO-V2-018I | P0 |
| OCR-HO-V2-018K | DONE / HOLD | Reviewed 018J aggregate evidence; selector counterfactual is not recommended because DER non-regression failed and no switch/replay field changed; explicit new owner authorization remains required | OCR-HO-V2-018J | P0 |
| OCR-HO-V2-018L | DONE / HOLD | Accepted private owner authorization matching 018K digest and 15/120/45 scope for future diagnostic counterfactual review only; execution, selector change, replay and runtime remain false | OCR-HO-V2-018K | P0 |
| OCR-HO-V2-018M | DONE / HOLD | Authorized sealed-aggregate selector simulation completed; DER worsened `+0.007905`, diacritic errors `+2`, strict exact `-1`; no OCR rerun, selector change, replay, runtime or promotion | OCR-HO-V2-018L | P0 |
| OCR-HO-V2-018N | DONE / HOLD | Closed selector path after 018M regression: DER `+0.007905`, diacritic `+2`, strict exact `-1`; no selector/replay/runtime/held-out/promotion | OCR-HO-V2-018M | P0 |
| OCR-HO-V2-018O | DONE / HOLD | Selected `RECOGNIZER_TOKEN_ALIGNMENT` as the single next layer: recognizer disagreement `291/375 = 77.6%`; detector/crop dominant boundary category `8/18 = 44.44%`, below patch threshold | OCR-HO-V2-018N | P0 |
| OCR-HO-V2-018P | DONE / HOLD | Aggregate-only recognizer/token attribution: AUTO_REGION_HIT disagreement `291/375 = 77.6%`; residence `116`, origin `96`, fullName `79`; no selector/replay/runtime/promotion | OCR-HO-V2-018O | P0 |
| OCR-HO-V2-018Q | DONE / HOLD | Selected bounded sub-layer `PLACE_OF_RESIDENCE_RECOGNIZER_DISAGREEMENT`: residence `116` vs line-order `32` and token mismatch `11`; no selector/profile/variant/replay/runtime change | OCR-HO-V2-018P | P0 |
| OCR-HO-V2-018R | DONE / HOLD | Reviewed residence cohort against global profile/variant aggregates; cross-tab is unavailable, so no profile/variant winner or selector path is opened | OCR-HO-V2-018Q | P0 |
| OCR-HO-V2-018S | DONE / HOLD | Validated 16 residence-specific profile×variant oracle rows; max ASCII exact `2/15` vs gate `13/15`; no profile/variant winner or selector opening | OCR-HO-V2-018R | P0 |
| OCR-HO-V2-018T | DONE / HOLD | Cross-tab ceiling remains `2/15` vs gate `13/15`; selected one bounded residence recognizer error-class attribution diagnostic, with selector/replay/runtime closed | OCR-HO-V2-018S | P0 |
| OCR-HO-V2-018U | DONE / HOLD | Confirmed residence recognizer disagreement `116/160 = 72.5%`; existing evidence lacks a residence profile/variant-by-error-class joint cross-tab, so no selector or runtime change | OCR-HO-V2-018T | P0 |
| OCR-HO-V2-018V | DONE / HOLD | Authorized aggregate-only review confirmed residence profile/variant metrics and field error classes are not a joint cross-tab; no winner, selector, OCR, counterfactual, replay, runtime change or promotion | OCR-HO-V2-018U | P0 |
| OCR-HO-V2-018W | DONE / HOLD | Authorized sealed extractor produced 16 residence profile×variant rows, 15 documents each, with aggregate error classes only; no winner, selector, OCR, counterfactual, replay, runtime change or promotion | OCR-HO-V2-018V | P0 |
| OCR-HO-V2-018X | DONE / HOLD | Reviewed the complete sealed 16×15 joint table: 240 aggregate groups, 15 recognizer-dominant rows and one line-ID-miss-dominant row; no winner, selector, counterfactual, replay, runtime change or promotion | OCR-HO-V2-018W | P0 |
| OCR-HO-V2-018Y | DONE / HOLD | Reviewed 240 aggregate groups: recognizer disagreement `116`, line-ID miss `81`; no class reached 50%, so selected one bounded `RESIDENCE_LINE_ID_MISS_BOUNDARY_ATTRIBUTION` diagnostic; no selector, counterfactual, replay, runtime or promotion | OCR-HO-V2-018X | P0 |
| OCR-HO-V2-018Z | DONE / HOLD | Authorized aggregate-only residence boundary attribution: bottom boundary `3/5 = 60%`, global boundary `8/18 = 44.44%`; profile/variant boundary cross-tab unavailable; no patch, selector, replay, runtime or promotion | OCR-HO-V2-018Y | P0 |
| OCR-HO-V2-019A | DONE / HOLD | Reviewed 018Z against shadow patch/replay evidence: global boundary `8/18`, cross-tab unavailable, quality unproven, 018C DER gate HOLD; patch review not warranted and no runtime change | OCR-HO-V2-018Z | P0 |
| OCR-HO-V2-019B | DONE / HOLD | Independently extracted 48 aggregate cross-tab rows across 16 profile/variant combinations; 80/81 line-ID misses map to five boundary documents; no patch, selector, replay, runtime or promotion | OCR-HO-V2-019A | P0 |
| OCR-HO-V2-019C | DONE / HOLD | Reviewed 48 independent cross-tab rows: one identical boundary signature across all 16 profile/variant combinations; no winner, patch, selector, replay, runtime or promotion | OCR-HO-V2-019B | P0 |
| OCR-HO-V2-019D | DONE / HOLD | Independently measured per-profile/variant quality across 4 profiles, 4 variants and 16 combinations; residence oracle ASCII peaks at `2/15`, zero combinations qualify; no patch, selector, replay, runtime or promotion | OCR-HO-V2-019C | P0 |
| OCR-HO-V2-019E | DONE / HOLD | Reviewed 48 independent quality rows: zero full non-regression passes, residence oracle max `2/15`, and zero gate-qualified combinations; no selector, patch, replay, runtime or promotion | OCR-HO-V2-019D | P0 |
| OCR-HO-V2-019F | DONE / HOLD | Closed the profile/variant selection path and recorded five reopen requirements for a new independent evidence package; no selector, patch, replay, runtime or promotion | OCR-HO-V2-019E | P0 |
| OCR-HO-V2-019G | DONE / HOLD | Reviewed independent prediction/GroundTruth package intake; no complete package was available, no GroundTruth was created/opened, and selector/runtime/replay paths remain closed | OCR-HO-V2-019F | P0 |
| OCR-HO-V2-019H | DONE / HOLD | Reviewed independent prediction/GroundTruth lock requirements; no package manifest was available, so no GroundTruth/replay/evaluate-once action occurred and all runtime paths remain closed | OCR-HO-V2-019G | P0 |
| OCR-HO-V2-019I | DONE / HOLD | Confirmed 019H package lock is unavailable and explicitly closed development replay/evaluate-once; no GroundTruth, selector, runtime or promotion action occurred | OCR-HO-V2-019H | P0 |
| OCR-HO-V2-019J | DONE / HOLD | Rechecked private inventory for a new independent package/lock; none was found, so replay/evaluate-once/selector/runtime/promotion remain closed | OCR-HO-V2-019I | P0 |
| OCR-HO-V2-019K | DONE / HOLD | Confirmed 019J has no independent package/lock and kept replay/evaluate-once/selector/runtime/promotion closed; no GroundTruth action occurred | OCR-HO-V2-019J | P0 |
| OCR-HO-V2-019L | DONE / HOLD | Reconfirmed no independent package/lock and kept replay/evaluate-once/selector/runtime/promotion closed; no GroundTruth action occurred | OCR-HO-V2-019K | P0 |
| OCR-HO-V2-019M | READY | Wait for a complete independent package/lock before any replay review; keep all execution paths closed | OCR-HO-V2-019L | P0 |
| TF-P1-001 | DONE | Template-first cho đơn nghỉ phép và tăng ca DOCX | 14 mẫu synthetic local | P0 |
| TF-P1-002 | DONE | Commit/push Template-first, chạy API local và live smoke hai DOCX gốc | TF-P1-001 | P0 |
| TF-P1-003 | DONE | Tích hợp Template-first vào OCR Lab localhost và hiển thị kết quả trích xuất | TF-P1-002 | P0 |
| TF-P1-004 | DONE | Cập nhật README theo các mẫu HCNS chuẩn, giữ nguyên tài liệu năng lực cũ | TF-P1-003 | P0 |
| TF-P1-005 | DONE | Ẩn held-out khỏi localhost dành cho mentor, giữ private feature flag | TF-P1-003 | P0 |
| TF-P1-006 | DONE | Evidence chỉ hiển thị đơn nghỉ phép/tăng ca và CCCD, giữ panel metadata | TF-P1-005 | P0 |
| TF-P1-007 | DONE | Thiết kế lại product showcase bên phải hero | TF-P1-006 | P1 |
| TF-P1-008 | DONE | Redesign landing theo tham chiếu, dùng trạng thái sản phẩm thật | TF-P1-007 | P1 |
| TF-P2-001 | PLANNED | Pilot Human Review qua Camunda User Task | TF-P1-001 | P1 |
| TF-P2-002 | IN_PROGRESS | DOCX/PDF/ảnh/scan cho hai template; native pass, OCR text gate mở | TF-P1-001 và dữ liệu được phê duyệt | P0 |
| TF-P2-002B | DONE | Vietnamese OCR Candidate Evaluation & Field Recovery cho field động còn sai | TF-P2-002A checkpoint, TF-P2-003A governance | P0 |
| TF-P2-003A | DONE | Version Governance và UAT Harness cho hai biểu mẫu | TF-P2-002A checkpoint | P1 |
| TF-P2-003B | DONE | Execute UAT và quản trị phiên bản trên bốn định dạng | TF-P2-002B đạt 44/54 | P1 |
| TF-P2-004 | BLOCKED | Paddle OCR fidelity candidates không đạt gate; superseded by evidence selection | TF-P2-003B, parser boundary checkpoint | P0 |
| TF-P2-005 | DONE | Evidence-driven OCR Backend Selection và controlled EasyOCR promotion | TF-P2-004 candidate evidence | P0 |
| WEEKLY-REPORT-2026-W31 | DONE | Audit và báo cáo mentor đã khử định danh | Evidence local được cấp quyền | P1 |
| TF-P2-003 | BLOCKED | UAT và quản trị phiên bản hai biểu mẫu | TF-P2-002 đạt gate | P1 |
| M4-CAM-001 | DONE | Khóa closed-set Camunda cho đơn nghỉ phép/tăng ca; đồng bộ BPMN, allowlist và guard trước extraction | TF-P2-005 | P1 |
| M4-CAM-002 | DONE | Bind Template-first pipeline/private idempotent store vào External Task worker local | M4-CAM-001 | P1 |
| M4-CAM-003 | DONE | Projection đủ tám DMN input và routing shadow an toàn | M4-CAM-002 | P1 |
| M4-CAM-004 | DONE | Deploy BPMN/DMN và smoke hai loại tài liệu trên Camunda 7.13 local | M4-CAM-003, môi trường/quyền deploy | P1 |
| M4-CAM-005 | DONE | Hoàn thiện User Task, correction/re-upload loop, revalidation và reviewer audit | M4-CAM-004 | P1 |
| M4-CAM-006 | DONE | Dry-run 10/10 scenario; approve shadow pilot có điều kiện, giữ shadow routing và side effect giả lập | M4-CAM-005 | P1 |
| M5-CAM-001A | DONE | Local synthetic leave/overtime preflight: deploy Camunda 7.13, User Review confirmation, simulated reconciliation and aggregate safety gates | M4-CAM-006 | P1 |
| M5-CAM-001B | DONE | Nối Phase15 scalar/opaque-reference projection vào Submit task trên synthetic leave/overtime; giữ auto-continue và side effect safety gates | M5-CAM-001A | P1 |
| M5-CAM-001C | DONE | Synthetic authorization expiry/rollback smoke: expired auth refused before process start; gate violation fail-closed rollback | M5-CAM-001 | P1 |
| M5-CAM-001D | DONE / LOCAL HOLD | Metadata-only shadow review over existing private projection; manual-review, idempotency and zero-side-effect gates pass; promotion disabled | M5-CAM-001C | P1 |
| M5-CAM-001 | AUTHORIZED_SYNTHETIC_ONLY | Synthetic-only authorization is locked with role IDs, 2026-08-10 window, seven-day retention and fail-closed rollback; real cohort remains closed | M5-CAM-001B | P1 |
| LOCAL-PRIVATE-DATA-AUTH | AUTHORIZED_LOCAL_ONLY | User-authorized existing private corpus may run through local gate/replay/localhost review; raw values stay outside Git/cloud and scan remains MANUAL_REVIEW | DATA-29 / M5-CAM-001C | P1 |
| M5-CAM-002 | DONE / LOCAL HOLD | UI-only local aggregate view for M5-CAM-001D; no Camunda call, raw exposure or real cohort | M5-CAM-001D | P1 |
| M5-CAM-003 | DONE / PASS | Post-merge localhost acceptance: panel/API present, manual-review and zero-side-effect gates verified | M5-CAM-002 | P1 |
| M5-CAM-004 | DONE / PASS | Synthetic Camunda leave/overtime manual-review rehearsal; scalar/reference handoff, idempotency and fail-closed rollback verified | M5-CAM-003 | P1 |
| M5-CAM-002-REAL-COHORT | BLOCKED | Real cohort/effectful Camunda integration remains closed pending explicit approval and separate safety plan | M5-CAM-002 | P0 |
| DATA-00 | DONE | Pin external source, isolate staging and reconcile dataset workstream | User-directed dataset commit | P0 |
| DATA-01 | DONE (PUBLIC TEST PROFILE) | Record explicit public/synthetic classification; keep unknown/private sources fail-closed | DATA-00 | P0 |
| DATA-02 | DONE | Build SHA-256/page-count inventory outside Git | DATA-01 | P0 |
| DATA-03 | DONE | Map CV/contract/certificate to generic IDP; add native TXT and versioned drift checks | DATA-02 | P0 |
| DATA-04 | DONE (HOLD) | Run EasyOCR aggregate-only pilot over 13 documents / 17 pages | DATA-03 | P0 |
| DATA-05 | DONE | Add synthetic inventory/mapping/parser regression coverage and checkpoint evidence | DATA-04 | P1 |
| DATA-06 | DONE | Add certificate schema and prediction-blind Ground Truth review artifact | DATA-05 | P0 |
| DATA-07 | DONE | Localhost review UI/API for source preview, prediction-blind editing and private Ground Truth persistence | DATA-06 approved | P0 |
| DATA-08 | DONE | Independent review and SEALED Ground Truth for active contract/CV/IELTS scope; defer CV text/PPTX and real-world contract images | DATA-07 | P0 |
| DATA-09 | DONE (HOLD) | Normalize typed HR fields and run post-seal aggregate pilot without opening predictions | DATA-06, DATA-08 | P0 |
| DATA-09-R1 | DONE (HOLD) | Rebuild typed projection and aggregate-only pilot for the sealed 2026-08-04 image expansion | DATA-08 sealed expansion | P0 |
| DATA-10 | APPROVED | Approve typed canonical projection for read-only downstream use; keep model/promotion gates disabled | DATA-09 | P0 |
| DATA-10-R1 | DONE (APPROVED, READ-ONLY) | Freeze the DATA-09-R1 typed projection for read-only downstream use; keep promotion disabled | DATA-09-R1 | P0 |
| DATA-11 | DONE (READ-ONLY) | Expose approved typed projection through loopback GET-only API and JSON/CSV export | DATA-10 | P0 |
| DATA-12 | DONE (HOLD) | Generate private predictions for active CV/IELTS/contract inputs and evaluate one aggregate-only prediction-vs-Ground-Truth report on localhost | DATA-10-R1 | P0 |
| DATA-18-CV-SCAN-RECOVERY | DONE (DEV HOLD) | Geometry-aware CV scan section recovery; keep scan manual-review-only and preserve schema/API | DATA-17 | P0 |
| DATA-19-CONTRACT-SEMANTIC-NORMALIZATION | DONE (DEV HOLD) | Normalize employer representative by party boundary without name lexicon or GroundTruth lookup | DATA-18-CV-SCAN-RECOVERY | P0 |
| DATA-20-REGRESSION-AND-GATE-HARNESS | DONE (DEV HOLD) | Add additive completeness/safety/regression gates and fallback +10pp measurement | DATA-19-CONTRACT-SEMANTIC-NORMALIZATION | P0 |
| DATA-21-PADDLEOCR-VL-LOCAL-BENCHMARK | DONE (LOCAL HOLD) | Benchmark PaddleOCR-VL locally, CPU-first, with fallback disabled unless gates pass | DATA-20-REGRESSION-AND-GATE-HARNESS | P1 |
| DATA-22-CORPUS-EXPANSION | DONE / PASS | Refreshed private split passes 30+10 Contract, 30+10 CV and 10+5 IELTS; nine history-overlapping development files were replaced by unique supplement files | DATA-21-PADDLEOCR-VL-LOCAL-BENCHMARK | P0 |
| DATA-23-PREDICTION-BLIND-HELDOUT-SEAL | DONE / PASS | 25-document prediction-blind manifest, prediction lock and independent GroundTruth lock validated immutable with predictionsOpened=false | DATA-22-CORPUS-EXPANSION | P0 |
| DATA-24-HELDOUT-EVALUATE-ONCE | DONE / HOLD | Create-only held-out evaluation executed exactly once; strict/completeness gates failed, promotion remains disabled | DATA-23-PREDICTION-BLIND-HELDOUT-SEAL | P0 |
| DATA-25-MATCHING-POLICY-V2 | DONE / HOLD | Canonical scoring for case/layout, dates, durations and decimal scores; separate non-promotional post-hoc audit; DATA-24 remains immutable | DATA-24-HELDOUT-EVALUATE-ONCE | P0 |
| DATA-26-PARSER-RECOVERY | DONE / DEV HOLD | Added conservative CV geometry/header recovery, duration normalization and opt-in local VietOCR line refinement; development gate PASS at CV 40/50 strict, fallback remains disabled below +10pp | DATA-25-MATCHING-POLICY-V2 | P0 |
| DATA-27A-EXISTING-POOL-AUDIT | DONE / HOLD | Audit existing private pool by SHA-256/history/lineage without reading OCR, prediction or GroundTruth; only 1 Contract, 1 CV and 0 IELTS files are fresh | DATA-26-PARSER-RECOVERY | P0 |
| DATA-27D-DEVELOPMENT-DELIVERY | DONE / DEV HOLD | Package DATA-26 development PASS as the current local handoff; held-out generalization remains explicitly HOLD | DATA-27A-EXISTING-POOL-AUDIT | P0 |
| DATA-27-FRESH-HELDOUT-V2 | BLOCKED | Create a new prediction-blind held-out split and run one approved v2 evaluate-once; blocked because the existing pool cannot form 10/10/5 fresh files | DATA-27A-EXISTING-POOL-AUDIT | P0 |
| DATA-28-LOCAL-REVIEW-HANDOFF | DONE / DEV HOLD | Keep CI-green baseline, expose the 12-document development Prediction + GT review locally, record aggregate-only residual CV gaps and preserve manual-review/held-out locks | DATA-27D-DEVELOPMENT-DELIVERY | P0 |

## DATA-00..DATA-05 acceptance criteria

- `DATA-00`: source commit is pinned; raw source is staged outside this Git
  repository; existing CCCD WIP remains untouched.
- `DATA-01`: governance fields are explicit; this synthetic repository source
  uses a user-directed `PUBLIC` + `APPROVED` test profile, while unknown/private
  sources still fail closed.
- `DATA-02`: every source has stable case ID, SHA-256, format and page count;
  inventory digest changes on any source drift.
- `DATA-03`: every category maps to a generic `DocumentType` or is rejected with
  a reason; Template-first v1 is never used as a fallback; TXT is native and
  PPTX remains `PARTIAL`.
- `DATA-04`: all staged documents run through the local pipeline; report is
  aggregate-only, OCR remains review-only, and no promotion occurs without
  approved Ground Truth.
- `DATA-05`: synthetic tests cover README exclusion, digest/page drift, mapping
  version drift, TXT routing and schema validation. Required checks are
  `pytest`, `ruff`, `mypy`, `compileall` and `check_repository.py`.
- `DATA-06`: certificate mapping has a versioned schema; the private review
  artifact covers every case/field with source digests, no model values, and
  remains `DRAFT` until an independent reviewer confirms it.
- `DATA-07`: localhost-only review routes expose source documents and the
  private draft for CV/contract/IELTS, hide predictions, persist edits outside
  Git, and allow `SEALED` only after every current field is explicitly
  confirmed. The contract subset is four cases × 14 fields; CV/IELTS review
  state is preserved across the contract-source replacement.
- `DATA-08`: an independent reviewer confirms the 56 contract fields from the
  source DOCX/PDF files only, with predictions hidden; real-world image inputs
  remain deferred to a later workstream. CV active review is limited to DOCX,
  IMAGE and PDF_SCAN (10 fields/case); CV PLAIN_TEXT/PPTX remain inventory-only.
  IELTS keeps five identity/date fields with only `overall_score` as a score.
  The 101-field active queue is now SEALED after independent confirmation;
  predictions remain unopened. Typed normalization and aggregate pilot are
  deferred to DATA-09.

- `DATA-09`: derive typed canonical values from the sealed source-preserved
  fields, retain the original strings, run aggregate-only evaluation, and keep
  promotion disabled until a separate approval. The pilot completed on 10
  active documents / 101 fields: 97 normalized, 4 missing optional values and
  0 fields requiring re-review; the private artifacts remain outside Git.
- `DATA-10`: user-directed approval freezes the typed projection for read-only
  downstream consumption. The approval marker remains outside Git, predictions
  stay unopened, and `promotionAllowed=false` remains enforced.
- `DATA-11`: loopback API serves typed summary/document/export routes only via
  `GET`; each request revalidates projection, approval marker, aggregate report
  and SHA-256. JSON/CSV exports omit `sourceValue`, OCR text and predictions;
  write methods return `405`, and promotion remains disabled.

## OCR-HO-V2-001 acceptance criteria

- Manifest held-out gồm tối thiểu 15 tài liệu mới, không trùng SHA-256 với development.
- Prediction Phase 11.5 và Phase 11.6 được seal ngoài Git trước khi mở Ground Truth.
- Ground Truth được xác nhận từ ảnh gốc; prediction không hiển thị trong lúc review.
- Đánh giá đúng một lần, không chỉnh threshold trên tập held-out.
- Policy tiếp tục `SHADOW_REVIEW_ONLY` nếu candidate làm hỏng field primary hoặc không đạt gate.

## OCR-HO-V2-001 checkpoint (prediction sealed; evaluation pending)

- Dataset source: Roboflow test images selected deterministically by SHA-256 after
  excluding the 29 legacy Phase 11 samples and 8 prior private images. Fifteen
  file-level new documents were locked from 89 candidates.
- The source and authorization remain outside Git under the local private data
  root. The authorization records the user-directed local-only basis and the
  source dataset's CC BY 4.0 declaration; no network export was performed.
- Phase 11.5 and Phase 11.6 completed 15/15 documents with status
  `SHADOW_REVIEW_ONLY`; the sealed private prediction snapshot has
  `documentCount=15`, `groundTruthPresent=false`, and
  `predictionsHiddenDuringGroundTruthReview=true`.
- `validate_phase11_6_lock.py` returned `LOCK_VERIFIED` for phase `11.6.0`, six
  locked model artifacts, and 15 development documents. No promotion or
  threshold tuning was performed.
- Regression checks for this checkpoint: 10 held-out/lock tests passed, Ruff
  passed, repository hygiene passed, and `git diff --check` reported no content
  errors (only normal line-ending warnings).
- Ground Truth audit result: all 15 selected files have source YOLO label files,
  but those annotations contain only class IDs and polygons/boxes (field
  locations). They contain no text transcription for the eight OCR fields, so
  they are insufficient for an exact OCR evaluation.
- Decision: do not open or score the sealed predictions, and do not promote.
  The private manifest remains `PENDING_HUMAN_CONFIRMATION`; a human text
  transcription/verification pass is required before the one-time evaluation.

## TF-P1-001 acceptance criteria

- Hai template versioned được đăng ký và nhận diện bằng nội dung.
- Native DOCX parser được dùng; OCR không được gọi.
- Không tự điền field; thiếu/mâu thuẫn đi `MANUAL_REVIEW`.
- API và Camunda projection tương thích ngược, không chứa raw document.
- 14/14 mẫu đạt classification và required-field exact match 100%.
- Schema, unit test, static checks, tài liệu và handoff nhất quán.

## TF-P1-002 acceptance evidence

- Commit implementation `53b22fb` đã push và remote hash khớp local.
- API local bind `127.0.0.1:8765`; health và danh sách hai template phản hồi thành công.
- Hai DOCX gốc ngoài bộ regression được xử lý qua HTTP thật, đúng loại tài liệu,
  `AUTO_CONTINUE` và không có validation error.
- Chỉ báo cáo aggregate; session smoke-test đã xóa và không commit upload/PII.

## TF-P1-003 acceptance evidence

- `localhost:3000` chạy giao diện tổng; API root chuyển hướng về giao diện này.
- Template-first là chế độ mặc định, liệt kê hai template và giữ riêng luồng OCR/IDP cũ.
- Browser smoke hiển thị đúng loại đơn nghỉ phép, `SUCCESS`, `AUTO_CONTINUE`, field cards,
  quality metadata, JSON viewer và thao tác xóa local.
- Python 219 tests và web 8 tests pass; lint không có error hoặc warning mới.

## TF-P1-004 acceptance evidence

- README đặt hai mẫu HCNS chuẩn và cách thử DOCX mới trên dashboard ở phần đầu.
- README phân biệt 14 hồ sơ regression thuộc 2 loại biểu mẫu, dẫn tới báo cáo metric.
- Universal Intake, OCR/CCCD, generic IDP và Camunda cũ vẫn được giữ và gắn phạm vi rõ ràng.
- `git diff --check`, repository hygiene và 4 API tests pass.
## TF-P1-005 acceptance evidence

- Mentor view không còn render hoặc gọi corpus held-out legacy; route và feature flag
  cũ đã được gỡ khỏi runtime.
- CCCD review, OCR-HO shadow và external dataset vẫn giữ cờ riêng theo scope.
- Browser smoke trên localhost không tìm thấy nhãn/nav/tab held-out legacy; 13 web tests pass.

## TF-P1-006 acceptance evidence

- Endpoint chỉ đọc liệt kê và trả kết quả Template-first, lọc đúng nghỉ phép/tăng ca.
- Evidence mặc định chỉ còn tab Template-first và CCCD; upload HCNS generic không bị xóa.
- Panel metadata/Schema/JSON bên phải được giữ cho cả Template-first và CCCD.
- Browser smoke: một Template-first session, 30 CCCD; held-out và tab generic không hiển thị.

## TF-P1-007 acceptance evidence

- Hero dùng product showcase cho hai biểu mẫu chuẩn thay vì ảnh/visualization PII.
- Showcase mô tả chính xác DOCX → Template → JSON, validation và quality routing.
- Browser smoke xác nhận cả hai biểu mẫu và toàn bộ quality footer hiển thị rõ.

## TF-P1-008 acceptance evidence

- Landing hero giới thiệu HCNS Automation Agent, Template-first, Camunda và Human-in-the-Loop.
- Showcase dùng số template/session/CCCD thật, không thêm taskbar hoặc số liệu giả.
- Web build/tests pass; lint không có error.

## TF-P2-002 acceptance checkpoint

- API/UI nhận `.docx`, `.pdf`, `.png`, `.jpg`, `.jpeg`; panel metadata bên phải được giữ.
- UX mặc định chỉ có một vùng upload; ảnh/PDF hiển thị cạnh field/JSON. Luồng
  OCR/IDP cũ được giữ sau cờ `VITE_SHOW_LEGACY_UPLOAD`.
- File nguồn Template-first được lưu theo session và chỉ phục vụ lại qua endpoint
  loopback `/api/documents/source`.
- DOCX: 10/10 classification, 90/90 required-field exact match, 0 schema error.
- Native PDF: 10/10 classification, 90/90 required-field exact match, 0 schema error.
- Ảnh camera và PDF scan: 6/6 xử lý, 6/6 classification, 0 schema error,
  6/6 `MANUAL_REVIEW`, 0 false `AUTO_CONTINUE`.
- OCR required-field exact match hiện 31/54 (57.41%), chưa đạt gate đã duyệt là 80%.
- Không dùng Ground Truth/native counterpart để bù giá trị OCR; report chỉ chứa aggregate.
- Manifest nguồn khai báo 30 file nhưng thực có 26; 10 tham chiếu `files.image` bị stale.
- Live HTTP smoke ảnh camera trả đúng `LEAVE_REQUEST`, dùng PaddleOCR và bắt buộc
  `MANUAL_REVIEW`; session smoke đã xóa.
- API preview 6 tests và web 9 tests/build pass; full-suite checkpoint trước đó:
  Python 225 tests, Ruff, mypy, hygiene và diff check pass.

## TF-P2-002A implementation checkpoint

- Đã triển khai phục hồi field theo ROI cố định cho hai layout, parser dùng
  nhãn + vị trí hình học, và provenance chỉ chứa field/confidence/box/reason.
- Bộ sáu ảnh khóa đạt 41/54 (75.93%) và PDF scan đạt 36/54 (66.67%) ở lần chạy
  mới nhất; cả hai đều classification 6/6, schema 0, review 6/6, false auto 0.
- Gate 44/54 (81.48%) chưa đạt; lỗi còn lại là tên tiếng Việt động, `reason`
  và `workContent`. Không được mở TF-P2-003 hoặc dùng Ground Truth để bù giá trị.

## TF-P2-003A scope checkpoint

- Version manifest đóng băng `leave-request-v1` và `overtime-request-v1`, ghép
  `templateVersion`, `schemaRef`, `parserVersion` và required fields.
- UAT harness xác thực matrix DOCX/native PDF/ảnh/PDF scan, gate quality và
  aggregate-only reporting trước khi evaluator được chạy.
- TF-P2-003B (execute UAT) đã hoàn tất và pass toàn bộ gate sau khi candidate OCR vượt 44/54.

## TF-P2-002B completion checkpoint

- Trạng thái `DONE`; chỉ một task Template-first được phép triển khai tại một thời điểm.
- Phạm vi field: 4 tên động, 6 `reason`, 3 `workContent`; PDF scan thêm `department`
  và `jobTitle`.
- Không dùng Ground Truth/native twin để điền kết quả và không hardcode tên/nội dung.
- EasyOCR candidate được chọn cho controlled local evaluation: ảnh 48/54 (88.89%),
  PDF scan 45/54 (83.33%); cả hai 6/6 classification, schema errors 0, 6/6
  `MANUAL_REVIEW`, false `AUTO_CONTINUE` 0.
- Native DOCX/PDF vẫn 90/90 required-field exact match. Candidate không dùng
  Ground Truth/native twin để điền giá trị và report aggregate không chứa raw values.
- PaddleOCR là default ở checkpoint lịch sử này; TF-P2-005 đã đổi policy sau full UAT
  và ghi nhận rollback rõ ràng qua `HCNS_TEMPLATE_OCR_BACKEND=paddle`.

## TF-P2-003B completion checkpoint

- Trạng thái `DONE`; version manifest FROZEN_V1 khóa template/schema/parser pairing
  cho `leave-request-v1` và `overtime-request-v1`.
- UAT full matrix chạy đủ `docx`, `pdf`, `image`, `scan_pdf`, mỗi format 10/10
  available/processed; classification 10/10 và schema errors 0.
- Required-field exact match: DOCX 90/90, native PDF 90/90, image 82/90 (91.11%),
  scan PDF 77/90 (85.56%). OCR 20/20 items `MANUAL_REVIEW`, false `AUTO_CONTINUE` 0.
- Fail-closed mismatch test pass; report aggregate-only (`containsRawFieldValues: false`)
  và dataset integrity 30 actual files/30 references/0 stale references.
- Chưa có external deployment side effect; phạm vi kế hoạch hiện tại là local-only.

## TF-P2-004 checkpoint (2026-08-02)

- Parser boundary repair đã commit tại `655f51c`; targeted tests 19/19 pass.
- Paddle `PP-OCRv5_mobile_rec` candidate chỉ đạt 21/54 trên cả ảnh và PDF scan,
  nên không được promote. Classification 6/6, schema 0, OCR `MANUAL_REVIEW`
  6/6 và false `AUTO_CONTINUE` 0.
- Candidate `PP-OCRv5_server_rec` đạt 17/54 trên ảnh khóa và cũng bị loại.
- EasyOCR opt-in rerun đạt 50/54 ảnh và 48/54 PDF scan; cả hai pass quality
  gates. Candidate Paddle không đạt nên checkpoint này được supersede bởi TF-P2-005.

## TF-P2-005 checkpoint (2026-08-02)

- Trạng thái `DONE`; EasyOCR `vi-greedy` được promote làm backend mặc định cho
  ảnh/PDF scan của Template-first. Paddle rollback qua `HCNS_TEMPLATE_OCR_BACKEND=paddle`.
- Full UAT default: DOCX 90/90, native PDF 90/90, image 86/90, scan PDF 82/90;
  classification 10/10 cả bốn format, schema 0, OCR manual review 20/20,
  false auto 0 và report aggregate-only.
- CPU p95: 23.5s/image, 22.6s/scan PDF; model cache 93.99 MiB. Rollback Paddle
  smoke pass; VietOCR không được cài hoặc dùng trong route này.
- Deployment/production-readiness không thuộc kế hoạch hiện tại; không mở lại OCR
  candidate nếu chưa có evidence mới.

## OCR-HO-V2-002 checkpoint (local Ground Truth review gate)

- Đã thêm contract/backend local-only cho 15 CCCD held-out v2: summary, source
  preview, review/save, lock và evaluate-once. Endpoint không đọc prediction trong
  lúc người dùng xác nhận Ground Truth.
- Đã thêm UI `LOCAL GROUND TRUTH REVIEW · CCCD`, gated bởi
  `VITE_SHOW_GROUND_TRUTH_REVIEW=true`. Mỗi ảnh có 8 field, checkbox
  `Không có trên ảnh`, và hai assertion bắt buộc kiểm tra chữ/dấu với ảnh gốc.
- Prediction snapshot vẫn sealed ngoài Git; summary thực tế đang ở
  `PENDING_HUMAN_CONFIRMATION`, 4/14 tài liệu trong metric đã review, evaluate
  chưa chạy.
- Scope amendment: `CCCD-HO-005` được xác nhận là ảnh mặt sau
  (`OUT_OF_SCOPE_BACK`), không đánh dấu 8 field là không có và không đưa vào
  metric. Source audit vẫn giữ 15 ảnh; metric denominator còn 14 ảnh.
- Ground Truth và ảnh nguồn tiếp tục nằm ngoài repository tại private root; không
  ghi PII vào commit/report. Chỉ sau khi người dùng lưu đủ 14 tài liệu hợp lệ,
  giữ ảnh loại ở trạng thái `EXCLUDED`, và bấm khóa mới cho phép evaluate đúng
  một lần.
- Validation: `tests/test_cccd_heldout_review.py` 5 passed; web build và rendered
  HTML 9 passed; template API regression 25 passed; compileall và Ruff cho module
  mới/script/test đều pass.
- Evaluate-once đã chạy đúng một lần sau khi khóa Ground Truth: 14 tài liệu hợp lệ,
  112 field. Phase 11.5/11.6 đều đạt strict exact match 50.00%, ASCII exact
  match 50.89%, CER 80.71%, DER 16.14%; promotion gate giữ
  `SHADOW_REVIEW_ONLY` vì không đạt accepted precision/field presence và còn một
  sensitive false acceptance. Không có exact regression và không promote model.

## OCR-HO-V2-003 checkpoint (post-evaluation local inspector)

- Đã thêm endpoint read-only `/cccd-heldout/review/evaluation?id=...`; endpoint
  chỉ đọc Ground Truth và sealed prediction sau khi queue đã `CONFIRMED` và
  evaluate-once đã tạo report. Trong lúc review hoặc trước evaluation, prediction
  tiếp tục bị chặn.
- Localhost hiển thị output theo từng ảnh và 8 field: Ground Truth, Phase 11.5,
  Phase 11.6, strict/ASCII match, status/error class, confidence và ROI bbox.
  `CCCD-HO-005` không có output vì vẫn ngoài metric.
- Dữ liệu chi tiết chỉ được phục vụ loopback từ private root; không ghi raw OCR,
  Ground Truth hoặc prediction vào Git/report công khai.
- Validation: targeted review tests 5 passed, full Python suite 248 passed / 16
  subtests, web build + rendered HTML 10 passed, module Ruff/compileall passed,
  repository hygiene passed.

## OCR-HO-V2-004 checkpoint (development regression, 2026-08-03)

- OCR-HO v1.1 keeps the orientation policy at `fixed_0_degree`; 90°/180°/270°
  variants are not selected or evaluated. Output carries schema/recognizer
  version `1.1.0`, `DEVELOPMENT_ONLY`, and always requires `MANUAL_REVIEW`.
- Parser changes add bounded bilingual-label cleanup, typo aliases for origin,
  residence, and expiry labels, geometry-aware multiline address selection, and
  remove the unsafe whole-page expiry-date fallback. No Ground Truth or sibling
  document is used to fill a value.
- Development comparison uses the archived, user-reviewed 15-document dataset
  (120 fields; all selected rotations were 0°). Baseline Phase 11.5: strict
  exact 60.00%, ASCII exact 61.67%, CER 43.60%, DER 12.65%, field presence
  95.83%. OCR-HO v1.1: strict exact 36.67%, ASCII exact 40.00%, CER 50.75%,
  DER 17.00%, field presence 70.00%.
- Gate decision is `DEVELOPMENT_FAIL`: schema errors 0 and manual-review policy
  passed, but exact regression (33 fields), presence, CER/DER, and no-regression
  gates failed. `productionPromotionAllowed=false`; the official 14-document
  held-out evaluate-once report remains immutable and was not rerun.
- Localhost smoke output is available as OCR-HO v1.1 with `fixed 0°`; this is a
  shadow development build, not a production promotion.

## OCR-HO-V2-005 checkpoint (guarded candidate recovery, 2026-08-03)

- Candidate policy `ocr-ho-v2-005-guarded-vietnamese-candidate-recovery` v1.2.0
  ranks only sealed Phase 11.5 OCR evidence. It removes bilingual-label and
  neighboring-line contamination, then applies a recovery only when the
  baseline is field-locally unsafe and at least two recognizer families agree.
- Orientation remains `fixed_0_degree`; every candidate field is forced to
  `MANUAL_REVIEW`, schema errors are 0, and no Ground Truth/native twin is
  passed to the selector. The official 14-document evaluate-once artifact was
  not read or mutated.
- Development replay: 15 archived reviewed images / 120 fields. Baseline
  strict/ASCII exact 60.00%/61.67%, CER 43.60%, DER 12.65%, presence 95.83%.
  Guarded candidate strict/ASCII exact remains 60.00%/61.67%, CER improves to
  43.06%, DER remains 12.65%, presence remains 95.83%; exact improvements and
  regressions are both 0.
- Gate is `DEVELOPMENT_PASS` with `productionPromotionAllowed=false`: the
  result is a non-regressing shadow checkpoint, not a production promotion.
  Only 1 guarded recovery was applied; 12 of 13 baseline-risk fields remain
  review-only because candidate evidence is insufficient or unsafe.
- Validation: targeted OCR-HO-V2-005 tests 5 passed; evaluator completed on
  the 15-document archive; report is aggregate-only and stored outside Git.
- Next task should add fresh field-level ROI/recognizer evidence for the
  unresolved names, sex/nationality, and origin/residence fields before any
  runtime promotion or held-out reevaluation.

## OCR-HO-V2-008 checkpoint (token-alignment candidate, 2026-08-03)

- Candidate `OCR-HO-V2 v11.8.1` group token sequence sau label/Unicode cleanup,
  yêu cầu hỗ trợ từ ít nhất hai recognizer family và khôi phục separator cấu trúc
  cho `placeOfOrigin`; `placeOfResidence` vẫn dùng guarded v11.7 selector.
- Development replay 15 ảnh / 120 field, fixed 0°: strict exact 60.00% ->
  60.83%, ASCII exact 61.67% -> 63.33%, CER 43.60% -> 42.47%, DER
  12.65% -> 12.25%, presence 95.83% và region selection 81.67%.
- Exact improvement/regression là 1/0, schema errors 0, manual review 120/120.
  Gate `DEVELOPMENT_PASS`, nhưng `productionPromotionAllowed=false` theo yêu
  cầu; không promote, không đổi localhost primary và không chạy held-out.
- Aggregate report private-only: `CCCD_OCR_HO_V2_008_DEVELOPMENT_COMPARISON`.

## OCR-HO-V2-007 checkpoint (address ROI + Unicode replay, 2026-08-03)

- Candidate `OCR-HO-V2 v11.7.1` chi thay the co dieu kien hai field
  `placeOfOrigin` va `placeOfResidence`; cac field con lai duoc giu tu Phase
  11.5. ROI bat dau tu cung dong label, dung truoc label ke tiep, lam sach label
  song ngu/ngay het han va chi sua mojibake Unicode co the dao nguoc.
- Replay development tren 15 anh / 120 field, co dinh 0° va `MANUAL_REVIEW`
  100%: strict/ASCII exact giu 60.00%/61.67%; CER giam 43.60% -> 43.27%;
  DER giam 12.65% -> 12.25%; presence giu 95.83%; region selection tang
  73.33% -> 81.67%.
- Exact improvement/regression la 0/0, schema errors 0. Gate la
  `DEVELOPMENT_FAIL` vi policy yeu cau toi thieu mot exact improvement. Khong
  promote candidate, khong doi localhost primary, khong doc hoac sua held-out
  evaluate-once. Bao cao aggregate private-only.

## OCR-HO-V2-011 checkpoint (deterministic address ROI, 2026-08-04)

- Implemented `phase11_9_cccd_v2.py` as a shadow-only candidate. It derives
  `placeOfOrigin`/`placeOfResidence` crops from residence/expiry label geometry
  and never reads Ground Truth for candidate selection.
- The replay runner now supports explicit `--paddle-only`; this run used only
  `paddle_ppocrv5` because optional EasyOCR/VietOCR packages were unavailable.
- Development replay covered 15 reviewed images / 120 fields at fixed 0
  degrees. Strict exact stayed 60.00%, ASCII exact moved 61.67% -> 62.50%,
  CER improved 43.60% -> 41.44%, but DER regressed 12.65% -> 15.81% and no
  exact improvement was observed (0 improvements / 0 regressions).
- Schema errors were 0 and all 120 fields stayed `MANUAL_REVIEW`. Gate is
  `DEVELOPMENT_FAIL`; `productionPromotionAllowed=false`. Do not promote,
  change localhost primary, or reopen the held-out evaluate-once artifact.
- Aggregate report is private-only:
  `CCCD_OCR_HO_V2_011_DEVELOPMENT_COMPARISON.{json,md}`.

## OCR-HO-V2-012 checkpoint (full recognizer replay, 2026-08-04)

- Reused the locked private secondary runtime with EasyOCR 1.7.2, VietOCR
  0.3.13 and CPU Torch; all four EasyOCR/VietOCR model hashes passed the
  policy lock. The old venv launcher was bypassed with the current Python
  runtime and an isolated secondary `PYTHONPATH`; Paddle primary remained in
  `D:\venv_paddle`.
- Fixed an existing Camunda adapter eager-import cycle with lazy runtime
  exports; this preserves the public adapter names and lets the OCR runner
  import safely.
- Full replay covered 15 reviewed images / 120 fields at fixed 0 degrees:
  strict exact 60.00% -> 60.83%, ASCII exact 61.67% -> 62.50%, CER 43.60%
  -> 42.09%, DER 12.65% -> 11.46%, presence 95.83%, region selection
  73.33% -> 83.33%, exact improvements/regressions 1/0.
- Schema errors were 0 and all 120 fields stayed `MANUAL_REVIEW`.
  `DEVELOPMENT_PASS` is recorded, but `productionPromotionAllowed=false`;
  no localhost primary or held-out evaluate-once artifact was changed.
- Aggregate report remains private-only:
  `CCCD_OCR_HO_V2_011_DEVELOPMENT_COMPARISON.{json,md}`.

## OCR-HO-V2-013 checkpoint (promotion review and local canary, 2026-08-04)

- The shadow API now selects the newest private v11.9.1 development artifact
  when `CCCD_OCR_HO_V2_011_DEVELOPMENT_COMPARISON.json` is present, while
  retaining the v11.8 fallback for older synthetic/test roots.
- Localhost canary is exposed through the existing shadow routes with schema
  `ocr-ho-v2-013-promotion-review/1.0.0`, candidate `11.9.1`, policy
  `phase11.9-v2-deterministic-address-roi`, 15 development images, and
  `groundTruthLoaded=false`. The browser label is versioned dynamically.
- The development gate remains `DEVELOPMENT_PASS`, but
  `productionPromotionAllowed=false`; review counts are `PENDING=15` and no
  review decision was written automatically. The primary runtime and official
  held-out evaluate-once artifact are unchanged.
- Local smoke: `GET /health`, `GET /ocr-ho-v2/shadow/summary`, and one detail
  preview all returned successfully on loopback API port 8765; the web shell
  returned HTTP 200 on `http://localhost:3000/`.

## OCR-HO-V2-009 checkpoint (local shadow UAT, 2026-08-03)

- Added a private-only inspector for candidate `OCR-HO-V2 v11.8.1` over the
  existing 15-document development archive. The UI shows the source image,
  Phase 11.5 baseline, Phase 11.8.1 candidate, changed/protected field tags,
  ROI bbox, confidence and recognizer profiles.
- The inspector reads `phase11_5/identity_card.json` and
  `phase11_8_v2/field_consensus.json` only; it does not load Ground Truth and
  does not alter the Template-first or CCCD primary runtime.
- Local reviews are persisted outside Git in
  `output/phase11/OCR_HO_V2_009_SHADOW_UAT_REVIEWS.json`. Each document
  requires source comparison, changed-field inspection and confirmation that
  the result remains `MANUAL_REVIEW` before a decision is saved.
- API endpoints: `GET /ocr-ho-v2/shadow/summary`,
  `GET /ocr-ho-v2/shadow/document?id=...&mode=detail|preview|source`, and
  `POST /ocr-ho-v2/shadow/review?id=...`.
- Status remains `REVIEW`: development gate is still
  `DEVELOPMENT_PASS`, but `productionPromotionAllowed=false`; no held-out
  evaluate-once was rerun and no promotion was performed.
- Validation: Python shadow UAT/API tests 3 passed; rendered web tests 11
  passed; web ESLint 0 errors (23 pre-existing warnings); Ruff passed for new
  module/tests and `E501` passed for the API changes. Web build was not run
  because the sandbox denies writes to `node_modules/.vite-temp`.

## OCR-HO-V2-006 checkpoint (targeted ROI/recognizer replay)

- Candidate `OCR-HO-V2 v11.6.1` chạy ROI/recognizer mới cho năm field mục tiêu:
  `fullName`, `sex`, `nationality`, `placeOfOrigin`, `placeOfResidence`; ba field
  còn lại được bảo vệ bằng Phase 11.5. Chính sách vẫn cố định 0 độ và
  `MANUAL_REVIEW` 100%.
- Replay development trên 15 ảnh / 120 field: strict/ASCII exact giữ
  60.00%/61.67%; CER giảm 43.60% -> 42.52%; presence giữ 95.83%; DER tăng
  12.65% -> 13.83%. Không có exact improvement hoặc exact regression; schema
  error 0.
- Gate `DEVELOPMENT_FAIL` vì DER tăng và chưa có exact improvement. Không
  promote runtime, không đọc/sửa held-out evaluate-once, không đưa raw PII vào
  Git. Báo cáo aggregate chỉ nằm ở private output.

## LOCAL-SCOPE-001 - Mentor-safe localhost (DONE)

- Scope: hide unrelated/held-out/private review data from the default localhost
  view without deleting files or changing immutable evaluation artifacts.
- Done: overview fetches only active template sessions unless a private review
  flag is enabled; dashboard tabs and review summaries follow the same flags.
- Docs updated: root README, OCR Lab README, WORKFLOWS, PROJECT_STATE and
  HANDOFF. Camunda is unchanged.

### DATA-15-PREDICTION-INSPECTOR - Review predictions before scoring (DONE/DEV HOLD)

- Localhost exposes the new 12-document prediction-only split with field-level
  provenance; it intentionally shows no EM because user-authoritative Ground
  Truth has not been supplied.
- The earlier 41.96% aggregate is provisional self-annotation only. Do not use
  it for promotion; obtain/correct Ground Truth, then run a fresh dev aggregate.

### DATA-15-GT-REVIEW - Official annotation queue (READY/DRAFT)

- Fresh private draft: `C:\tmp\bo10-official-ground-truth-draft-20260805.json`;
  12 documents / 112 fields, all pending and prediction-blind.
- Review in localhost `DATA-08 · 4 contract case review`; save each case,
confirm every field, then SEALED. Benchmark remains intentionally unrun.

### DATA-15-GT-SEALED - GroundTruth ready for development scoring (READY)

- Official GroundTruth is sealed: 12/12 documents and 112/112 fields confirmed;
  predictions remain unopened.
- Next: run the separate development aggregate comparison only. Keep the old
  evaluate-once artifact immutable.

### DATA-15-DEV-AGGREGATE - Official comparison completed (HOLD)

- Development-only comparison used the SEALED 112-field GroundTruth and the
  DATA-13 prediction artifact without changing the old evaluate-once output.
- Strict exact is `30/112` (`26.79%`); accepted long-text policy is `43/112`
  (`38.39%`). Classification is `11/12`, schema errors `0`; accepted family
  rates are Contract `16/42`, CV `27/50`, IELTS `0/20`.
- DATA-13 localhost now loads the private report and shows field-level
  GroundTruth/prediction/evidence. Next: fix parser/OCR errors revealed by the
  comparison, then rerun development-only; do not promote or reopen GT.

### DATA-16-PARSER-V2 - Contract/CV parser/layout fixes (DONE / HOLD)

- Replaced fixed-line assumptions for native Contract/CV extraction with
  section-aware and narrative/layout-aware parsing. Native Contract accepted
  rate is `40/42`; CV accepted rate is `42/50` on the fresh 12-document split.
- Fresh private artifacts:
  `C:\tmp\bo10-dev-predictions-data13-parser-v2-20260806.json`,
  `C:\tmp\bo10-dev-aggregate-comparison-parser-v2-20260806.json`, and marker.
  Strict overall `69/112`; accepted text `82/112`; classification `11/12`;
  schema errors `0`; decision `HOLD`.
- Localhost is wired to this report. IELTS/certificate (`0/20`) and scanned CV
  remain the next bottleneck; OCR is still forced to manual review.
- Preserve the sealed GroundTruth and old evaluate-once artifacts. The next
  comparison must create a new private prediction/report/marker set.

### DATA-17-OCR-HYBRID - Certificate/IELTS and scanned-CV OCR (DONE / DEV HOLD)

- Added local EasyOCR `vi+en` for scanned CV and local PaddleOCR layout parsing
  for IELTS; no document is sent to cloud. Native documents keep native parsing.
- Fresh development-only comparison: strict `90/112` (`80.36%`), accepted
  text `104/112` (`92.86%`); Contract `40/42`, CV `30/50` strict / `44/50`
  accepted, IELTS `20/20`. Classification `12/12`, schema errors `0`.
- All 5 image/scan documents remain `MANUAL_REVIEW`; false auto-continue `0`,
  `UNSUPPORTED_NO_OCR` `0`. DATA-13 localhost shows field-level
  GroundTruth/prediction/evidence and mismatch reason.
- Artifacts: `C:\tmp\bo10-dev-predictions-data13-ocr-v7-20260806.json`,
  `C:\tmp\bo10-dev-aggregate-comparison-ocr-v7-20260806.json` and marker.
  `evaluateOnceArtifactTouched=false`; promotion is disabled. Remaining work
  is CV narrative OCR coverage and the Contract representative-name subset.

### DATA-18-CV-SCAN-RECOVERY - DONE / DEV HOLD (2026-08-06)

- Added geometry-aware OCR extraction for CV `education`, `experience` and
  `skills`, using page bbox/column bounds and same-line grouping. Existing family
  parsing remains the fallback when geometry is unavailable; schema/API/native
  parser and OCR engine are unchanged.
- Added a synthetic two-column/interleaved-heading regression in
  `tests/test_external_dataset_prediction.py`. Scan outputs remain
  `MANUAL_REVIEW`; no confidence-based fallback promotion was introduced.
- Fresh v2 development aggregate: strict `90/112`, accepted `105/112`, Contract
  `40/42`, CV `30/50` strict / `45/50` accepted, IELTS `20/20`, classification
  `12/12`, schema errors `0`, raw presence `99/112`. Accepted text remains
  additive and does not replace strict EM; the CV strict gate remains HOLD.
- Private artifacts: `C:\tmp\bo10-dev-predictions-data18-cv-recovery-v2.json`,
  `C:\tmp\bo10-dev-aggregate-data18-cv-recovery-v2.json` and its marker. The
  sealed GroundTruth and historical evaluate-once artifact were not modified.
- Validation: targeted pytest `21 passed`; compileall passed; new Ruff import/
  closure checks passed; full-file Ruff has 14 pre-existing findings.
- Next READY task: `DATA-19-CONTRACT-SEMANTIC-NORMALIZATION`; later regression,
  benchmark, corpus, held-out and evaluate-once tasks remain sequential/gated.

### DATA-19-CONTRACT-SEMANTIC-NORMALIZATION - DONE / DEV HOLD (2026-08-06)

- Added party-bounded Contract extraction: representative is searched only in
  `Bên A`, employee name only in `Bên B`; missing explicit labels use the same
  bounded party slice rather than a whole-document fallback.
- Person fallback normalization removes `Ông`/`Bà` and trailing role/gender/date
  labels while preserving source characters. No name lexicon, GroundTruth lookup,
  schema/API change, confidence promotion, or scan policy change was added.
- Added synthetic regressions for interleaved parties and fallback labels. Fresh
  development aggregate remains strict `90/112`, accepted `105/112`, Contract
  `40/42`, CV `30/50` strict / `45/50` accepted, IELTS `20/20`, classification
  `12/12`, schema errors `0`, scan manual-review `5/5`, false auto `0`.
- Added an evaluator-only, symmetric semantic metric for Contract
  `employee_name` and `employer_representative`: leading honorifics, role suffixes
  and casing are normalized on both prediction and sealed GroundTruth. Raw strict
  EM remains unchanged and remains the gate metric; semantic Contract is `42/42`
  and overall semantic is `92/112`.
- Fresh semantic aggregate remains `HOLD` because raw strict is `90/112` overall
  and `40/42` for Contract; accepted text remains a separate metric.
- Private artifacts: `C:\tmp\bo10-dev-predictions-data19-contract-normalization-v2.json`,
  `C:\tmp\bo10-dev-aggregate-data19-contract-normalization-semantic-v2.json` and its marker.
- Validation: targeted pytest `24 passed`; selected Ruff and compileall passed; no
  GroundTruth/evaluate-once artifact was modified.
- Next READY task: `DATA-20-REGRESSION-AND-GATE-HARNESS`; held-out/evaluate-once remain gated.

### DATA-20-REGRESSION-AND-GATE-HARNESS - DONE / DEV HOLD (2026-08-06)

- Added evaluator metrics `applicableFieldCount`, `applicableFieldPresenceCount`,
  `applicableCompletenessRate`, `sensitiveFalseAcceptanceCount` and
  `parserCorrectRegressionCount`; raw presence, accepted text and semantic metrics
  remain separately reported.
- Added deterministic gate harness for strict overall/per-family `>=80%`, applicable
  completeness `>=95%`, classification `>=95%`, schema `0`, sensitive false
  acceptance `0`, parser regression `0`, scan manual-review and fallback `+10pp`.
- Fixed development comparison used DATA-18-v2 baseline and DATA-19-v2 candidate:
  same set `12/12` and scan subset `5/5`, parser regressions `0`, applicable completeness
  `99/99`, scan strict `27/30`, but strict CV is `30/50` and fallback scan improvement
  is `0pp`; decision is `HOLD`.
- Private artifacts: `C:\tmp\bo10-dev-aggregate-data20-regression-gates-v4.json`,
  `C:\tmp\bo10-dev-data20-gate-report-v4.json` and their markers. No GroundTruth,
  evaluate-once or production API/schema was changed.
- Validation: targeted pytest `27 passed`; selected Ruff and compileall passed;
  `scripts/validate_longrun_state.py` and `git diff --check` passed.
- DATA-21 is implemented but held by the local CPU runtime initialization budget;
  DATA-22 remains blocked pending approved corpus rights/retention and minimum counts.

| LOCAL-PRIVATE-DATA-AUTHORIZED-REPLAY | DONE / HOLD | 2026-08-10 | Existing DATA-22 private development corpus replayed locally with PaddleOCR CPU; 68 predictions, 2 unsupported formats retained as MANUAL_REVIEW, 27/27 scans MANUAL_REVIEW. Aggregate-only report is private; no GroundTruth/evaluate-once opened. | No promotion or held-out claim; strict/accepted/completeness not computed without independent GroundTruth. |

### PDF-001I-R1-DATA31-MISMATCH-RECOVERY — DONE / QUALITY HOLD (2026-08-20)

- Fixed the general IELTS credential parser rule: select TRF/Form Number
  context, exclude validation/brand/URL text, and preserve identifier
  characters. Parser version is `2.2.2`; no document-specific value was added.
- The official scope-aware DATA-31 baseline remains `72/109` strict and
  `80/109` accepted. A separate 8-page EasyOCR diagnostic replay reached
  `64/109` and `71/109`, so it was not promoted or wired into localhost.
- Direct mixed Template-first replay hit a native Torch/EasyOCR access
  violation after partial processing and remains `NOT MEASURED`.
- Gate remains `105/109` strict plus `109/109` accepted. CAM-001 is still
  blocked pending the Product/HR semantics decision and a stable full replay.
- Validation: targeted `66 passed`, full Python `576 passed`, Ruff,
  compileall and repository hygiene passed. No commit/push/PR was made.
