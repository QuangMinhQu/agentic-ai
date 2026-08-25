# Delta độ trung thực

Trạng thái: REPAIRING/REVIEWED; không có vòng sửa native equation vì chưa có công thức được thẩm định.

| Vai trò/mục tiêu | Exemplar template và chuẩn có kiểu | Readback/quan sát đầu ra | Delta và lý do | Sửa chữa có phạm vi | Vòng | Kết quả |
|---|---|---|---|---|---:|---|
| Body | `Normal_style`: Times New Roman 14 pt, justify, 1.5x, spaceBefore 4 pt | Paragraph body render được, xuống dòng và căn lề ổn định ở trang 8 | Không phát hiện delta nghiêm trọng trong mẫu đã xem | Không cần sửa style dùng chung | 0 | MATCHED trong mẫu |
| H2/H3 | Heading exemplar trong slot, Times New Roman 14 pt, đậm, 1.5x | Outline nhận đúng 6 H2 và 2 H3; render body giữ phân cấp | Không phát hiện delta nghiêm trọng trong mẫu đã xem | Không cần sửa style dùng chung | 0 | MATCHED trong mẫu |
| Bảng Markdown | Bảng template 4x3 là exemplar tham khảo | Bảng 3 cột trên trang 8 và 12 không bị cắt xén | Có thể cần rà soát thêm với toàn bộ bảng dài | Chỉ sửa cell/table trong slot nếu người dùng yêu cầu | 0 | SUPPORTED WITH REVIEW |
| Equation text | Không có đường native đã thẩm định | Trang 12 hiển thị literal `$$\kappa = ...$$` | Native equation chưa được tạo; do giới hạn importer | Không chuyển đổi âm thầm; cần yêu cầu riêng để sinh native equation | 0 | UNSUPPORTED native equation |
