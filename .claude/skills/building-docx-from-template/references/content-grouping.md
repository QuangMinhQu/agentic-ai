# Gom nhóm nội dung

Dựng một cây heading: một heading sở hữu các khối theo sau nó, cho tới khi gặp một heading cùng cấp
hoặc cao hơn; các heading thấp hơn là con của nó. Phần mở đầu nằm trước heading đầu tiên là một nhóm
ứng viên cho phần đầu tài liệu, không phải body mặc định. Các nhãn như Abstract, References,
Appendix là ứng viên ngữ nghĩa, cần xác nhận lại từ ngữ cảnh.

Gom các nút liền kề có chung mục đích, chung slot, và chung chính sách vai trò mặc định. Các nhóm
điển hình là phần đầu tài liệu, abstract, thân bản thảo, tài liệu tham khảo, và phụ lục. Không tạo
quyết định riêng cho từng đoạn với phần text body lặp lại. Giữ các vai trò đặc biệt — title, tác
giả, abstract/từ khoá, caption, bảng, ảnh, phương trình, code/trích dẫn, và tài liệu tham khảo — ở
dạng ngoại lệ tường minh.

Phép kiểm tra độ phủ phải liệt kê mọi heading và khối cấp cao nhìn thấy được theo thứ tự nguồn, rồi
chỉ ra đúng một biểu diễn đầu ra: heading được chèn, heading scaffold được tái sử dụng, hoặc ngoại
lệ được phép. Mọi khối phải thuộc về một nhóm hoặc một ngoại lệ, và mỗi thứ đó đều có một slot mục
tiêu và một công thức được hỗ trợ. Một orphan thì cần được rà soát, hoặc là `UNSUPPORTED`; nó không
được phép trở thành body một cách vô tình.
