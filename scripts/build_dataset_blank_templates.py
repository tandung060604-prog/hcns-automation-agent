#!/usr/bin/env python3
"""Tạo template trống (cùng layout dataset) từ mẫu *-001 đã điền.

Template = biểu mẫu để user điền, không phải file demo có sẵn PII.
Giữ cấu trúc DOCX; thay giá trị thật bằng [Nhập …].

CV đặc biệt: DOCX tách nhiều <w:t> run — không thể replace chuỗi
ghép từ API; phải blank theo từng run / section heading.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import unicodedata
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_ROOT = Path(
    os.getenv(
        "VINHRIS_DATASET",
        REPO_ROOT.parent / "vinhris-document-ai-dataset-main" / "data",
    )
)
OUT_DIR = REPO_ROOT / "apps" / "ocr_lab" / "web" / "public" / "templates" / "dataset"
API_BASE = os.getenv("HCNS_TEMPLATE_BUILD_API", "http://127.0.0.1:8765")

SAMPLES: tuple[tuple[str, str, str], ...] = (
    ("leave_request", "leave-request-001.docx", "leave-request"),
    ("overtime_request", "overtime-request-001.docx", "overtime-request"),
    ("cvs", "cv-001.docx", "cv"),
    ("contracts", "contract-001.docx", "contract"),
)

SKIP_KEYS = frozenset(
    {
        "documentId",
        "documentType",
        "templateId",
        "templateVersion",
        "schemaVersion",
        "sourceFile",
        "recommendedAction",
        "confidence",
        "documentTitle",
        "missingFields",
        "validationErrors",
    }
)

PLACEHOLDER_VI: dict[str, str] = {
    "employeeName": "Nhập họ và tên",
    "full_name": "Nhập họ và tên",
    "jobTitle": "Nhập chức vụ",
    "job_title": "Nhập chức danh",
    "role_title": "Nhập chức danh",
    "department": "Nhập bộ phận",
    "organization": "Nhập tên công ty",
    "employer_name": "Nhập tên doanh nghiệp",
    "address": "Nhập địa chỉ",
    "phone": "Nhập số điện thoại",
    "phone_number": "Nhập số điện thoại",
    "email": "Nhập email",
    "requestDate": "Nhập ngày lập đơn",
    "startDate": "Nhập ngày bắt đầu",
    "endDate": "Nhập ngày kết thúc",
    "leaveDays": "Nhập số ngày",
    "reason": "Nhập lý do",
    "expectedReturnDate": "Nhập ngày trở lại",
    "handoverTo": "Nhập người nhận bàn giao",
    "handoverDepartment": "Nhập bộ phận bàn giao",
    "handoverTasks": "Nhập công việc bàn giao",
    "approverName": "Nhập tên người duyệt",
    "formNumber": "Nhập số biểu mẫu",
    "employeeId": "Nhập mã nhân viên",
    "employee_id_number": "Nhập số định danh",
    "laborContractNumber": "Nhập số hợp đồng",
    "laborContractDate": "Nhập ngày ký HĐLĐ",
    "standardWorkSchedule": "Nhập thời gian làm việc",
    "overtimeHoursPerDay": "Nhập số giờ/ngày",
    "overtimeStartTime": "Nhập giờ bắt đầu",
    "overtimeEndTime": "Nhập giờ kết thúc",
    "totalOvertimeHours": "Nhập tổng số giờ",
    "workContent": "Nhập nội dung công việc",
    "headline": "Nhập headline",
    "desired_role": "Nhập vị trí mong muốn",
    "years_experience": "Nhập số năm kinh nghiệm",
    "education": "Nhập học vấn",
    "experience": "Nhập kinh nghiệm",
    "skills": "Nhập kỹ năng",
    "contract_number": "Nhập số hợp đồng",
    "employer_representative": "Nhập người đại diện",
    "employee_name": "Nhập họ và tên người lao động",
    "workplace": "Nhập nơi làm việc",
    "probation_salary_monthly": "Nhập mức lương thử việc",
    "allowances_summary": "Nhập phụ cấp",
    "salary_payment_schedule": "Nhập lịch trả lương",
    "professional_title": "Nhập chức danh chuyên môn",
}

_CV_SECTION_PLACEHOLDERS: dict[str, str] = {
    "muc tieu nghe nghiep": "[Nhập mục tiêu nghề nghiệp — gồm vị trí mong muốn và số năm kinh nghiệm]",
    "hoc van": "[Nhập học vấn]",
    "kinh nghiem lam viec": "[Nhập kinh nghiệm]",
    "kinh nghiem": "[Nhập kinh nghiệm]",
    "ky nang": "[Nhập kỹ năng]",
    "chung chi": "[Nhập chứng chỉ]",
    "giai thuong": "[Nhập giải thưởng]",
    "hoat dong": "[Nhập hoạt động]",
    "so thich": "[Nhập sở thích]",
    "thong tin them": "[Nhập thông tin thêm]",
}

_WT_RE = re.compile(
    r"(<w:t(?:\s[^>]*)?>)(.*?)(</w:t>)",
    flags=re.DOTALL,
)


def _fold(value: str) -> str:
    text = unicodedata.normalize("NFC", value).casefold()
    decomposed = unicodedata.normalize("NFD", text)
    plain = "".join(
        "d" if ch == "đ" else ch
        for ch in decomposed
        if unicodedata.category(ch) != "Mn"
    )
    return " ".join(re.sub(r"[^a-z0-9]+", " ", plain).split())


def _login_token() -> str:
    payload = json.dumps({"username": "user", "password": "user123"}).encode()
    req = urllib.request.Request(
        f"{API_BASE}/api/auth/login",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = json.loads(resp.read().decode())
    return str(body["session"]["token"])


def _process_file(token: str, path: Path) -> dict[str, object]:
    boundary = "hcns-template-build"
    data = path.read_bytes()
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{path.name}"\r\n'
        f"Content-Type: application/octet-stream\r\n\r\n"
    ).encode() + data + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(
        f"{API_BASE}/api/documents/process",
        data=body,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        return json.loads(resp.read().decode())


def _collect_replacements(parsed: dict[str, object]) -> list[tuple[str, str]]:
    data = parsed.get("data")
    if not isinstance(data, dict):
        data = parsed
    pairs: list[tuple[str, str]] = []
    for key, raw in data.items():
        if key in SKIP_KEYS or raw is None or not isinstance(raw, str):
            continue
        value = raw.strip()
        if len(value) < 2:
            continue
        label = PLACEHOLDER_VI.get(key, f"Nhập {key}")
        pairs.append((value, f"[{label}]"))
    pairs.sort(key=lambda item: len(item[0]), reverse=True)
    return pairs


def _write_docx(chunks: dict[str, bytes], dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for name, content in chunks.items():
            zout.writestr(name, content)


def _blank_docx_string_replace(
    src: Path, replacements: list[tuple[str, str]], dest: Path
) -> None:
    with zipfile.ZipFile(src, "r") as zin:
        chunks: dict[str, bytes] = {name: zin.read(name) for name in zin.namelist()}
    xml = chunks["word/document.xml"].decode("utf-8")
    for old, new in replacements:
        if old in xml:
            xml = xml.replace(old, new)
    chunks["word/document.xml"] = xml.encode("utf-8")
    _write_docx(chunks, dest)


def _blank_cv_by_runs(src: Path, dest: Path) -> int:
    """Blank every content run under dataset CV layout; keep section headings."""
    with zipfile.ZipFile(src, "r") as zin:
        chunks: dict[str, bytes] = {name: zin.read(name) for name in zin.namelist()}
    xml = chunks["word/document.xml"].decode("utf-8")

    section: str | None = None
    header_index = 0
    replaced = 0
    section_filled: set[str] = set()

    def repl(match: re.Match[str]) -> str:
        nonlocal section, header_index, replaced
        open_tag, text, close_tag = match.group(1), match.group(2), match.group(3)
        plain = text.strip()
        if not plain:
            return match.group(0)

        folded = _fold(plain)
        if folded in _CV_SECTION_PLACEHOLDERS or folded == "curriculum vitae":
            section = folded
            return match.group(0)

        if section is None:
            # Header block before first section heading.
            if header_index == 0:
                header_index += 1
                replaced += 1
                return f"{open_tag}[Nhập họ và tên]{close_tag}"
            if header_index == 1:
                header_index += 1
                replaced += 1
                return f"{open_tag}[Nhập headline]{close_tag}"
            if "☎" in plain or "@" in plain or "linkedin" in folded:
                header_index += 1
                replaced += 1
                return (
                    f"{open_tag}☎ [Nhập số điện thoại]    "
                    f"✉ [Nhập email]{close_tag}"
                )
            header_index += 1
            replaced += 1
            return f"{open_tag}[Nhập thông tin liên hệ]{close_tag}"

        placeholder = _CV_SECTION_PLACEHOLDERS.get(section, f"[Nhập {section}]")
        if section in section_filled:
            # Collapse extra bullets/lines under the same section.
            replaced += 1
            return f"{open_tag}{close_tag}"
        section_filled.add(section)
        replaced += 1
        return f"{open_tag}{placeholder}{close_tag}"

    new_xml = _WT_RE.sub(repl, xml)
    chunks["word/document.xml"] = new_xml.encode("utf-8")
    _write_docx(chunks, dest)
    return replaced


def _to_pdf(docx_path: Path) -> None:
    subprocess.run(
        [
            "soffice",
            "--headless",
            "--convert-to",
            "pdf",
            "--outdir",
            str(docx_path.parent),
            str(docx_path),
        ],
        check=True,
        capture_output=True,
    )


def main() -> int:
    if not DATA_ROOT.is_dir():
        print(f"Dataset not found: {DATA_ROOT}", file=sys.stderr)
        return 1
    try:
        token = _login_token()
    except (urllib.error.URLError, KeyError, TimeoutError) as exc:
        print(f"API {API_BASE} required: {exc}", file=sys.stderr)
        return 1

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for subdir, filename, out_base in SAMPLES:
        src = DATA_ROOT / subdir / filename
        if not src.is_file():
            print(f"Missing sample: {src}", file=sys.stderr)
            return 1
        out_docx = OUT_DIR / f"{out_base}-001.docx"
        if out_base == "cv":
            count = _blank_cv_by_runs(src, out_docx)
            print(f"template {out_docx.name} (cv run-blank {count})")
        else:
            parsed = _process_file(token, src)
            replacements = _collect_replacements(parsed)
            _blank_docx_string_replace(src, replacements, out_docx)
            print(f"template {out_docx.name} ({len(replacements)} placeholders)")
        _to_pdf(out_docx)
    print(f"Done → {OUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
