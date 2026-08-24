# VinHRIS Document AI

<p align="left">
  <a href="https://github.com/tandung060604-prog/hcns-automation-agent/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/tandung060604-prog/hcns-automation-agent/ci.yml?branch=main&label=CI&style=flat-square" alt="CI status"></a>
  <a href="https://tandung060604-prog.github.io/hcns-automation-agent/"><img src="https://img.shields.io/github/actions/workflow/status/tandung060604-prog/hcns-automation-agent/github-pages-demo.yml?branch=main&label=GitHub%20Pages&style=flat-square" alt="GitHub Pages status"></a>
  <img src="https://img.shields.io/badge/Python-3.10%20%7C%203.12-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10 and 3.12">
  <img src="https://img.shields.io/badge/Node.js-22-339933?style=flat-square&logo=node.js&logoColor=white" alt="Node.js 22">
  <img src="https://img.shields.io/badge/scope-6%20document%20types-9b1c31?style=flat-square" alt="Six document types">
</p>

VinHRIS là MVP xử lý hồ sơ Hành chính - Nhân sự theo hướng **native-first, evidence-first và human-in-the-loop**. Hệ thống tiếp nhận tài liệu, nhận diện biểu mẫu, trích xuất dữ liệu có cấu trúc và đưa hồ sơ đến đúng bước HR kiểm tra.

<p>
  <a href="https://tandung060604-prog.github.io/hcns-automation-agent/"><strong>Open static demo</strong></a>
  ·
  <a href="docs/REPORT.md">Smoke report</a>
  ·
  <a href="docs/MENTOR_4_DAY_PROGRESS_REPORT.md">Mentor report</a>
</p>

## Nhìn nhanh

<table>
  <tr>
    <td width="33%"><img src="docs/assets/mentor-camunda-hitl/01-leave-ocr-status.jpg" alt="Trạng thái OCR đơn nghỉ phép" width="100%"></td>
    <td width="33%"><img src="docs/assets/mentor-camunda-hitl/03-hr-review-queue.jpg" alt="Hàng đợi HR review" width="100%"></td>
    <td width="33%"><img src="docs/assets/mentor-camunda-hitl/05-overtime-ocr-status.jpg" alt="Trạng thái OCR đơn tăng ca" width="100%"></td>
  </tr>
  <tr>
    <td align="center"><sub>OCR status</sub></td>
    <td align="center"><sub>Human Review</sub></td>
    <td align="center"><sub>Workflow evidence</sub></td>
  </tr>
</table>

Đây là ảnh evidence đã có trong repository, dùng dữ liệu local hoặc synthetic. Không đưa tài liệu người dùng lên Git.

## Phạm vi hiện tại

| Loại tài liệu | Mã chuẩn | Định dạng chính | Cách đọc |
|---|---|---|---|
| Đơn nghỉ phép | <code>LEAVE_REQUEST</code> | DOCX, PDF | Native extract |
| Đơn tăng ca | <code>OVERTIME_REQUEST</code> | DOCX, PDF | Native extract |
| CV | <code>CV</code> | DOCX, PDF | Structured HR, OCR khi cần |
| Hợp đồng thử việc | <code>EMPLOYMENT_CONTRACT</code> | DOCX, PDF | Structured HR |
| IELTS và chứng chỉ | <code>CERTIFICATE</code> | JPG, PNG, PDF | OCR |
| CCCD mặt trước | <code>IDENTITY_CARD</code> | JPG, PNG, PDF | OCR |

Mỗi hồ sơ đi qua Human Review trước khi dùng trong nghiệp vụ. DOCX không preview inline trên trình duyệt, được tải qua source endpoint; PDF và ảnh có thể preview.

## Luồng xử lý

<pre><code>Upload
  -> validate extension, size, content and private data root
  -> classify document family
  -> native parser for text-bearing DOCX/PDF
  -> OCR for image or scanned pages
  -> structured fields, confidence and provenance
  -> user review
  -> HR review
  -> Camunda receives metadata and opaque file reference</code></pre>

Các quyết định kỹ thuật chính:

