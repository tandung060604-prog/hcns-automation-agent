# VinHRIS Document AI

VinHRIS là MVP xử lý tài liệu HCNS chạy local hoặc self-hosted. Hệ thống nhận
tài liệu, chọn native parser hoặc OCR, chuẩn hóa về JSON có schema, lưu bằng
chứng tại máy vận hành và chuyển mọi kết quả sang Human Review trước khi dùng
trong nghiệp vụ.

> **Checkpoint bàn giao, 24/08/2026:** Demo Gate `PASS`, Cloudflare runtime
> preflight `PASS`, GitHub Pages presentation `PASS`.

[Xem technical case study trên GitHub Pages](https://tandung060604-prog.github.io/hcns-automation-agent/presentation/).
Bản bàn giao giữ tương thích với Vinext, `deploy_public.py` và baseline
Cloudflare đã merge qua PR #44.

## Phạm vi sản phẩm cuối

Sản phẩm chỉ quảng bá và tiếp nhận năm loại tài liệu sau:

| Tài liệu | Mã chuẩn | Nguồn chính | Quyết định workflow |
|---|---|---|---|
| Đơn nghỉ phép | `LEAVE_REQUEST` | DOCX, PDF | `MANUAL_REVIEW` |
| Đơn tăng ca | `OVERTIME_REQUEST` | DOCX, PDF | `MANUAL_REVIEW` |
| CV | `CV` | DOCX, PDF | `MANUAL_REVIEW` |
| Hợp đồng thử việc | `EMPLOYMENT_CONTRACT` | DOCX, PDF | `MANUAL_REVIEW` |
| IELTS | `CERTIFICATE` | JPG, PNG, PDF | `MANUAL_REVIEW` |

CCCD đã được đóng khỏi bề mặt sản phẩm với trạng thái
`CLOSED / PAUSED / NOT_PRODUCTION_READY`. API không quảng bá, không nhận upload,
không khởi tạo Camunda và không mount route review/download CCCD. Code, schema,
parser và test tương thích được giữ để nghiên cứu lại sau. Hồ sơ kỹ thuật nằm tại
[`docs/archive/CCCD_PAUSED_2026-08-24.md`](docs/archive/CCCD_PAUSED_2026-08-24.md).

## Hệ thống đã hoàn thành

- Intake đa định dạng có kiểm tra extension, kích thước, nội dung và đường dẫn.
- Native-first cho DOCX/PDF có text; OCR chỉ chạy khi nguồn thật sự cần OCR.
- OCR backend có thể chọn `auto`, `easyocr` hoặc `paddle`; profile hiện hành ưu
  tiên EasyOCR và giữ PaddleOCR làm rollback explicit.
- Phân loại đóng theo allowlist năm loại; evidence `IELTS` hoặc `band score`
  được ưu tiên thành `CERTIFICATE`, kể cả PNG có nhiễu giống giấy tờ định danh.
- Parser theo family, schema validation, provenance, source download và preview.
- Luồng `USER -> HR_REVIEWER -> USER`, thông báo trong ứng dụng, audit và kiểm
  tra quyền truy cập theo vai trò/quan hệ.
- Camunda 7 là orchestration tùy chọn. Process variables chỉ chứa scalar hoặc
  opaque reference, không chứa raw OCR hay giá trị trích xuất nhạy cảm.
- Website Vinext có landing page, workspace, hàng đợi HR và đường build cho
  Cloudflare; toàn bộ tab chẩn đoán cũ được ẩn khỏi mentor surface.

## E2E cuối ngày

E2E chạy lại ngày 24/08/2026 bằng HTTP server thật trên local và 10 fixture tổng
hợp, hai case cho mỗi loại. Test upload file, xử lý, phân loại, tạo workflow,
đưa sang HR, tải source và preview. Không dùng PII hoặc artifact DATA-31.

| Gate | Kết quả mới |
|---|---:|
| Process | `10/10` |
| Phân loại đúng | `10/10` |
| Đưa sang HR Review | `10/10` |
| Tải source | `10/10` |
| Preview file không phải DOCX | `6/6` |
| IELTS PNG regression | `CERTIFICATE` |
| Schema error | `0` |
| False auto-continue | `0` |
| CCCD/API boundary | `PASS` |

Leave và OT đạt `100%` phân loại và required-field extraction trên tập Gate
tổng hợp native. Đây là Demo Gate, không phải tuyên bố accuracy production.

## Các benchmark đã thực hiện

### 1. Template-first cho Leave và OT

Quá trình đo cũ cho thấy phần cải thiện lớn nhất đến từ đổi chiến lược extraction,
không phải finetune model:

| Checkpoint | Ảnh | PDF scan | Ý nghĩa |
|---|---:|---:|---|
| Paddle + parser ban đầu | `31/54` | `31/54` | Chưa đạt Gate 80% |
| ROI/label recovery | `41/54` | `36/54` | Parser tốt hơn nhưng PDF còn yếu |
| EasyOCR + grouping/repair | `48/54` | `45/54` | Đạt candidate Gate |
| UAT bốn định dạng | `82/90` | `77/90` | Routing/schema đạt Gate |

UAT cuối sau chọn backend:

| Định dạng | Classification | Required-field exact | Schema error | Routing |
|---|---:|---:|---:|---|
| DOCX | `10/10` | `90/90` | `0` | Native parser |
| PDF native | `10/10` | `90/90` | `0` | Native parser |
| Ảnh | `10/10` | `86/90` | `0` | `10/10 MANUAL_REVIEW` |
| PDF scan | `10/10` | `82/90` | `0` | `10/10 MANUAL_REVIEW` |

Trên máy CPU local lúc đo, p95 là `23,5 giây/ảnh` và `22,6 giây/PDF scan`;
EasyOCR cache khoảng `93,99 MiB`. Số này là benchmark lịch sử, không phải SLA.

### 2. Generic IDP và parser recovery

Phase 15 trên 25 tài liệu synthetic, 31 trang và 1.025 crop đạt classification
`100%`, Field EM `30,92%`, completeness `51,39%`, Field CER `74,81%`. Phase 16
giữ nguyên recognition nhưng cải thiện parser, đưa tổng Field EM lên `37,50%`,
completeness `65,67%` và CER xuống `60,30%`.

Kết quả này chứng minh parser/layout là bottleneck quan trọng, đồng thời cho thấy
generic full-page OCR chưa đủ an toàn để thay route template-first. Artifact
legacy Phase 17 đã retire và không được dùng cho promotion.

### 3. DATA-31 cho Contract, CV và IELTS

Ground Truth không bị sửa hoặc retune. Aggregate development đã khóa:

| Family | Strict | Accepted |
|---|---:|---:|
| Contract | `42/44` | không công bố riêng |
| CV | `42/45` | không công bố riêng |
| IELTS | `20/20` | `20/20` |
| **Tổng** | **`104/109`** | **`108/109`** |

Schema errors và sensitive false acceptance đều bằng `0`. Gate yêu cầu
`105/109` strict và `109/109` accepted, nên DATA-31 vẫn `HOLD`. Đây là development
evidence, không phải held-out độc lập.

### 4. Corpus năm loại được owner cho phép

Snapshot private `2026-08-21`, commit dataset `94b8e50`, có `103` tài liệu,
`131` trang và `103/103` hash khớp manifest:

| Nhánh | Tài liệu | Trang |
|---|---:|---:|
| DOCX native | 45 | 45 |
| PDF text native | 29 | 43 |
| PDF scan OCR | 14 | 28 |
| Image OCR | 15 | 15 |
| **Tổng** | **103** | **131** |

Đã khóa 74 business groups vào split `62 development / 20 validation / 21
held-out`, tạo sidecar prediction-blind gồm 1.307 field slots và 43 trang OCR.
Năm Contract development có 70 giá trị khớp source hash từ GT lịch sử, nhưng
chỉ là prefill cần đối chiếu lại nguồn. Hai match thuộc validation/held-out bị
loại để tránh leakage.

Sidecar vẫn `DRAFT`, chưa có hai lượt review độc lập và chưa seal. Vì vậy field
EM, CER và WER trên 103 tài liệu là **`NOT MEASURED`**. Các task review/baseline/
finetune được chuyển sang `PAUSED`, không còn task READY trong dự án kết thúc này.
Protocol đầy đủ vẫn được lưu tại
[`docs/FIVE_DOC_EVALUATION.md`](docs/FIVE_DOC_EVALUATION.md) để có thể mở lại.

## Hệ thống đo lường đã khóa

Nếu dự án được mở lại, cùng một manifest và split phải đo:

- operational: process, accuracy/macro-F1, precision/recall theo family,
  confusion matrix, schema, source/preview và Human Review routing;
- extraction: strict EM, accepted comparison, token F1, required-field presence,
  hallucination và sensitive false acceptance;
- OCR-only: CER, WER và field EM chỉ trên 43 trang OCR có transcription GT;
- calibration: reliability và risk-coverage, không dùng confidence thô để
  tự động chấp nhận;
- performance: cold/warm p50, p95, p99, peak RSS và technical failure rate;
- statistics: Wilson 95% CI, paired bootstrap 10.000 mẫu và McNemar cho
  classification ghép cặp.

Held-out chỉ được evaluate một lần sau khi khóa candidate. Không thay Ground
Truth theo prediction và không trộn native pages vào metric OCR.

## Bài học rút ra

1. **Native-first hiệu quả hơn OCR mọi nơi.** DOCX và PDF có text nên được parse
   trực tiếp để giữ fidelity, tốc độ và khả năng truy vết.
2. **Classification tốt không đồng nghĩa extraction tốt.** Generic IDP từng đạt
   classification cao nhưng Field EM thấp; hai gate phải tách riêng.
3. **Parser, ROI và schema thường có ROI cao hơn finetune sớm.** Phần lớn gain
   đến từ label boundary, grouping, normalization và semantic policy.
4. **Confidence không phải correctness.** Mọi OCR source vẫn phải Human Review;
   false auto-continue bằng 0 là một safety gate độc lập.
5. **Ground Truth phải prediction-blind và chống leakage.** Hash, group-aware
   split, reviewer độc lập và evaluate-once bảo vệ benchmark khỏi overfit.
6. **Không đạt Gate cũng là kết quả kỹ thuật.** CCCD được đóng đúng lúc vì OCR
   địa chỉ và DER chưa an toàn, thay vì hạ chuẩn để kịp demo.
7. **Demo Gate và Production Gate phải nói riêng.** Hệ thống trình diễn được
   luồng end-to-end, nhưng chưa đủ bằng chứng để công khai dữ liệu thật.

## Chạy local

Yêu cầu: Python 3.10+, Node.js 22.13+ và Docker nếu chạy Camunda.

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[api,dev,easyocr]"
npm --prefix apps/ocr_lab/web ci
mkdir -p "$HOME/private-data"

# Website + API, không Camunda
python run_all_in_one.py --data-root "$HOME/private-data" --ocr-backend auto --no-worker

# Website + API + Camunda/worker
python run_all_in_one.py --data-root "$HOME/private-data" --ocr-backend auto --with-camunda
```

Mở `http://localhost:3000/workspace`. Dừng launcher bằng `Ctrl+C`.

Tài khoản demo cố định: `user/user123`, `hr/hr123`, `admin/admin123`. Chỉ dùng
với dữ liệu tổng hợp hoặc dữ liệu đã được phép sử dụng.

## Kiểm thử bàn giao

```powershell
$env:PYTHONPATH=(Resolve-Path 'src').Path
python -m pytest tests/test_template_first_api.py::test_five_type_demo_gate_processes_submits_and_serves_ten_cases -q
python -m pytest -q
ruff check src tests scripts apps/ocr_lab/api/canonical_phase_metrics.py apps/ocr_lab/api/local_server_security.py apps/ocr_lab/api/phase14_review_store.py apps/ocr_lab/api/upload_safety.py
mypy --python-version 3.10 src
mypy --python-version 3.12 src
python -m compileall -q apps/ocr_lab/api
python scripts/check_repository.py
npm --prefix apps/ocr_lab/web test
npm --prefix apps/ocr_lab/web run lint
npm --prefix apps/ocr_lab/web audit --omit=dev
```

Kết quả checkpoint: E2E gate `PASS`; frontend `16/16`; Ruff, mypy 3.10/3.12,
compileall và repository hygiene `PASS`; ESLint `0 errors`, 24 warning lịch sử;
npm audit `0 vulnerabilities`. Full Python rerun sạch `616 passed` trong
`66,82 giây`; một Windows file-lock tạm thời ở lần chạy trước không tái hiện và
test liên quan cũng PASS khi chạy cô lập.

## Cloudflare và rollback

`deploy_public.py` tạo Quick Tunnel cho Web/API và không công khai Camunda.
Quick Tunnel không có access control phù hợp cho production, URL thay đổi sau
mỗi lần chạy và tuyệt đối không dùng với PII thật. Cloudflare Pages/Workers chỉ
phù hợp frontend/edge, không thay thế máy OCR worker hoặc Camunda.

GitHub Pages chỉ deploy technical case study và static demo, không chứa OCR
worker, Camunda hay dữ liệu người dùng. Với runtime Quick Tunnel, kiểm tra
`/health`, `/workspace`, năm template và một vòng Human Review. Nếu smoke thất
bại, dừng tunnel/process và revert merge commit; không mở lại route đã pause
bằng runtime flag.

## Tài liệu bàn giao

- [Trang thuyết trình mentor](docs/MENTOR_FINAL_PRESENTATION.html)
- [Báo cáo Gate](docs/REPORT.md)
- [Evaluation và metric protocol](docs/FIVE_DOC_EVALUATION.md)
- [Model/OCR policy](docs/FIVE_DOC_MODEL_GUIDE.md)
- [Vận hành và triển khai](docs/LOCAL_OPS_AND_DEPLOY.md)
- [Kiến trúc](docs/ARCHITECTURE.md)
- [An toàn dữ liệu](docs/DATA_SECURITY.md)
- [Project state](docs/PROJECT_STATE.md)

Không lưu raw document, raw OCR, Ground Truth, model weights, PII, secret hoặc
đường dẫn dữ liệu private trong Git.
