# Chuẩn hoá đầu vào

Đọc file Markdown gốc trước và giữ nguyên nó. Chỉ tạo một file Markdown tương thích khi thật sự cần;
liên kết nó từ `content-plan.md`, liệt kê mọi phép biến đổi, và tuyệt đối không coi nó là một bản
viết lại lén lút.

Phần nhập Markdown của OfficeCLI hỗ trợ heading, đoạn văn, danh sách có thứ tự và không thứ tự, code
fence, bảng dạng pipe của GFM, blockquote, đường kẻ ngang, và các kiểu nhấn mạnh inline thông dụng.
Ở phiên bản 1.0.144, link và ảnh bị hạ xuống thành text hiển thị, các ô bảng mất định dạng inline,
blockquote lồng nhau bị làm phẳng, và một số dạng danh sách thưa không được nhận là nội dung của
item. Vì vậy, mặc định hãy khảo sát Markdown một cách trực tiếp.

Chỉ dùng Pandoc để khảo sát hoặc chuẩn tắc hoá các AST inline phức tạp, công thức toán hiển thị,
citation, khối raw, hoặc Markdown còn nhập nhằng. Nó có thể sinh ra bằng chứng tạm thời hoặc Markdown
đã được rà soát; nó tuyệt đối không được ghi file `.docx` bàn giao. Phương trình, relationship của
ảnh, hay bất kỳ cấu trúc nào khác nằm ngoài hồ sơ đã thẩm định đều là `UNSUPPORTED`, trừ khi có một
phép biến đổi tương thích được người dùng cho phép và được ghi lại.