- Native parser chạy trước OCR khi tài liệu đã có text.
- Template và schema được chọn trước khi trích xuất field.
- File gốc, OCR text và field chi tiết không đi vào Camunda process variables.
- Hệ thống giữ source preview và lịch sử review để người duyệt đối chiếu.
- Quick Tunnel chỉ phục vụ demo local hoặc self-hosted, không dùng với PII thật.

![Sơ đồ template-first local workflow](apps/ocr_lab/web/public/assets/template-first-local-workflow.png)

## Smoke Gate gần nhất

Báo cáo ngày 21/08/2026 chạy 11 case qua <code>process</code>, <code>camunda/start</code>, HR preview và source:

| Kiểm tra | Kết quả |
|---|---:|
| Process HTTP 200 | <code>11/11</code> |
| Nộp HR | <code>11/11</code> |
| HR lấy source | <code>11/11</code> |
| Preview non-DOCX | <code>7/7</code> |
| Nhận đúng loại | <code>10/11</code> |

Known issue còn lại: <code>ielts-002.png</code> bị nhận nhầm thành <code>IDENTITY_CARD</code>. Đây là lỗi classification đã được ghi rõ trong [smoke report](docs/REPORT.md), không che bằng một badge PASS.

## Cách đo

Metric được tách theo đúng failure mode:

| Lớp | Metric |
|---|---|
| Routing | classification accuracy, macro-F1, confusion matrix |
| Extraction | strict field match, completeness, accepted field rate |
| OCR | CER, WER, reading order và crop evidence |
| Safety | schema error, missing required field, false acceptance |
| Workflow | HR submission, source access, preview và audit history |
| Runtime | cold/warm latency, p95, technical failure rate |

Đánh giá tài liệu thật hiện tại chưa phải production gate. Xem [Architecture](docs/ARCHITECTURE.md), [Project State](docs/PROJECT_STATE.md) và [Mentor report](docs/MENTOR_4_DAY_PROGRESS_REPORT.md) để biết giới hạn và bước tiếp theo.

## Chạy nhanh

Yêu cầu: Python 3.10+, Node.js 22.13+ và Docker nếu chạy Camunda.

<pre><code>python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,paddle]"

cd apps/ocr_lab/web
npm ci
cd -

# API + web
bash scripts/start_dashboard_linux.sh "$HOME/private-data"</code></pre>

Mở <code>http://localhost:3000/workspace</code>.

| User | Pass | Role |
|---|---|---|
| <code>admin</code> | <code>admin123</code> | ADMIN |
| <code>hr</code> | <code>hr123</code> | HR_REVIEWER |
| <code>user</code> | <code>user123</code> | USER |

Mẫu blank nằm trong <code>apps/ocr_lab/web/public/templates/</code>. Chỉ dùng tài liệu tổng hợp hoặc dữ liệu đã được cấp quyền.

## Kiểm thử

<pre><code>python -m pytest -q
ruff check src tests scripts
mypy --python-version 3.10 src
mypy --python-version 3.12 src
python -m compileall -q apps/ocr_lab/api
npm --prefix apps/ocr_lab/web test
npm --prefix apps/ocr_lab/web run lint</code></pre>

CI chạy trên Python 3.10 và 3.12. GitHub Pages build static demo từ <code>main</code>. Hướng dẫn vận hành đầy đủ nằm trong [LOCAL_OPS_AND_DEPLOY.md](docs/LOCAL_OPS_AND_DEPLOY.md).

## Tài liệu quan trọng

- [Smoke report](docs/REPORT.md)
- [Kiến trúc](docs/ARCHITECTURE.md)
- [Mentor progress report](docs/MENTOR_4_DAY_PROGRESS_REPORT.md)
- [Camunda và Human-in-the-loop](docs/MENTOR_CAMUNDA_HITL_REPORT.md)
- [Project state](docs/PROJECT_STATE.md)
- [Vận hành và deploy](docs/LOCAL_OPS_AND_DEPLOY.md)
- [Data security](docs/DATA_SECURITY.md)

Không lưu raw document, raw OCR, model weights, secret hoặc private path trong Git.
