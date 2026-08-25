# Báo cáo QA

Đầu ra: `artifacts/test_format_template_build_20260825/output/test_noidung.docx`
Cập nhật lần cuối: 2026-08-25

| Gate | Trạng thái | Lệnh làm bằng chứng/lượt rà soát | Kết quả và các lần sửa |
|---:|---|---|---|
| 0 Phạm vi và toàn vẹn nội dung | FAIL — UNSUPPORTED | `content-plan.md`; source/component audit; `final-paragraphs-after-repair.json` | 11 heading, 9 bảng, 10 display equation đã phủ; 25 inline math spans chưa có recipe native và không được làm phẳng. |
| 1 Năng lực và điều kiện tiên quyết | PASS | `template-profile.md`, `template-policy.md`, help logs, rehearsal logs | Policy APPROVED; slot/anchor và native equation add/move đã diễn tập. |
| 2 Toàn vẹn thực thi | PASS | `run-log.md`, output hash, save/close logs | Output là bản copy; source/template gốc không đổi; batch warning đã rollback. |
| 3 Schema và issue | PASS có giới hạn | `officecli validate`; `final-issues-after-repair.json` | Validate passed; không còn issue nghiêm trọng, inline math raw là verdict đã biết; có 17 stale/cache-linked front-matter fields được preserve theo policy. |
| 4 Tuân thủ policy về cấu trúc | PASS có giới hạn | `final-sections-after-repair.json`, `final-fields-after-repair.json`, `final-pictures-after-repair.json` | 2 section, hình học, headers/footers, 17 fields, picture `rId12` giữ nguyên. TOC/PAGEREF không refresh nên không gọi là hiện hành. |
| 5 Cấu trúc ngữ nghĩa | PASS có giới hạn | `final-outline.json`, `final-tables-after-repair.json`, `final-equations-after-repair.json` | Outline source đúng thứ tự; 9 bảng và 10 display equations native. Inline math giữ syntax nguồn, chưa native. |
| 6 Readback định dạng | PASS có giới hạn | exemplar JSON; `repair-body-indent-result-2.txt`; final paragraph/table/equation queries | Đã sửa 76 paragraph mục tiêu theo exemplar body; equation mode display; bảng readback được. Inline math không có exemplar placement. |
| 7 Soi bằng mắt | PASS có giới hạn | `output/test_noidung-contact-final.png`, `page-01`, `page-06-final`, `page-10-final`, `page-22-final` | Screenshot backend hoạt động; đã xem bìa, đầu, giữa có equation/table, giữa/cuối và contact sheet. Thấy inline math hiển thị raw syntax — phù hợp verdict UNSUPPORTED, không che giấu. |
| 8 Tuyên bố bàn giao | UNSUPPORTED | Tổng hợp Gate 0–7 | Không đủ điều kiện `QA VERIFIED` vì inline math chưa có native placement recipe. |

## Tuyên bố bàn giao

`UNSUPPORTED`

File DOCX vẫn được giữ lại để người dùng kiểm tra, nhưng không được gọi là `QA VERIFIED`. Ranh giới cụ thể: 25 inline math spans `$...$` trong nội dung nguồn chưa được chuyển thành native inline equation; không có phép biến đổi âm thầm. Ngoài ra, TOC/PAGEREF front matter được preserve theo policy và có thể stale vì không có refresh backend.

## Giới hạn và các phép biến đổi

- Không bỏ bớt hoặc viết lại prose nguồn.
- 10 display equation được chuyển native; riêng EQ-007 đổi lệnh kích thước `\\big` thành ngoặc thường sau warning parser, đã ghi trong `content-plan.md` và `fidelity-delta.md`.
- Inline math giữ nguyên trong output để không làm mất nội dung; đây là giới hạn đã khai báo, không phải PASS.

## Mức tuân thủ policy

