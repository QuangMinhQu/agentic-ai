# Delta độ trung thực

Trạng thái: REPAIRING

| Vai trò/mục tiêu | Exemplar template và chuẩn có kiểu | Readback/quan sát thị giác của đầu ra | Delta và lý do | Sửa chữa có phạm vi | Vòng | Kết quả |
|---|---|---|---|---|---:|---|
| Body paragraph | `/body/p[@paraId=4C9C80FE]`, 14pt Times New Roman, justify, 1.5x | Output paragraphs có 14pt nhưng nhiều warning thiếu first-line indent | Importer không kế thừa toàn bộ typed body properties | Chỉ set trực tiếp paragraph output sau khi có selector ổn định | 0 | REPAIRABLE, chưa chạy |
| Equation display | `/body/oMathPara[1]`, mode display | `query equation` trả 10; mọi block display có native readback; paragraph literal `$$` đã xoá | Importer không tự map; một số token LaTeX bị cảnh báo khi parser đọc | `set` thủ công cả 10 equation bằng cú pháp tương đương parser-compatible; query/validate/screenshot | 2 | MATCHED về cấu trúc và parser; visual representative đã xem |
| Table | `/body/tbl[2]`, rectangular | Output có 9 bảng nguồn rectangular | Readback shape đạt; chưa xem cell ở cỡ đọc được | Đo và set riêng mục tiêu nếu cần | 0 | REPAIRABLE |

Không được kết luận `MATCHED` hoặc `QA VERIFIED` khi equation còn thiếu và chưa xem trang output đầy đủ.
