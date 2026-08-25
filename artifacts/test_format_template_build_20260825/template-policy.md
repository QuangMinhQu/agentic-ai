# Policy sửa đổi template

Trạng thái: APPROVED
Chủ sở hữu/người duyệt policy: Người dùng, theo yêu cầu gốc ngày 2026-08-25
Danh tính/phiên bản template: SHA-256 `49a36b1d4418d449cd78a346d79810bcb2fe89bb3a92263b1b3d925bd046d909`, OfficeCLI `1.0.144`
Cập nhật lần cuối: 2026-08-25

## Mode thẩm quyền

`managed-manuscript`

## Các bề mặt được bảo toàn

| Bề mặt | Anchor hoặc danh tính trong bản kiểm kê | Bất biến bắt buộc sau khi dựng |
|---|---|---|
| Hình học/carrier của section | `/section[1]`, `/section[2]` | Giữ số section, khổ A4, lề, kiểu ngắt và page numbering. |
| Header/footer | `/header[1..3]`, `/footer[1]` | Giữ nguyên tham chiếu và nội dung native. |
| Bìa và phần đầu tài liệu | Các paragraph trước `/body/p[@paraId=04C2E2D0]` | Không sửa bìa và phần front matter template ngoài các quyết định explicit bên dưới. |
| Theme/style/numbering | `/styles`, `/numbering` | Không sửa global style, theme hoặc numbering definitions. |
| Media template | `/body/p[@paraId=114C20C7]/r[1]` | Bảo toàn media template; không dùng lại làm hình nội dung nguồn. |

## Các managed zone

| Zone | Anchor đầu/cuối | Thao tác: replace/remove/append/fill | Thành phần được phép | Trạng thái dự kiến sau khi dựng |
|---|---|---|---|---|
| `main_manuscript` | Bắt đầu `/body/p[@paraId=04C2E2D0]`; kết thúc `/body/p[@paraId=3F0FE4AF]` | replace | heading, paragraph, table, display equation; ảnh chỉ khi có asset nguồn | Chỉ còn nội dung từ `test_noidung.md`, theo thứ tự nguồn. |

## Text tồn đọng trong managed zone

| Zone | Anchor/định danh text | Phân loại: preserve/replace/remove/generate | Nguồn hoặc lý do đã duyệt | Phép kiểm sau dựng |
|---|---|---|---|---|
| `main_manuscript` | `GIỚI THIỆU` đến tài liệu tham khảo template | replace | Thay bằng toàn bộ nội dung Markdown nguồn; không viết lại. | Không còn text placeholder/template cũ trong zone; đối chiếu text nguồn. |

## Asset từ nguồn và component ghép

| Asset/component | Đường dẫn hoặc định danh nguồn | Quyền dùng/thay thế | Vị trí/anchor dự kiến | Bất biến hoặc phép kiểm sau dựng |
|---|---|---|---|---|
| Display equation | 10 block `$$...$$` trong Markdown | replace bằng native `equation` nếu parser/readback đạt; cho phép chuẩn hóa cú pháp kích thước vô nghĩa toán học khi được ghi log | Theo paragraph lân cận trong zone | Query equation, validate và soi trang chứa công thức. |
| Inline math | Các span `$...$` trong paragraph | không tự chuyển đổi khi chưa có recipe placement | Giữ verdict riêng trong `content-plan.md` | Không được âm thầm làm phẳng; nếu không hỗ trợ thì `UNSUPPORTED`. |
| Bảng GFM | 7 bảng chữ nhật trong Markdown | replace bằng native table qua Markdown importer đã diễn tập | Theo heading cha | Query rows/cols/cell text và soi render. |

## Cấu trúc template thuộc quyền sở hữu

| Cấu trúc | Quyền sở hữu hiện tại | Hành động của policy | Cần công thức/diễn tập | Trạng thái dự kiến sau khi dựng |
|---|---|---|---|---|
| Field của TOC | preserved | preserve | inventory trước/sau | Có thể giữ cache cũ; không gọi là TOC hiện hành nếu không refresh được. |
| Danh mục hình/bảng và field dẫn hướng khác | preserved | preserve | inventory trước/sau | Giữ nguyên hạ tầng template. |
| Bookmark của heading | preserved | preserve | query bookmark | Không có bookmark template trong inventory. |
| Bookmark khác | preserved | preserve | query bookmark | Không có bookmark template trong inventory. |
| Media/caption thuộc quyền nội dung | managed | remove template-only media/caption trong zone; không sinh asset mới | diễn tập remove + query picture | Không còn media template trong managed zone; media ngoài zone giữ nguyên. |
| Section/thành phần chỉ có trong template, không có ở nguồn | preserved | preserve | section/header/footer readback | Giữ nguyên hạ tầng; text managed cũ được replace như trên. |

## Phần khuyết ở nguồn và thẩm quyền sinh mới

| Thành phần nguồn bị thiếu | Bảo toàn, xoá, hay sinh mới? | Nguồn/câu chữ đã được duyệt | Bằng chứng bắt buộc |
|---|---|---|---|
| Bìa | bảo toàn | Template | section/header/footer và render. |
| Kết luận riêng | không sinh mới | Không có trong nguồn | Không có văn xuôi sinh mới. |
| Hình minh họa thật | không sinh mới | Nguồn chỉ có marker `[Hình ...]` | Không dùng media template làm thay thế. |

## Diễn tập và chấp nhận

| Thao tác của policy | Công thức ổn định | Bằng chứng readback/thị giác | Đã thẩm định? |
|---|---|---|---|
| Replace main manuscript | remove theo `paraId`/node đã query từ cuối lên; add Markdown staging vào `/body` | query text/heading/table/equation, validate, screenshot | QUALIFIED sau rehearsal. |
| Bảo toàn section/header/footer/field/media ngoài zone | inventory query trước/sau | so sánh JSON inventory | QUALIFIED sau rehearsal. |

## Thẩm quyền sửa chữa độ trung thực

| Phạm vi | Được phép sửa | Cấm sửa | Số vòng lặp khác biệt tối đa cho mỗi vai trò/lớp vấn đề |
|---|---|---|---:|
| `main_manuscript` | Định dạng có kiểu đã đo, chỉ trên mục tiêu mới nằm trong zone | Thay đổi style dùng chung, section, header/footer, field, media ngoài zone | 3 |

## Hồ sơ phê duyệt

Policy này được coi là `APPROVED` theo yêu cầu trực tiếp của người dùng trong `request.md`; không mở rộng quyền sở hữu ngoài các bề mặt đã liệt kê.
