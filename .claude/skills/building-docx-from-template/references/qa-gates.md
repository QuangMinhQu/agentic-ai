# Gate QA

| Gate | Bằng chứng bắt buộc |
|---:|---|
| 0 Phạm vi và toàn vẹn nội dung | Đúng đầu vào, bản gốc không đổi, đủ độ phủ và ánh xạ một-một của heading nguồn, các phép biến đổi đều được cho phép. Đối chiếu manifest: mỗi component nguồn có đúng native/composite output hoặc verdict; không còn sentinel, syntax tạm, placeholder hay prose template không được policy cho phép. |
| 1 Điều kiện tiên quyết | Đúng hồ sơ và phiên bản, slot/zone đã thẩm định, có policy đã duyệt khi cần, anchor là duy nhất, component adapter có help + rehearsal placement/write/readback/cleanup, không có raw chưa kiểm thử. |
| 2 Toàn vẹn thực thi | File đầu ra là một bản copy, các hành động khớp kế hoạch, cảnh báo/rollback đã được ghi, đã save/close. |
| 3 Schema và issue | `officecli validate` và `officecli view … issues --json`; lỗi schema hoặc issue nghiêm trọng là từ chối. |
| 4 Tuân thủ policy về cấu trúc | Đối chiếu inventory trước/sau có định danh: section/hình học/header-footer/style/numbering/theme được bảo toàn cùng các bất biến của chúng; field/TOC/bookmark/media thuộc quyền policy khớp với trạng thái sau đã khai báo là tái sinh/xoá bỏ/bảo toàn; danh mục/TOC hiển thị phải khớp outline mới hoặc được policy ghi rõ là preserve cũ và không được gọi là hiện hành; không có trang trắng ngoài dự kiến. |
| 5 Cấu trúc ngữ nghĩa | Text, thứ tự, outline, ranh giới nhóm, và vị trí đặt của vai trò đặc biệt/danh sách/bảng/ảnh/phương trình. Với component ghép, kiểm toàn bộ cấu phần: ảnh–caption–field, reference–footnote/endnote, hoặc field–bookmark; không chỉ kiểm node đầu tiên. |
| 6 Readback định dạng | So sánh giá trị property có kiểu của từng mục tiêu đầu ra với exemplar: font/size/emphasis/màu, canh lề, spacing/line rule, thụt lề, pagination, numbering, cùng property bảng/cell phù hợp. Style name hoặc một lần đo mẫu không đủ; ghi selector, giá trị trước/sau và số mục tiêu đã kiểm. Một delta sửa chữa được thì bắt buộc phải vào vòng lặp sửa chữa. |
| 7 Soi bằng mắt | Xem bản render để kiểm phân cấp, xuống dòng, cắt xén, phân trang, danh sách, bảng, caption, tài liệu tham khảo, header/footer, điểm chuyển section, và mọi mẫu vai trò đã sửa. Ghi tổng số trang và bảng phủ: contact sheet chỉ để định vị, còn mọi ranh giới/role thành phần bị ảnh hưởng cùng các mẫu đầu-giữa-cuối của section dài phải được xem ở cỡ đọc được. Một sai lệch sửa chữa được thì bắt buộc phải vào vòng lặp sửa chữa. |
| 8 Tuyên bố bàn giao | `QA VERIFIED` chỉ sau khi Gate 0–7 đều đạt; `FORMALLY VERIFIED` cần thêm bằng chứng vét cạn. |

Với mọi ranh giới managed zone, mọi bề mặt được tái sinh, mọi component native/ghép và mọi vai trò đã sửa, hãy kèm một lần soi
bằng mắt có mục tiêu, dùng `officecli view <output.docx> screenshot`. Contact sheet không đọc được
không thể bù cho một trang đầy đủ; ghi rõ trang nào đã xem và lý do chúng phủ toàn bộ vùng rủi ro.
Nếu thao tác screenshot đó
không khả dụng, ghi `BLOCKED — VISUAL BACKEND`, giữ lại file đầu ra cùng `fidelity-delta.md`, và
chuyển sang một môi trường xem bằng mắt được cho phép. Đây không phải `PASS`, cũng không phải
template `UNSUPPORTED`. Render toàn bộ trang ở cỡ đầy đủ với tài liệu ngắn; nếu không thì dùng
contact sheet để định vị, rồi soi các trang rủi ro và đại diện ở cỡ đầy đủ, cùng mọi điểm chuyển
section. Sau một lần sửa về thị giác, chạy lại mọi gate cấu trúc, định dạng và thị giác bị ảnh hưởng.
`NOT RUN` không bao giờ hàm ý `PASS`.
