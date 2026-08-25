# Công thức OfficeCLI

Chạy `officecli help docx` và help của từng element/operation cụ thể trước khi dùng một công thức.
Ghi lệnh help đó vào support matrix hoặc build plan, đặc biệt khi một Markdown importer không biểu
diễn được thành phần nhưng OfficeCLI có đường native. Ưu tiên phản hồi từ MCP; các lệnh CLI tương
đương dưới đây là ví dụ cho phương án fallback.

## Phiên resident và batch

```bash
officecli open output.docx
officecli batch output.docx --commands '[{"command":"query","selector":"paragraph"}]'
officecli save output.docx
officecli close output.docx
```

Giữ mỗi batch nguyên khối cho đúng một mục đích, ví dụ thay thế một slot chính, hoặc định dạng phần
tài liệu tham khảo. Ghi lại việc commit/rollback của batch cùng các cảnh báo vào `run-log.md`. Truy
vấn lại sau khi batch đó làm đổi cấu trúc.

Với adapter native, ưu tiên output staging mới và chỉ promote khi toàn pha đạt `validate`, query và
kiểm tra marker/duplicate. Nếu batch có thể rollback theo OfficeCLI, diễn tập rollback trước. Không
thêm `|| true` vào chain OfficeCLI: lỗi/warning có ảnh hưởng payload phải dừng pha, giữ log và quay
về copy sạch hoặc rollback nguyên khối.

## Nhóm nội dung Markdown

```bash
officecli add output.docx /body --type markdown --prop src=work/main-manuscript.md
```

Thao tác nhập này tạo ra các khối gốc của Word và chỉ trả về đường dẫn của khối đầu tiên. Dùng nó
cho một nhóm đã được thăm dò trước và đã được hỗ trợ; sau đó truy vấn các khối vừa chèn trước khi
định dạng. Trước khi dựa vào `--before` hay `--after` cho một lần nhập nhiều khối, hãy diễn tập đúng
hành vi đó trên bản copy template. Nếu không, hãy dùng cách chèn/di chuyển có kiểu thông qua các ID
ổn định.

## Có kiểu, nhân bản, và raw

Sau khi đã tra help, đọc [adapter thành phần native](component-adapters.md) và diễn tập, dùng cách
chèn có kiểu cho paragraph/table/equation/picture và tương tự, với các vai trò đặc biệt. Chỉ nhân
bản (`--from`) sau khi một lần diễn tập riêng cho template đó chứng minh rằng nó không nhân đôi các
đối tượng con bị cấm. Chỉ dùng `raw-set` sau khi đã xác định DOM không đủ dùng, đã khoanh vùng và
khảo sát mục tiêu, đã ghi lại XPath và hành động, đã diễn tập, và đã validate/readback/render sau
khi thay đổi. Raw không bao giờ là lối tắt để né một lựa chọn ngữ nghĩa còn chưa rõ.

## Soi bằng mắt

```bash
officecli view output.docx screenshot --grid auto --out render/contact-sheet.png --json
```

Dùng thao tác này cho chuẩn đối chiếu của template, cho từng vòng sửa chữa, và cho bản đầu ra cuối
cùng. Chỉ yêu cầu screenshot theo trang cụ thể sau khi đã kiểm tra help hiện hành của OfficeCLI.
Không thử một lệnh con `render` do bạn tự bịa ra. Nếu chính `screenshot` báo không có
browser/backend, hãy giữ lại file đầu ra cùng sổ ghi delta và dùng `BLOCKED — VISUAL BACKEND` kèm
lỗi chính xác.
