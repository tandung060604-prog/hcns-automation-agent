# CCCD — hồ sơ workstream đã tạm dừng

## Quyết định

- Trạng thái: `CLOSED / PAUSED / NOT_PRODUCTION_READY` từ 2026-08-24.
- CCCD không còn trong template list, upload, dashboard, evidence, download hoặc
  Camunda start của sản phẩm hiện hành.
- `AUTO_ACCEPT=0`; không có task CCCD `READY`.
- Code, schema, parser và test lịch sử được giữ để có thể nghiên cứu lại trên một
  workstream riêng. Không xóa dữ liệu hoặc sửa Ground Truth cũ.

## Các hướng đã thử

1. **Tiền xử lý và định tuyến:** canonicalization, xoay 0/90/180/270 độ,
   perspective correction, detector crop, ROI cố định/tự động và kiểm soát mặt
   trước–mặt sau.
2. **Nhận dạng:** PaddleOCR PP-OCRv5/PP-OCRv6, EasyOCR `vi`, VietOCR
   `vgg_seq2seq`, VietOCR `vgg_transformer`, nhiều kích thước/profile crop và
   consensus giữa recognizer.
3. **Parser Phase 11.x:** label-aware extraction, ghép dòng địa chỉ, chuẩn hóa
   Unicode/ASCII, sửa lỗi line grouping, candidate voting và giữ provenance theo
   field.
4. **Structured review:** schema CCCD legacy/2024, field-selection lock,
   address registry offline có digest, structured address input, Ground Truth
   prediction-blind và assisted review tách khỏi metric.
5. **Workflow:** Camunda shadow User Review → HR Review, corrections lưu private,
   process variables chỉ chứa scalar/opaque reference, HRIS/notification mô phỏng.

## Bằng chứng và kết quả

- Candidate 11.5 trên development 15 tài liệu: Strict EM `60,00%`, ASCII EM
  `61,67%`, CER `43,60%`, DER `12,65%`, Field Presence `95,83%` và Accepted
  Precision `100%` tại coverage tự động bằng 0. Full-name ASCII `73,33%` và
  address ASCII `3,33%` không đạt gate.
- Candidate 11.10.4 cải thiện Strict/ASCII/CER lên
  `64,17%/68,33%/37,30%`, nhưng DER tăng lên `13,44%` và address ASCII chỉ
  `20,00%`.
- Candidate 11.10.5 sửa line grouping nhưng chỉ đạt Strict/ASCII
  `63,33%/66,67%`; DER `15,02%`, address ASCII `13,33%`.
- Tuning development residence-line đạt ASCII exact `27,27%`; challenger
  VietOCR riêng đạt `9,09%` trên tuning và `12,12%` trên gate cố định, thấp hơn
  yêu cầu `85%`.
- Shadow workflow synthetic đã đi hết User Review → HR Review với side effect
  thật bằng 0. Đây là bằng chứng workflow, không phải bằng chứng chất lượng OCR.
- Gói gate-60 prediction-blind đã được chuẩn bị nhưng Ground Truth độc lập chưa
  hoàn tất; không chạy prediction/evaluate để ép tiến độ.

## Nguyên nhân đóng

- Residence là giới hạn recognizer/crop, không thể sửa an toàn chỉ bằng cleanup
  hoặc parser.
- Dấu tiếng Việt, chữ nhỏ, layout nhiều dòng và detector boundary tiếp tục gây
  mất ký tự hoặc gộp sai dòng.
- Một số thay đổi tăng exact match nhưng làm DER xấu hơn; selector/fallback có
  nguy cơ thay giá trị đúng thành sai.
- Chưa có bằng chứng độc lập đủ mạnh để mở auto-accept hoặc production promotion.
- Workstream không còn đủ thời gian để hoàn thành gate an toàn trong milestone
  hiện tại.

## Điều kiện mở lại

Chỉ tạo task mới khi có đầy đủ:

1. owner, lịch riêng và corpus development/held-out độc lập có quyền sử dụng;
2. Ground Truth prediction-blind, khóa digest và không trùng tập tuning;
3. residence ASCII exact `>=85%`, Field Presence không dưới gate hiện hành,
   Accepted Precision `100%` và DER không regression;
4. schema error, sensitive false acceptance và automatic acceptance sai bằng 0;
5. review bảo mật/PII và quyết định promotion tách khỏi Demo Gate năm loại.
