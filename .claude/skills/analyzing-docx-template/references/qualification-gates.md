# Gate thẩm định

Việc thẩm định gắn với từng danh tính template, từng phiên bản OfficeCLI, từng slot, từng danh sách
thành phần, từng công thức, và từng đường render. Diễn tập là kiểm thử đúng thao tác sẽ chạy thật,
trên một bản copy template dùng một lần.

1. Phân giải ranh giới slot và managed zone, quyền sở hữu theo policy, và anchor của các vùng bảo
   toàn — tất cả trên bản copy.
2. Chèn sentinel bao phủ cả text ngắn lẫn text dài, mọi cấp heading được tuyên bố, biến thể inline,
   và từng thành phần đặc biệt trong inventory. Với mỗi thành phần native sẽ dùng, diễn tập đúng
   operation ghi/readback thay vì coi kết quả importer Markdown là bằng chứng. Một slot dạng body
   phải tràn qua một trang; `Hello world` là không đủ.
3. Chạy thử công thức nhân bản hoặc công thức gõ tay đã dự tính, cùng thao tác
   xoá/thay thế/tái sinh mà bạn định dùng.
   Với component native/ghép, thử cả placement theo anchor/sentinel và cleanup marker. Một lỗi
   parser hoặc warning làm thay đổi payload phải dừng copy diễn tập đó; không được nuốt lỗi để chạy
   tiếp phần còn lại.
4. Chạy `officecli validate`, rồi truy vấn độc lập section, field, bookmark và định dạng.
5. Render và xem mọi trang khi tài liệu nhỏ. Với tài liệu dài, contact sheet chỉ dùng để định vị:
   nó không phải bằng chứng đọc được nếu đã bị thu nhỏ quá mức. Xem ở cỡ đầy đủ mọi trang chứa ranh
   giới managed/preserved, điểm chuyển section, field hay media tái sinh, và từng vai trò/thành phần
   đã tạo hoặc sửa; cộng thêm mẫu trải đều từ đầu, giữa và cuối từng section dài. Ghi danh sách trang
   đã xem và lý do phủ của từng trang.
6. Huỷ bản diễn tập. Ghi lại bằng chứng và chỉ thẩm định những slot/thành phần đã đạt.

Từ chối khi: có lỗi schema hoặc issue nghiêm trọng, hình học section hay tham chiếu header/footer
bị đổi, bản kiểm kê vùng bảo toàn bị đổi, trạng thái sau khi dựng của phần thuộc quyền policy không
khớp, thiếu anchor, xuất hiện trang trắng ngoài dự kiến, hoặc đầu ra thị giác không được chấp nhận.

Cũng từ chối khi **hồ sơ không có bản ghi exemplar cho một vai trò mà lần dựng sẽ tạo ra**. Một hồ sơ
chỉ có contact sheet làm "render baseline" là chưa lập hồ sơ xong: contact sheet định vị được trang,
nhưng không đo được property của một vai trò. Bảng exemplar theo vai trò là mục bắt buộc, và phải phủ
cả phần đầu tài liệu — title, tác giả, đơn vị công tác, abstract, từ khoá — chứ không chỉ heading và
body. Đây chính là những vai trò mà Markdown importer hay ánh xạ sai nhất: một `# Tiêu đề` của nguồn
rất dễ rơi vào style `heading 1` dành cho heading mục, thay vì vào vai trò title của template.

Nếu một vai trò khác biệt về mặt thị giác nhưng phạm vi mục tiêu và công thức gõ tay của nó vẫn an
toàn, hãy ghi `REPAIRABLE` kèm delta của vai trò đó, thay vì từ chối trước khi builder kịp sửa. Nếu
không có bộ render, ghi `BLOCKED — VISUAL BACKEND`; đó là một lần bàn giao sang môi trường khác,
không bao giờ là `PASS` thị giác. `PROFILED` không phải là giấy phép dựng tài liệu.
