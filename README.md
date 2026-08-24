# VinHRIS Document AI

<p align="left">
  <a href="https://github.com/tandung060604-prog/hcns-automation-agent/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/tandung060604-prog/hcns-automation-agent/ci.yml?branch=main&label=CI&style=flat-square" alt="CI status"></a>
  <a href="https://tandung060604-prog.github.io/hcns-automation-agent/presentation/"><img src="https://img.shields.io/github/actions/workflow/status/tandung060604-prog/hcns-automation-agent/github-pages-demo.yml?branch=main&label=GitHub%20Pages&style=flat-square" alt="GitHub Pages status"></a>
  <img src="https://img.shields.io/badge/Python-3.10%20%7C%203.12-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10 and 3.12">
  <img src="https://img.shields.io/badge/Node.js-22-339933?style=flat-square&logo=node.js&logoColor=white" alt="Node.js 22">
  <img src="https://img.shields.io/badge/scope-5%20document%20types-9b1c31?style=flat-square" alt="Five document types">
</p>

VinHRIS là pipeline xử lý hồ sơ Hành chính - Nhân sự theo hướng **native-first, evidence-first và human-in-the-loop**. Hệ thống nhận tài liệu, chọn đường đọc phù hợp, tạo JSON có schema và chuyển kết quả qua Human Review trước khi dùng trong workflow nghiệp vụ.

<p>
  <a href="https://tandung060604-prog.github.io/hcns-automation-agent/presentation/"><strong>Live technical case study</strong></a>
  ·
  <a href="https://github.com/tandung060604-prog/hcns-automation-agent/pull/47">PR closeout</a>
  ·
  <a href="docs/FIVE_DOC_EVALUATION.md">Benchmark protocol</a>
</p>

## Nhìn nhanh

<table>
  <tr>
    <td width="33%"><img src="docs/assets/mentor-final/cloudflare-landing.png" alt="Trang đầu VinHRIS chạy qua Cloudflare" width="100%"></td>
    <td width="33%"><img src="docs/assets/mentor-final/cloudflare-workflow.png" alt="Luồng template-first và Human Review" width="100%"></td>
    <td width="33%"><img src="docs/assets/mentor-final/cloudflare-demo-run.png" alt="Demo hồ sơ đi qua pipeline" width="100%"></td>
  </tr>
  <tr>
    <td align="center"><sub>Product surface</sub></td>
    <td align="center"><sub>Template-first flow</sub></td>
    <td align="center"><sub>Human Review demo</sub></td>
  </tr>
</table>

Ảnh được chụp từ phiên chạy Cloudflare Tunnel ngày 24/08/2026. Dữ liệu trong demo là synthetic, không chứa PII.

## Phạm vi đã khóa

Product surface hiện chỉ quảng bá và xử lý năm loại tài liệu đã có parser, schema và Gate đo lường:

| Loại tài liệu | Mã chuẩn | Đường đọc chính | Workflow |
|---|---|---|---|
| Đơn nghỉ phép | <code>LEAVE_REQUEST</code> | DOCX, PDF | <code>MANUAL_REVIEW</code> |
| Đơn tăng ca | <code>OVERTIME_REQUEST</code> | DOCX, PDF | <code>MANUAL_REVIEW</code> |
| CV | <code>CV</code> | DOCX, PDF | <code>MANUAL_REVIEW</code> |
| Hợp đồng thử việc | <code>EMPLOYMENT_CONTRACT</code> | DOCX, PDF | <code>MANUAL_REVIEW</code> |
| IELTS | <code>CERTIFICATE</code> | JPG, PNG, PDF | <code>MANUAL_REVIEW</code> |

## Pipeline

<pre><code>Intake
  -> validate extension, size, content and path
  -> classify against the five-type allowlist
  -> native parser for text-bearing DOCX/PDF
  -> OCR only for image or scanned pages
  -> template parser, schema and provenance
  -> source preview + Human Review
  -> Camunda receives status and opaque reference</code></pre>

Nguyên tắc vận hành:

- Native parser chạy trước OCR để giữ fidelity và giảm thời gian xử lý.
- <code>IELTS</code> và <code>band score</code> có ưu tiên evidence để PNG chứng chỉ không bị nhận nhầm thành loại khác.
- Raw OCR, PII và private filesystem path không đi vào Camunda process variables.
- Confidence chỉ là tín hiệu cho review, không phải quyền tự động tiếp tục.
- False auto-continue trong demo gate bằng <code>0</code>.

