# Adapter thành phần native

## Mục đích

Markdown importer chỉ là một đường nhập text/block. Mọi cấu trúc mà importer không biểu diễn đúng
phải đi qua một adapter native OfficeCLI, không bị làm phẳng thành text. Adapter là hợp đồng cho một
**biến thể** thành phần, không phải lời hứa rằng mọi tính năng cùng tên đều được hỗ trợ.

Không duy trì danh sách capability tĩnh. Mỗi lần dựng hợp hai inventory của nguồn và template, tra
`officecli help docx <element>` ở phiên bản đang dùng, rồi chỉ kích hoạt adapter có đủ bằng chứng.

## Manifest thành phần

Trong `content-plan.md`, tạo một dòng cho mỗi thành phần hoặc nhóm lặp có cùng công thức:

| ID/boundary nguồn | Cú pháp và payload nguồn | Native/composite đích | Anchor hoặc sentinel | Công thức đã diễn tập | Chuyển đổi được phép | Readback/soi | Trạng thái |
|---|---|---|---|---|---|---|---|

`ID/boundary nguồn` phải ổn định sau khi chuẩn hoá: ordinal trong block, heading cha, text lân cận
hoặc hash payload. `Anchor hoặc sentinel` phải phân giải duy nhất ở file staging. Nếu một component
cần nhiều node DOCX, `Native/composite đích` phải liệt kê toàn bộ node nhìn thấy được; đừng gọi một
property accessibility là caption hay nội dung thay thế.

## Hợp đồng một adapter

Một adapter chỉ là `SUPPORTED` cho đúng biến thể của nó khi đã chứng minh tất cả:

1. Nhận diện — cú pháp/asset nguồn và ranh giới được xác định, không trùng lặp.
2. Thẩm quyền — zone, asset và việc sinh/xoá marker được policy cho phép.
3. Đặt vị trí — anchor/sentinel được query lại sau khi Markdown hay cấu trúc đã chèn.
4. Ghi native — help hiện hành và thao tác `add`/`set`/`remove` có phạm vi nhỏ đã diễn tập.
5. Readback — selector/property hoặc text canonical xác nhận node đúng số lượng, đúng quan hệ và
   đúng vị trí; thành phần không có property Get phải có phép readback thay thế được ghi rõ.
6. Thị giác — xem trang có component, caption, xuống dòng và hàng xóm liên quan.
7. Cleanup — marker hay syntax tạm chỉ bị xoá sau khi 3–6 thành công; không còn marker hoặc bản sao
   nguồn không được policy cho phép.

Thiếu một mục là `UNSUPPORTED` hoặc `SUPPORTED WITH REVIEW`, tùy ranh giới an toàn đã biết; không
được thay bằng body hoặc syntax nguồn thô.

## Transaction và rollback

Diễn tập trên copy riêng. Khi áp dụng, dùng batch nguyên khối có rollback đã chứng minh, hoặc tạo
một output staging mới và chỉ promote nó sau khi toàn bộ adapter của pha đó `validate` và readback
đạt. Không dùng `|| true`, không nuốt warning/parser error, và không tiếp tục trên file đã ở trạng
thái một phần.

Một warning làm thay đổi payload hoặc khiến command chain ngắt là kết quả của pha đó. Ghi source,
lỗi và ứng viên sửa vào `fidelity-delta.md`; thử lại trên copy sạch theo giới hạn repair. Không suy
ra rằng payload tương đương chỉ vì kết quả render trông gần giống.

## Component ghép và component có anchor

| Biến thể | Native/composite tối thiểu | Điều phải diễn tập thêm |
|---|---|---|
| Display equation | `equation` display | Anchor/sentinel, parser/readback và trang equation; đọc [adapter equation](equation-adapter.md). |
| Inline equation | `equation` inline + recipe đặt giữa run | Vị trí chính xác trong paragraph và định dạng các run hai bên. Chưa có recipe thì `UNSUPPORTED`. |
| Footnote/endnote | reference tại paragraph + note part | Chỉ số chèn trong paragraph, thứ tự reference, text note và render chân/cuối trang. |
| Hình có caption | `picture` + paragraph caption, và `field`/`SEQ` khi cần | Asset source, `relId`, kích thước/crop/alt, thứ tự hình–caption và numbering hiển thị. `table.caption` là metadata accessibility, không phải caption nhìn thấy được. |
| Hyperlink/comment | node native tại paragraph/run | Range/anchor, target và readback mối quan hệ. |
| Chart/shape/textbox/diagram | node drawing native | Giới hạn renderer, kích thước/neo, khả năng chỉnh sửa và trang render. |
| TOC/cross-reference/field | field hoặc `toc` | Cache, staleness, bookmark target và trạng thái hiển thị đã policy hoá. |

Các dòng này là routing, không phải support matrix mặc định. Ví dụ, `picture` có đường ghi không
chứng minh được caption theo template; `equation` inline có mode không chứng minh được placement.

## Rehearsal hồi quy tối thiểu

Mỗi thay đổi adapter phải kiểm ít nhất: một payload chấp nhận, một lỗi/giới hạn được báo rõ, placement
ở giữa nội dung, cleanup marker không tạo bản sao, `validate`/query, và trang render có liên quan.
Với ảnh–caption, kiểm thêm relationship và caption nhìn thấy; với footnote/endnote, kiểm reference
và note body; với equation, kiểm cả parser warning và công thức phức tạp đại diện.
