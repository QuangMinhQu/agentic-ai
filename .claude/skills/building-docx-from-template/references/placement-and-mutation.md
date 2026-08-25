# Đặt nội dung và sửa đổi

Ánh xạ mỗi nhóm ngữ nghĩa vào đúng một slot chính đã thẩm định, hoặc một managed zone. Ghi lại
section, mode, anchor, policy quyền sở hữu, và lý do. Trước khi chèn, đối chiếu cây heading nguồn
với cây heading dự kiến sau dựng: một heading scaffold được tái dùng phải được ghi như một ánh xạ,
không chèn lặp lại; một heading nguồn không có ánh xạ là điều kiện dừng.

Số lượng section vật lý không quyết định số lượng nhóm. Không từ chối một template nhiều section chỉ
vì nó có hơn một section; chỉ từ chối khi slot cần thiết hoặc bằng chứng bảo toàn không ổn định.

Sắp thứ tự các thao tác sửa đổi để hạn chế trôi đường dẫn:

1. Copy/mở file đầu ra từ template, phân giải các anchor trong hồ sơ, và chụp lại bản kiểm kê theo policy.
2. Thêm các bookmark anchor V3 đã diễn tập, nếu cần.
3. Xoá các dải thay thế được, xoá từ cuối ngược lên.
4. Chèn phần đầu tài liệu và các thành phần đặc biệt, rồi tới các nhóm chính, rồi tới các ngoại lệ.
5. Truy vấn lại section, anchor và các phần tử bị ảnh hưởng sau batch cấu trúc.
6. Áp dụng các batch định dạng/thành phần đã đo.
7. Với component special, query node native/composite và hàng xóm trước khi xoá sentinel hoặc marker
   staging; marker chỉ được xoá khi component tương ứng đã qua readback và visual QA dự kiến.
8. Chỉ thực hiện việc tái sinh hoặc xoá bỏ TOC/bookmark/media thuộc quyền policy sau khi thân tài
   liệu đã chốt, rồi save, rồi readback một cách độc lập. Đối với TOC, danh mục hình/bảng, cross-
   reference hoặc field dẫn hướng, kiểm trạng thái hiển thị so với outline mới: nếu không thể refresh
   bằng đường đã thẩm định thì policy phải nói rõ sẽ preserve, remove hay bàn giao với trạng thái
   không cập nhật; không được gọi một field cũ là khớp.

Nếu hai slot đều hợp lý và việc chọn khác nhau sẽ làm đổi nghĩa một cách đáng kể, hãy dừng lại chờ
người dùng quyết định. Nếu một anchor không còn phân giải được, hãy dừng; các chỉ số cũ là vô hiệu
sau khi cấu trúc thay đổi. Chi tiết cách thực thi các hành động thuộc quyền sở hữu, đọc
[thực thi thẩm quyền sửa đổi](mutation-authority-execution.md).
