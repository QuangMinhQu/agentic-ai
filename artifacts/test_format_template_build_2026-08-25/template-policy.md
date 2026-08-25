# Policy sửa đổi template

Trạng thái: APPROVED
Chủ sở hữu/người duyệt policy: yêu cầu trực tiếp của người dùng, 2026-08-25
Danh tính/phiên bản template: SHA-256 `49a36b1d4418d449cd78a346d79810bcb2fe89bb3a92263b1b3d925bd046d909`, OfficeCLI 1.0.144
Cập nhật lần cuối: 2026-08-25

## Mode thẩm quyền

`managed-manuscript`

## Các bề mặt được bảo toàn

| Bề mặt | Anchor hoặc danh tính trong bản kiểm kê | Bất biến bắt buộc sau khi dựng |
|---|---|---|
| Hình học/carrier của section | `/section[1]`, `/section[2]` | Giữ 2 section, khổ A4, lề, kiểu ngắt và page numbering hiện có. |
| Header/footer | `/header[1]`, `/header[3]`, `/footer[1]` | Giữ relationship và nội dung header/footer. |
| Bìa và phần đầu tài liệu | Các đoạn trước `/body/p[@paraId=04C2E2D0]` | Giữ bìa, mục lục, danh mục và field hiện có. |
| Theme/style/numbering | `/styles`, `/numbering` | Không sửa style dùng chung hoặc numbering toàn cục. |
| Media và cấu trúc native | picture `relId=rId12`, equation hiện có | Giữ media template và native structure ngoài zone. |

## Các managed zone

| Zone | Anchor đầu/cuối | Thao tác: replace/remove/append/fill | Thành phần được phép | Trạng thái dự kiến sau khi dựng |
|---|---|---|---|---|
| `main-manuscript` | Đầu `/body/p[@paraId=04C2E2D0]` (GIỚI THIỆU), cuối ngay trước `/body/p[@paraId=7FA7A178]` (TÀI LIỆU THAM KHẢO) | replace | heading, paragraph, list, table, equation display | Chỉ còn bản thảo từ nguồn, theo đúng thứ tự nguồn; không còn placeholder thân bài. |
| `references-source` | `/body/p[@paraId=7FA7A178]` đến hết body | replace | heading, paragraph, list | Giữ heading TÀI LIỆU THAM KHẢO của nguồn và nội dung nguồn sau heading. |

## Text tồn đọng trong managed zone

| Zone | Anchor/định danh text | Phân loại: preserve/replace/remove/generate | Nguồn hoặc lý do đã duyệt | Phép kiểm sau dựng |
|---|---|---|---|---|
| `main-manuscript` | GIỚI THIỆU, CHƯƠNG 1, placeholder `Nội dung …`, hình/bảng/công thức mẫu, KẾT LUẬN | replace/remove | Thay bằng nội dung Markdown; xoá placeholder và nội dung mẫu không có trong nguồn. | Query text/outline; không còn sentinel hoặc prose mẫu. |
| `references-source` | tài liệu tham khảo VinBigData mẫu | replace | Nguồn có heading TÀI LIỆU THAM KHẢO nhưng không có mục tham khảo trong phần đã khảo sát; không bịa nội dung. | Query vùng cuối và đối chiếu source. |

## Cấu trúc template thuộc quyền sở hữu

| Cấu trúc | Quyền sở hữu hiện tại | Hành động của policy | Cần công thức/diễn tập | Trạng thái dự kiến sau khi dựng |
|---|---|---|---|---|
| Field của TOC | preserved | preserve | query field trước/sau | Giữ nguyên, có thể không phản ánh toàn bộ heading mới. |
| Bookmark của heading | preserved | preserve | query bookmark trước/sau | Không chạm vào bookmark template ngoài zone. |
| Media/caption thuộc quyền nội dung | managed sample content | remove nếu nằm trong manuscript scaffold và không có trong source | query picture trước/sau | Không còn media mẫu; không sinh media mới. |
| Section/thành phần chỉ có trong template | preserved | preserve | query section/header/footer trước/sau | Không thay đổi hạ tầng. |

## Phần khuyết ở nguồn và thẩm quyền sinh mới

| Thành phần nguồn bị thiếu | Bảo toàn, xoá, hay sinh mới? | Nguồn/câu chữ đã được duyệt | Bằng chứng bắt buộc |
|---|---|---|---|
| Hình ảnh | remove media mẫu trong managed zone; không sinh mới | Không có ảnh nguồn | query picture/relationship |
| Kết luận | remove placeholder template; không generate | Không có phần KẾT LUẬN trong source | query outline/text |
| TOC/danh mục | preserve | Field và text đầu tài liệu của template | query field/outline; không gọi là refreshed |

## Diễn tập và chấp nhận

| Thao tác của policy | Công thức ổn định | Bằng chứng readback/thị giác | Đã thẩm định? |
|---|---|---|---|
| Thay thân manuscript | replace theo anchor đã kiểm chứng, copy + add markdown/native special elements | query paragraph/table/equation/picture; validate; screenshot template | Có, cấu trúc và đường ghi đã kiểm. |
| Bảo toàn hạ tầng | không set/remove section/header/footer/field/bookmark/media | query section/field/bookmark/picture trước/sau | Có. |

## Thẩm quyền sửa chữa độ trung thực

| Phạm vi | Được phép sửa | Cấm sửa | Số vòng lặp khác biệt tối đa cho mỗi vai trò/lớp vấn đề |
|---|---|---|---:|
| Vai trò nhập trong `main-manuscript` và `references-source` | Định dạng có kiểu đã đo trên mục tiêu trong zone | Style dùng chung toàn cục và bề mặt bảo toàn | 3 |
