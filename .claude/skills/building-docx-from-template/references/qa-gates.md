# Gate QA

| Gate | Bằng chứng bắt buộc |
|---:|---|
| 0 Phạm vi và toàn vẹn nội dung | Đúng đầu vào, bản gốc không đổi, đủ độ phủ, các phép biến đổi đều được cho phép, không còn sentinel hay placeholder. |
| 1 Điều kiện tiên quyết | Đúng hồ sơ và phiên bản, slot/zone đã thẩm định, có policy đã duyệt khi cần, anchor là duy nhất, thành phần được hỗ trợ, không có raw chưa kiểm thử. |
| 2 Toàn vẹn thực thi | File đầu ra là một bản copy, các hành động khớp kế hoạch, cảnh báo/rollback đã được ghi, đã save/close. |
| 3 Schema và issue | `officecli validate` và `officecli view … issues --json`; lỗi schema hoặc issue nghiêm trọng là từ chối. |
| 4 Tuân thủ policy về cấu trúc | Section/hình học/header-footer/style/numbering/theme được bảo toàn cùng các bất biến của chúng; field/TOC/bookmark/media thuộc quyền policy khớp với trạng thái sau đã khai báo là tái sinh/xoá bỏ/bảo toàn; không có trang trắng ngoài dự kiến. |
| 5 Cấu trúc ngữ nghĩa | Text, thứ tự, outline, ranh giới nhóm, và vị trí đặt của vai trò đặc biệt/danh sách/bảng/ảnh/phương trình. |
| 6 Readback định dạng | Mọi vai trò đặc biệt và ngoại lệ, mọi heading, header của bảng, và mọi mục tiêu raw; sổ ghi delta độ trung thực vai trò, cùng việc lấy mẫu đại diện phần body lặp lại. Một delta sửa chữa được thì bắt buộc phải vào vòng lặp sửa chữa. |
| 7 Soi bằng mắt | Xem bản render để kiểm phân cấp, xuống dòng, cắt xén, phân trang, danh sách, bảng, caption, tài liệu tham khảo, header/footer, điểm chuyển section, và mọi mẫu vai trò đã sửa. Một sai lệch sửa chữa được thì bắt buộc phải vào vòng lặp sửa chữa. |
| 8 Tuyên bố bàn giao | `QA VERIFIED` chỉ sau khi Gate 0–7 đều đạt; `FORMALLY VERIFIED` cần thêm bằng chứng vét cạn. |

Với mọi ranh giới managed zone, mọi bề mặt được tái sinh, và mọi vai trò đã sửa, hãy kèm một lần soi
bằng mắt có mục tiêu, dùng `officecli view <output.docx> screenshot`. Nếu thao tác screenshot đó
không khả dụng, ghi `BLOCKED — VISUAL BACKEND`, giữ lại file đầu ra cùng `fidelity-delta.md`, và
chuyển sang một môi trường xem bằng mắt được cho phép. Đây không phải `PASS`, cũng không phải
template `UNSUPPORTED`. Render toàn bộ trang ở cỡ đầy đủ với tài liệu ngắn; nếu không thì soi một
contact sheet, các trang đại diện ở cỡ đầy đủ, và mọi điểm chuyển section. Sau một lần sửa về thị
giác, chạy lại mọi gate cấu trúc, định dạng và thị giác bị ảnh hưởng. `NOT RUN` không bao giờ hàm ý
`PASS`.
