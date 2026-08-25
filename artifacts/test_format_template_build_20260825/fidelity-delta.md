# Sổ ghi delta độ trung thực

Đầu ra/bản diễn tập: `artifacts/test_format_template_build_20260825/output/test_noidung.docx`
Hồ sơ template: `artifacts/test_format_template_build_20260825/template-profile.md`
Cập nhật lần cuối: 2026-08-25

## Trạng thái sửa chữa

ACCEPTED

| Vai trò/mục tiêu | Source payload trước/sau nếu có | Exemplar template và chuẩn có kiểu | Selector/số mục tiêu, readback và quan sát thị giác | Delta/nguyên nhân gốc | Giả thuyết sửa chữa có phạm vi | Vòng | Kết quả |
|---|---|---|---|---|---|---:|---|
| EQ-007 | Trước: `\\mathcal{L}_{\\text{KD}} = (1 - \\alpha)\\,\\mathcal{L}_{\\text{CE}}\\big(y,\\, \\sigma(z_s)\\big) + \\alpha\\,\\tau^{2}\\,\\mathrm{KL}\\!\\big(\\sigma(z_t/\\tau)\\,\\|\\,\\sigma(z_s/\\tau)\\big)`; sau: cùng công thức với ngoặc thường | `/body/oMathPara[7]`, mode display | Retry không cảnh báo; readback có native display equation; trang 22 đã xem | Parser không hỗ trợ lệnh kích thước ngoặc | Chuẩn hóa riêng `\\big` thành ngoặc thường; không đổi toán tử, biến hoặc cấu trúc | 1 | Giữ lại; delta chấp nhận |

## Bằng chứng theo từng vòng

| Vòng | Thao tác OfficeCLI | Chứng minh phạm vi mục tiêu | Giá trị readback trước/sau | Inventory/cấu trúc kiểm lại | Trang thị giác đã xem | Giữ lại hay rollback |
|---:|---|---|---|---|---|---|---|
| 1 | `equation-add-batch.json` trên output staging; retry trên copy sạch | 10 equation nodes được add/move đúng marker; EQ-007 dùng payload parser-safe đã ghi | 10/10 mode display; EQ-007 không cảnh báo; validate passed | section/field/media/table bảo toàn; body indent repair 76 mục tiêu | trang 6, 22 và contact sheet cuối | Giữ retry; rollback batch cảnh báo trước đó |

## Bằng chứng kết thúc

Native formula EQ-007 không còn warning, readback đủ cấu trúc, và mọi equation marker đã cleanup sau QA. Inline math vẫn `UNSUPPORTED` và không được che giấu.
