# Chuẩn đối chiếu thị giác và điều kiện được sửa chữa

## Mục đích

Một hồ sơ phải cung cấp nhiều hơn là một cái tên style. Với mọi vai trò mà một lần dựng có thể tạo
ra, hãy ghi lại một exemplar của template đủ để builder về sau chẩn đoán được sai lệch thị giác:
đường dẫn OfficeCLI chính xác, readback có kiểu, một trang hoặc một vùng cắt đã render khi có thể
render, và lý do ngữ nghĩa khiến nó là mục tiêu đối chiếu.

Đối chiếu theo vai trò, không so từng pixel giữa hai tài liệu. Một bản thảo có text mới thì đương
nhiên phân trang lại; nhưng các vai trò H2, body, header của bảng và tài liệu tham khảo của nó vẫn
phải khớp với các exemplar tương ứng trong template, trừ khi policy đã ghi nhận một khác biệt được
chấp nhận.

"Không so từng pixel" **không** có nghĩa là không đặt cạnh nhau. Với mỗi vai trò, bản render của
exemplar trong template và bản render của chính vai trò đó trong đầu ra phải được mở cùng lúc và so
trực tiếp. Một đầu ra sai họ font, sai canh lề, mất in nghiêng hay mất kiểu chữ hoa vẫn trông hoàn
toàn hợp lý khi xem một mình; nó chỉ lộ ra khi có template nằm bên cạnh. Xem một mình bản đầu ra
không phải là một lần đối chiếu.

## Phạm vi xem và độ đọc được

Contact sheet là bản đồ điều hướng, không phải mặc định là bằng chứng thị giác. Chỉ tính một ảnh là
đã xem khi chữ, ký hiệu, đường viền và lỗi bố cục của vùng đang kiểm tra còn đọc được ở kích thước
được mở; một dải trang bị co đến mức không thể phân biệt nội dung không thể chứng minh `MATCHED`.

Với tài liệu ngắn, xem từng trang. Với tài liệu dài, lập bảng phủ trang: mọi trang có ranh giới
managed/preserved, chuyển section, bảng/ảnh/phương trình, field hoặc danh sách tái sinh, và mỗi vai
trò mới/sửa phải có một trang cỡ đầy đủ. Bổ sung các trang từ đầu, giữa và cuối của từng section dài
để tránh bỏ sót phần đuôi. Ghi tổng số trang, trang đã xem và khoảng trống không được phủ; vùng
không được xem không được dùng làm căn cứ cho một verdict thị giác toàn tài liệu.

## Điều kiện để được xếp là sửa chữa được

Một vai trò là `REPAIRABLE` khi hội đủ tất cả các điều sau:

1. Các mục tiêu đầu ra nằm bên trong một managed zone đã được duyệt, hoặc một strict slot tường minh.
2. Template có một exemplar ngữ nghĩa và có readback property có kiểu.
3. Hồ sơ đã ghi một công thức sửa đổi/readback bằng OfficeCLI cho vai trò đó.
4. Công thức đó có phạm vi không thể chạm tới các bề mặt được bảo toàn hay các vai trò đầu ra không
   liên quan.

Ví dụ, một H2 nhập vào chỉ được sửa bằng một exemplar H2 đã đo, và chỉ trên các ID đoạn H2 đã nhập
nằm trong managed zone. Sửa mọi đoạn mang style `Normal` dùng chung không phải là sửa có phạm vi,
khi trang bìa hay header cũng đang dùng chính style đó.

## Bản ghi chuẩn đối chiếu bắt buộc

Với mỗi vai trò body, heading, danh sách, header/cell của bảng, caption, tài liệu tham khảo, và mỗi
ngoại lệ đã được duyệt, hãy ghi:

| Hạng mục | Bằng chứng bắt buộc |
|---|---|
| Vai trò ngữ nghĩa | Vì sao exemplar này là mục tiêu đối chiếu đúng |
| Mục tiêu cấu trúc | Đường dẫn template ổn định và phạm vi mục tiêu đầu ra dự kiến |
| Chuẩn có kiểu | Font ở mọi slot liên quan, cỡ chữ, màu, nhấn mạnh, canh lề, giãn dòng, thụt lề, cờ phân trang, và property của bảng/cell nếu áp dụng |
| Chuẩn thị giác | Trang render hoặc vùng cắt, hoặc `BLOCKED — VISUAL BACKEND` kèm lỗi môi trường chính xác |
| Công thức sửa chữa | Thao tác OfficeCLI đã đo và readback sau khi sửa đổi. Phải là một lệnh **chạy được**: đúng element/operation, đúng các `--prop` mang giá trị đã đo, và selector khoanh vùng mục tiêu. Một cụm từ như "paragraph target trong zone" không phải công thức — builder sẽ đọc nó thành "chưa đủ bằng chứng để sửa an toàn" rồi bỏ dở. |

Nếu không có bộ render, hãy ghi lại chuẩn có kiểu và tiếp tục phần việc năng lực/diễn tập. Trạng
thái thị giác của hồ sơ khi đó là `BLOCKED — VISUAL BACKEND`, không phải `UNSUPPORTED`; một môi
trường xem được bằng mắt sau này phải hoàn tất việc đối chiếu thị giác trước mọi tuyên bố bàn giao.

## Phân loại

- `MATCHED`: đã chấp nhận cả đối chiếu có kiểu/readback lẫn đối chiếu thị giác.
- `REPAIRABLE`: tồn tại một sai lệch vai trò có phạm vi rõ, hoặc bằng chứng thị giác còn treo, nhưng
  đã có sẵn một công thức an toàn. Nó đòi hỏi vòng lặp sửa chữa của builder; nó không phải giấy phép
  bàn giao.
- `UNSUPPORTED`: không tồn tại phạm vi mục tiêu an toàn, exemplar, công thức ghi/readback, hay thẩm
  quyền nào.

Tuyệt đối không lấy một tên style, một heading Markdown chung chung, hay một lần nhập liệu thành
công làm bằng chứng khớp về thị giác.
