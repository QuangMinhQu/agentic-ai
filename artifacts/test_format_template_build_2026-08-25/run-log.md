# Nhật ký chạy

Đầu ra: `../output/document-final.docx`
Cập nhật lần cuối: 2026-08-25

| Thứ tự/thời điểm | Hành động hoặc lệnh | Kết quả/ID | Cảnh báo, rollback, hoặc sai lệch |
|---|---|---|---|
| 1 | `sha256sum`; `officecli --version` | SHA-256 template `49a36b1d...6d909`; OfficeCLI `1.0.144` | Template gốc không đổi. |
| 2 | Query section/paragraph/table/field/bookmark/picture/equation; view outline/stats | 2 section, 61 paragraph, 2 table, 17 field, 1 picture, 1 equation | Baseline ghi trong profile. |
| 3 | Copy template; remove managed scaffold bằng `paraId`, table/equation/picture | Batch cấu trúc chạy thành công | Dùng output path mới để tránh resident path cache. |
| 4 | `officecli add output/document-final.docx /body --type markdown --prop src=inputs/content.md` | 141 paragraph, 10 table; outline 11 heading | Importer không tạo equation native. |
| 5 | `officecli validate`; `view ... issues --json` | validate passed; 107 cảnh báo | Có warning indent/style/empty paragraph; chưa sửa hàng loạt. |
| 6 | `officecli view ... screenshot --grid auto --out output/document-final-contact.png --json` | Screenshot thành công; đã xem contact sheet | Chưa xem toàn bộ trang ở cỡ đọc được. |
| 7 | Native equation rehearsal: `officecli add ... --type equation --prop mode=display --prop formula=... --after ...` | 10/10 equation tạo được; `query equation` trả 10 `oMathPara`, `validate` passed | Một lần cảnh báo parser với `\big`; công thức tương đương đã được ghi bằng token được hỗ trợ, không đổi ngữ nghĩa toán học. |
| 8 | Áp dụng native equation vào output; remove các paragraph literal equation bằng `paraId`; query + screenshot pages | Output: 10 equations, 10 tables, 150 paragraphs; không còn paragraph chứa `$$` | Đã xem các trang 5, 6, 7, 9, 11, 13, 16, 17, 21 và contact sheet. |
| 9 | `officecli set output/document-final.docx /body/oMathPara[1..10] --prop mode=display --prop formula=...` từng lệnh riêng | 10/10 cập nhật không cảnh báo; query vẫn 10 `oMathPara` display; validate passed | Chuẩn hóa `\big`, `\!`, `\dfrac`, `\lVert` về cú pháp parser-compatible tương đương. |

## Sai lệch so với kế hoạch dựng

Importer Markdown không tự chuyển 10 block `$$...$$`; đã xử lý bằng native `equation` và đặt sau paragraph anchor tương ứng.

## Các hành động thuộc quyền policy

| Cấu trúc | Hành động của policy | Bằng chứng trước/sau | Kết quả |
|---|---|---|---|
| Managed manuscript | replace | outline/stats/query trước-sau | Heading/body/table/equation đạt ở mức cấu trúc |
| Section/header/footer/field | preserve | query section/field trước-sau | 2 section và 17 field giữ |

## Các vòng lặp sửa chữa độ trung thực

| Vòng | Vai trò/vấn đề | Giả thuyết và các mục tiêu có phạm vi | Readback trước/sau | Kết quả thị giác | Giữ lại hay rollback |
|---:|---|---|---|---|---|
| 2 | Equation native parser repair | Công thức viết tay không dùng token parser cảnh báo | 10/10 `oMathPara`, query/validate đạt | Trang 6, 16, 21 và contact sheet đã xem | Giữ lại |