| Hành động managed | Trạng thái sau bắt buộc | Trạng thái sau quan sát được | Trạng thái |
|---|---|---|---|
| Replace main manuscript | source-only body + native display equations | đạt; không còn template body cũ hay marker | PASS có giới hạn inline math |
| Preserve section/header/footer | bất biến | 2 section/header/footer refs giữ nguyên | PASS |
| Preserve fields | 17 fields | 17 fields | PASS; cache có thể stale |
| Preserve media ngoài zone | picture `rId12` | picture query khớp | PASS |

## Đối chiếu inventory trước/sau

| Bề mặt | Định danh/baseline trước | Kết quả sau | Delta policy cho phép | Trạng thái |
|---|---|---|---|---|
| Section | 2 | 2 | none | PASS |
| Field | 17 evaluated PAGEREF | 17 | preserve | PASS |
| Media | 1 `rId12` | 1 `rId12` | preserve | PASS |
| Table | template 2; source 9 | 10 total, 9 source + 1 preserved | managed replace + preserve | PASS |
| Equation | template 1; source 10 display | 10 source native | managed replace | PASS có normalization EQ-007 |

## Độ phủ nội dung và thị giác

| Hạng mục | Bằng chứng |
|---|---|
| Heading/khối nguồn | `final-outline.json`: 11 source headings theo thứ tự; source text query có 10,052 words. |
| Sentinel, placeholder và text tồn đọng | EQ markers và rehearsal sentinel không còn; source inline `$...$` còn nguyên theo verdict. |
| Tổng số trang và trang đã xem ở cỡ đọc được | Page count tự động `NOT RUN` vì cảnh báo `--page-count: failed to get page count (Word backend and HTML fallback both unavailable)`; screenshot contact sheet + trang 1, 6, 10, 12, 15, 20, 22 đã xem. |
| Ranh giới/role thành phần được phủ | bìa, đầu manuscript, equation, table, giữa và cuối manuscript đã xem. |
| Khoảng trống chưa được xem | Các trang không liệt kê chỉ được định vị bằng contact sheet; không tuyên bố đối chiếu vét cạn. |

## Đối chiếu manifest component

| Source ID/component | Native/composite output | Placement/readback | Cleanup marker/syntax | Trang đã xem | Trạng thái |
|---|---|---|---|---|---|
| EQ-001..EQ-010 | 10 `oMathPara` display | query text/mode/order; validate | markers removed | 6, 22 | PASS có normalization EQ-007 |
| T-01..T-09 | 9 native tables | query table/rows/cells | none | 10, 12, 22 | PASS có giới hạn render dài |
| IM-001..IM-025 | prose runs giữ `$...$` | chưa native placement | syntax không bị xóa | 6, 10, 22 | UNSUPPORTED |
| FIG-001 | text marker `[Hình 1.1...]` | source text readback | no asset generated | 6 | PASS có giới hạn |

## Delta độ trung thực và vòng lặp sửa chữa

Sổ ghi: `fidelity-delta.md`

| Vai trò/vấn đề | Delta ban đầu | Các vòng sửa chữa | Trạng thái có kiểu/thị giác cuối cùng | Kết quả |
|---|---|---:|---|---|
| Body paragraph indent | thiếu 76 mục | 1 | readback 28.35pt, 4pt, 1.5x, justify; screenshot đã xem | ACCEPTED |
| EQ-007 parser sizing | warning `\\big` | 1 retry trên copy sạch | native display, no warning, screenshot page 22 | ACCEPTED |
| Inline math | chưa có recipe | 0 | raw source syntax giữ nguyên | UNSUPPORTED |

## Dữ kiện của đầu ra

- Số trang/section: page count `NOT RUN`; section 2, source manuscript dài; screenshot contact sheet cho thấy toàn bộ dải render.
- Trạng thái xem bằng mắt: đã xem thật; không bị `BLOCKED — VISUAL BACKEND`.
- Template gốc không đổi: có.
- Nội dung gốc không đổi: có.
