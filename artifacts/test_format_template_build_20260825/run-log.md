# Nhật ký chạy

Đầu ra: `artifacts/test_format_template_build_20260825/output/test_noidung.docx`
Cập nhật lần cuối: 2026-08-25

| Thứ tự/thời điểm | Hành động hoặc lệnh | Kết quả/ID | Cảnh báo, rollback, hoặc sai lệch |
|---|---|---|---|
| 1 | `sha256sum inputs/templates/test_format_template.docx`; `officecli --version` | SHA-256 `49a36b...d909`; OfficeCLI `1.0.144` | None |
| 2 | Inventory template: `view outline/stats`, `query section/paragraph/table/field/bookmark/picture/equation`, screenshot | 2 section, 17 field, 1 picture, 2 tables, 1 equation; screenshot đã xem | Template gốc không đổi |
| 3 | Rehearsal `rehearsal-replace-batch.json` | 20/20 success; validate passed; preserve inventory khớp | Rehearsal chỉ dùng một lần |
| 4 | Copy template → output; batch replace zone | 20/20 success; validate passed | Có sentinel rehearsal, được cleanup ở cuối |
| 5 | `officecli add ... --type markdown --prop src=content-staging.md` | 11 heading, 9 source tables, 10 EQ markers | Inline math giữ nguyên source syntax; verdict riêng |
| 6 | Native equation add batch | 10/10 success; validate passed | Lần đầu warning `\\big` ở EQ-007; rollback output bằng copy sạch |
| 7 | Retry equation batch với normalization EQ-007 đã ghi log; 10 `move --before` | 10/10 native display equations đúng thứ tự | Không còn warning; readback query đạt |
| 8 | Cleanup marker batch | 10/10 removed | Sau cleanup query không còn EQ marker; còn sửa sentinel rehearsal riêng |
| 9 | Typed repair batch first-line indent | 76/76 updated cục bộ trong managed zone | Không sửa global style |
| 10 | `save`, `close`, validate, issues, query readback, screenshots contact/page 6/10/22 | validate passed; screenshot success; đã xem bằng mắt | `stats --page-count` cảnh báo Word/HTML page count unavailable |

## Sai lệch so với kế hoạch dựng

- EQ-007 phải chuẩn hóa `\\big` thành ngoặc thường do FormulaParser cảnh báo; đã ghi trước/sau trong `fidelity-delta.md` và chạy lại trên copy sạch.
- Body indent repair được sinh từ các issue `Body paragraph missing first-line indent`, chỉ áp dụng 76 paraId mới trong managed zone.

## Các hành động thuộc quyền policy

| Cấu trúc | Hành động của policy | Bằng chứng trước/sau | Kết quả |
|---|---|---|---|
| Main manuscript | replace | 20/20 batch operations; final outline/text/table/equation query | Đạt |
| Section/header/footer | preserve | `final-sections-after-repair.json` và header/footer inventory | Đạt |
| Field | preserve | 17 trước và 17 sau | Đạt |
| Media ngoài zone | preserve | picture `rId12`, kích thước/alt giữ nguyên | Đạt |

## Các vòng lặp sửa chữa độ trung thực

| Vòng | Vai trò/vấn đề | Giả thuyết và các mục tiêu có phạm vi | Readback trước/sau | Kết quả thị giác | Giữ lại hay rollback |
|---:|---|---|---|---|---|
| 1 | Body paragraph thiếu first-line indent | Importer không kế thừa trực tiếp exemplar Normal; set 76 paraId mới về 28.35pt/4pt/1.5x/justify | issue trước có 76 mục; issue sau không còn | page 6/10/22 và contact sheet cuối đã xem | Giữ lại |
| 1 | EQ-007 parser warning | bỏ token sizing `\\big`, giữ cấu trúc toán | retry 10/10 equation mode display, validate passed | page 22 đã xem | Giữ retry; rollback batch warning |
