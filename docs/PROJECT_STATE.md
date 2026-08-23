# Project State

Current milestone: PR #44 Cloudflare/MVP đã merge vào `main`
Checkpoint task: `DATA-31-QUALITY-RECOVERY-R8`
Next action: giữ CAM-001 blocked theo quality gate; chọn P0 task kế tiếp sau khi review backlog
Archive: `docs/archive/PROJECT_STATE_HISTORY_2026-08-20.md`

Repository:
- Active product branch: `main` (MVP demo + Cloudflare deploy đã tích hợp).
- PR #44 `feat/deploy-cloudflare` → `main` đã merge tại `1b3ffc0b161a1fbb009ad7b8ddc88c3e3549910f` (2026-08-21).
- Nhánh tính năng vẫn giữ ở `1434b07` và đã đồng bộ với `origin/feat/deploy-cloudflare`; chỉ có checkpoint docs đang được ghi nhận ở nhánh tracking hiện tại.

## Verified current result

- DATA-31 private R7 (from `main`): 13/13 documents, Template-first + EasyOCR,
  parser `structured-hr/family-layout/2.2.8`; metrics `104/109` strict / `108/109` accepted.
- Unified Contract / CV / IELTS parser path via `src/hcns_agent/templates/structured_hr.py`.
- Downloadable blanks under `apps/ocr_lab/web/public/templates/`:
  `cv-v2.docx`, `probation-contract-v2.docx`, `leave-request-v1.docx`,
  `overtime-request-v1.docx`. IELTS uses PDF/image scan (no blank DOCX).
- Local product runtime remains Template-first + EasyOCR; Paddle is explicit rollback.
- MVP demo (this branch) remains the primary surface: login/RBAC, upload-first scan,
  HR queue, in-app notification, history/evidence archive, Cloudflare public deploy.
- Camunda upload types include Leave, OT, CV, CERTIFICATE (IELTS), EMPLOYMENT_CONTRACT.
- PR #44 verification: Python 3.10, Python 3.12 và frontend CI đều đạt; không có review/comment thread tồn đọng.

## Residual / notes

- DATA-31 gate still HOLD vs `105/109` strict on main quality track.
- R8 decision A đã ghi nhận: `job_title` tiếp tục ưu tiên `role_title` cho downstream; `professional_title` và `role_title` giữ additive để HR đối chiếu. Không sửa parser/Ground Truth theo tài liệu cụ thể.
- DATA-31 gate vẫn HOLD ở `104/109` strict và `108/109` accepted; CAM-001 chưa được mở.
- Formal Camunda promotion and real HRIS remain out of scope.
