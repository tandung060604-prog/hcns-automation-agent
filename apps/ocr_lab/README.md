# OCR Lab chạy hoàn toàn trên máy local

`apps/ocr_lab` là giao diện human review cho năm loại tài liệu VinHRIS:
Đơn nghỉ phép, Đơn tăng ca, CV, Hợp đồng thử việc và IELTS. Source code nằm
trong repository; tài liệu thật, Ground Truth, OCR output và model weights luôn
nằm ngoài Git.

## Cấu trúc và ranh giới

- `web/`: giao diện tại `http://localhost:3000`.
- `api/`: API tại `http://127.0.0.1:8765`.
- DOCX/PDF có text dùng Template-first; ảnh/PDF scan trong scope dùng OCR local.
- Mọi hồ sơ demo phải qua `MANUAL_REVIEW`; không tự động chấp nhận.
- API chỉ đọc/ghi dưới `--data-root` do người vận hành cung cấp.

Frontend đóng gói bốn mẫu DOCX tại `web/public/templates/`: CV v2, hợp đồng
thử việc v2, đơn nghỉ phép v1 và đơn tăng ca v1. IELTS chỉ nhận PDF/ảnh scan.

## Chạy local

Chuẩn bị dependency một lần:

```powershell
python -m pip install -e ".[dev]"
Set-Location apps\ocr_lab\web
npm ci
```

Khởi động từ thư mục gốc repository:

```powershell
.\apps\ocr_lab\api\start_dashboard.ps1 `
  -DataRoot "C:\demo-data"
```

Upload được kiểm tra theo nội dung: giới hạn kích thước/trang, format mismatch,
PDF mã hóa, Office macro, archive path và archive expansion đều bị chặn trước
parser/OCR. Không bật các màn hình private evidence khi demo mentor.

## Luồng demo

```text
Upload → kiểm tra an toàn → native parser hoặc OCR local
       → phân loại → trích xuất có evidence → Human Review
```

USER tải DOCX/PDF/JPG/PNG thuộc allowlist, kiểm tra dữ liệu rồi nộp HR.
HR đối chiếu với preview hoặc source và duyệt, yêu cầu sửa hoặc từ chối.
DOCX được tải về thay vì preview trực tiếp trong trình duyệt.

## Gate hiện hành

- Smoke năm loại: `10/10` process, phân loại, nộp HR và tải source.
- Preview: `6/6` input không phải DOCX.
- DATA-31 development evidence giữ nguyên: `104/109` strict, `108/109`
  accepted; Contract `42/44`, CV `42/45`, IELTS `20/20`.
- Schema errors và sensitive false acceptances: `0`.
- **Demo Gate: PASS. Production Gate: HOLD.**

## Kiểm thử

```powershell
$env:PYTHONPATH=(Resolve-Path 'src').Path
python -m pytest -q
Set-Location apps\ocr_lab\web
npm test
```

Không commit `node_modules`, `.next`, `dist`, `.wrangler`, file upload, output,
Ground Truth private hoặc model weights.
