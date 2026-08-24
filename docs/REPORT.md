# Báo cáo Demo Gate năm loại — 2026-08-24

## Kết luận

**Demo Gate: PASS. Private Dataset Gate: NOT MEASURED. Cloudflare: BLOCKED.
Production Gate: HOLD.**

Sản phẩm chỉ quảng bá và nhận Đơn nghỉ phép, Đơn tăng ca, CV, Hợp đồng thử
việc và IELTS. Tất cả kết quả đi Human Review; false auto-continue bằng `0`.

## Smoke matrix

Smoke dùng fixture tổng hợp, không chứa PII hoặc dữ liệu DATA-31.

| Loại | Input | Process | Detect | HR | Source | Preview |
|---|---|---:|---:|---:|---:|---:|
| Leave | DOCX + PDF | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 |
| OT | DOCX + PDF | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 |
| CV | DOCX + PDF | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 |
| Contract | DOCX + PDF | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 |
| IELTS | JPG + PNG | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| **Tổng** | **10** | **10/10** | **10/10** | **10/10** | **10/10** | **6/6** |

Regression riêng xác nhận IELTS PNG có nhiễu giống giấy tờ định danh vẫn được
phân loại thành `CERTIFICATE` khi có evidence `IELTS` / `band score`.

## API và UI boundary

- `/api/templates` trả đúng năm loại active.
- Upload ngoài allowlist bị từ chối trước khi tạo session hoặc workflow.
- Camunda không khởi tạo document type ngoài allowlist.
- Route review/download của workstream đã đóng trả `404`.
- Mentor UI không có lựa chọn, tab, action hoặc copy ngoài năm loại active.

## Quality evidence

DATA-31 không được chạy lại hoặc chỉnh Ground Truth trong checkpoint này. Số
đo development đã khóa giữ nguyên: `104/109` strict, `108/109` accepted;
Contract `42/44`, CV `42/45`, IELTS `20/20`; schema errors `0`; sensitive
false acceptances `0`.

Production promotion vẫn HOLD cho đến khi đạt tối thiểu `105/109` strict và
`109/109` accepted cùng các gate độc lập. Kết quả smoke tổng hợp không thay thế
held-out có quyền sử dụng.

Snapshot private được owner cho phép có `103` tài liệu / `131` trang và
`103/103` hash đúng manifest. `BENCH-5DOC-001` đã khóa `74` business groups vào
split `62/20/21` và tạo sidecar prediction-blind gồm `1.307` field slots cùng
`43` trang transcription. Sidecar còn `DRAFT`, chưa có field được xác nhận; vì
vậy chưa có field accuracy hợp lệ và baseline vẫn bị chặn.

## Lệnh xác minh

```powershell
$env:PYTHONPATH=(Resolve-Path 'src').Path
.\.venv\Scripts\python.exe -m pytest tests/test_template_first.py tests/test_template_first_api.py tests/test_deploy_public_security.py -q
.\.venv\Scripts\python.exe -m pytest -q
npm --prefix apps/ocr_lab/web test
```

## Cloudflare handoff và rollback

Không deploy, commit hoặc push trong checkpoint này. Cloudflare chỉ được mở sau
khi private benchmark Gate trong `docs/FIVE_DOC_EVALUATION.md` đạt đủ. Khi đó,
owner review/merge và team dùng `deploy_public.py` với dữ liệu tổng hợp/được
phép; kiểm tra `/health`, `/workspace` và smoke năm loại trước buổi trình bày.

Nếu smoke sau merge thất bại, dừng tunnel/process hiện hành và revert commit
thay đổi này; không khôi phục route ngoài allowlist bằng cấu hình tạm thời.

## Kết quả kiểm thử cuối ngày

- HTTP E2E và focused API/Cloudflare boundary: `5 passed`; test chính đi đủ
  `10/10` case qua process, classification, HR, source và preview.
- Full Python suite: rerun sạch `616 passed` trong `66,82 giây`. Lần chạy trước
  từng gặp một Windows atomic file-lock tạm thời; test liên quan PASS khi chạy
  riêng và lỗi không tái hiện ở full rerun.
- CI Ruff: PASS; mypy Python 3.10/3.12: PASS; compileall: PASS.
- Repository hygiene và LongRun state: PASS.
- Vinext build + rendered frontend tests: `16/16`.
- ESLint: `0 errors`, `24` non-blocking warnings; production dependency audit:
  `0 vulnerabilities`.
- Trang mentor standalone đã kiểm tra desktop `1280x720`, mobile `390x844`,
  không overflow ngang, hai ảnh load thành công và console error bằng `0`.

Trang tổng kết để trình bày nằm tại
[`MENTOR_FINAL_PRESENTATION.html`](MENTOR_FINAL_PRESENTATION.html).