![Sơ đồ template-first local workflow](apps/ocr_lab/web/public/assets/template-first-local-workflow.png)

## Gate cuối và benchmark

### Demo Gate

| Kiểm tra | Kết quả |
|---|---:|
| Process thành công | <code>10/10</code> |
| Nhận đúng loại | <code>10/10</code> |
| Gửi sang HR Review | <code>10/10</code> |
| Tải source | <code>10/10</code> |
| Preview file không phải DOCX | <code>6/6</code> |
| IELTS PNG | <code>CERTIFICATE</code> |
| Schema error | <code>0</code> |
| False auto-continue | <code>0</code> |

### Development evidence

| Family | Strict | Accepted |
|---|---:|---:|
| Contract | <code>42/44</code> | - |
| CV | <code>42/45</code> | - |
| IELTS | <code>20/20</code> | <code>20/20</code> |
| **Tổng DATA-31** | **<code>104/109</code>** | **<code>108/109</code>** |

DATA-31 là development evidence đã khóa checksum, không phải held-out độc lập. Không sửa Ground Truth để làm đẹp kết quả. Khi mở lại benchmark, protocol yêu cầu group-aware split, prediction-blind review, strict EM, accepted comparison, token F1, CER/WER, field presence, calibration, p95 latency và Wilson 95% CI. Xem [FIVE_DOC_EVALUATION.md](docs/FIVE_DOC_EVALUATION.md).

## Kết quả kiểm thử

| Lớp kiểm tra | Kết quả |
|---|---:|
| Python test suite | <code>616 passed</code> |
| Frontend build và rendered tests | <code>16/16</code> |
| Ruff | <code>PASS</code> |
| mypy Python 3.10 và 3.12 | <code>PASS</code> |
| ESLint | <code>0 errors</code> |
| npm audit | <code>0 vulnerabilities</code> |
| Repository hygiene | <code>PASS</code> |
| Cloudflare Pages deploy | <code>PASS</code> |

## Chạy local

Yêu cầu: Python 3.10+, Node.js 22.13+ và Docker nếu cần Camunda.

<pre><code>python3 -m venv .venv
.venv/bin/pip install -e ".[api,dev,easyocr]"
npm --prefix apps/ocr_lab/web ci

python run_all_in_one.py --data-root ./private-data --ocr-backend auto --no-worker</code></pre>

Mở <code>http://localhost:3000/workspace</code>. Tài khoản demo cố định chỉ dùng với dữ liệu synthetic:

| Vai trò | Username | Password |
|---|---|---|
| User | <code>user</code> | <code>user123</code> |
| HR reviewer | <code>hr</code> | <code>hr123</code> |
| Admin | <code>admin</code> | <code>admin123</code> |

## Kiểm thử bàn giao

<pre><code>$env:PYTHONPATH=(Resolve-Path 'src').Path
python -m pytest -q
ruff check src tests scripts
mypy --python-version 3.10 src
mypy --python-version 3.12 src
python -m compileall -q apps/ocr_lab/api
python scripts/check_repository.py
npm --prefix apps/ocr_lab/web test
npm --prefix apps/ocr_lab/web run lint
npm --prefix apps/ocr_lab/web audit --omit=dev</code></pre>

## Deploy và rollback

GitHub Pages deploy static demo và technical case study tại:

<https://tandung060604-prog.github.io/hcns-automation-agent/presentation/>

<code>deploy_public.py</code> tạo Quick Tunnel cho Web/API và không công khai Camunda. Quick Tunnel không có access control phù hợp cho production, URL thay đổi sau mỗi lần chạy và tuyệt đối không dùng với PII thật. Nếu smoke fail, dừng tunnel/process và revert merge commit.

## Tài liệu

- [Technical case study cho mentor](docs/MENTOR_FINAL_PRESENTATION.html)
- [Benchmark protocol](docs/FIVE_DOC_EVALUATION.md)
- [Model và OCR policy](docs/FIVE_DOC_MODEL_GUIDE.md)
- [Báo cáo Gate](docs/REPORT.md)
- [Kiến trúc](docs/ARCHITECTURE.md)
- [Vận hành và triển khai](docs/LOCAL_OPS_AND_DEPLOY.md)
- [An toàn dữ liệu](docs/DATA_SECURITY.md)
- [Project state](docs/PROJECT_STATE.md)

Không lưu raw document, raw OCR, Ground Truth, model weights, PII, secret hoặc private path trong Git.
