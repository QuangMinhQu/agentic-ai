# Gate thẩm định

Việc thẩm định gắn với từng danh tính template, từng phiên bản OfficeCLI, từng slot, từng danh sách
thành phần, từng công thức, và từng đường render. Diễn tập là kiểm thử đúng thao tác sẽ chạy thật,
trên một bản copy template dùng một lần.

1. Phân giải ranh giới slot và managed zone, quyền sở hữu theo policy, và anchor của các vùng bảo
   toàn — tất cả trên bản copy.
2. Chèn sentinel bao phủ cả text ngắn lẫn text dài, các cấp heading được tuyên bố, biến thể inline,
   và từng thành phần đặc biệt. Một slot dạng body phải tràn qua một trang; `Hello world` là không đủ.
3. Chạy thử công thức nhân bản hoặc công thức gõ tay đã dự tính, cùng thao tác
   xoá/thay thế/tái sinh mà bạn định dùng.
4. Chạy `officecli validate`, rồi truy vấn độc lập section, field, bookmark và định dạng.
5. Render và xem mọi trang khi tài liệu nhỏ; nếu không thì xem một contact sheet cộng với các trang
   đại diện ở cỡ đầy đủ, mọi điểm chuyển section, và một mẫu cho từng vai trò đầu ra.
6. Huỷ bản diễn tập. Ghi lại bằng chứng và chỉ thẩm định những slot/thành phần đã đạt.

Từ chối khi: có lỗi schema hoặc issue nghiêm trọng, hình học section hay tham chiếu header/footer
bị đổi, bản kiểm kê vùng bảo toàn bị đổi, trạng thái sau khi dựng của phần thuộc quyền policy không
khớp, thiếu anchor, xuất hiện trang trắng ngoài dự kiến, hoặc đầu ra thị giác không được chấp nhận.

Nếu một vai trò khác biệt về mặt thị giác nhưng phạm vi mục tiêu và công thức gõ tay của nó vẫn an
toàn, hãy ghi `REPAIRABLE` kèm delta của vai trò đó, thay vì từ chối trước khi builder kịp sửa. Nếu
không có bộ render, ghi `BLOCKED — VISUAL BACKEND`; đó là một lần bàn giao sang môi trường khác,
không bao giờ là `PASS` thị giác. `PROFILED` không phải là giấy phép dựng tài liệu.
