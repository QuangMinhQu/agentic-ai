# Quy tắc ngôn ngữ tiếng Việt

## Nguyên tắc bắt buộc

Chuyên đề phải được viết bằng tiếng Việt. Yêu cầu này áp dụng cho tiêu đề, đoạn văn, danh sách, ô bảng, chú thích hình/bảng và kết luận. Không dùng tiếng Anh như một lớp từ vựng thứ hai khi tiếng Việt đã diễn đạt được chính xác.

Ưu tiên theo thứ tự:

1. Thuật ngữ tiếng Việt đã được văn bản pháp quy, tiêu chuẩn, giáo trình hoặc cộng đồng chuyên môn sử dụng ổn định.
2. Cách diễn đạt tiếng Việt rõ nghĩa kèm thuật ngữ gốc trong ngoặc ở lần đầu nếu cần tránh nhập nhằng.
3. Thuật ngữ gốc khi chưa có cách dịch tiếng Việt ổn định; phải giải thích ý nghĩa bằng tiếng Việt ngay tại lần đầu.

Sau lần giới thiệu đầu tiên, chỉ dùng thuật ngữ tiếng Việt hoặc chữ viết tắt đã định nghĩa. Không lặp cặp song ngữ ở nhiều đoạn và không tạo câu bằng cách xen kẽ từ tiếng Anh với ngữ pháp tiếng Việt.

## Trường hợp được giữ nguyên

- Tên người, tổ chức, sản phẩm, phần mềm, giao thức và tiêu chuẩn chính thức: VIVO, DSpace-CRIS, OpenSearch, ISO 27001, OAuth 2.0.
- Ký hiệu, công thức, mã nguồn, tên trường dữ liệu, địa chỉ web, DOI và lệnh máy tính.
- Chữ viết tắt thông dụng hoặc đã được giải thích bằng tiếng Việt ở lần đầu: trí tuệ nhân tạo (AI), giao diện lập trình ứng dụng (API).
- Thuật ngữ chuyên ngành thực sự chưa có cách dịch ổn định. Phải viết một câu tiếng Việt giải thích khái niệm, không chỉ đặt từ tiếng Anh đứng riêng.
- Nhan đề và thông tin thư mục của tài liệu tham khảo; phải giữ đúng ngôn ngữ xuất bản.

Tên riêng không làm cho các từ mô tả xung quanh được miễn Việt hóa. Ví dụ, viết “công cụ tìm kiếm OpenSearch”, không viết “OpenSearch search engine”.

## Các từ phải Việt hóa

Bảng dưới đây là danh mục tối thiểu, không phải danh sách đóng:

| Không dùng trong lời văn | Dùng tiếng Việt |
|---|---|
| dashboard | bảng điều khiển |
| workflow | luồng công việc, quy trình |
| pipeline | chuỗi xử lý, quy trình xử lý |
| roadmap | lộ trình |
| use case | ca sử dụng, tình huống sử dụng |
| dataset | tập dữ liệu |
| metadata | siêu dữ liệu |
| full-text search | tìm kiếm toàn văn |
| enterprise search | tìm kiếm trong tổ chức |
| knowledge graph | đồ thị tri thức |
| search engine | công cụ tìm kiếm |
| repository | kho lưu trữ |
| object storage | lưu trữ đối tượng |
| graph database, graph store | cơ sở dữ liệu đồ thị, kho đồ thị |
| vector database, vector store | cơ sở dữ liệu vectơ, kho vectơ |
| data warehouse | kho dữ liệu |
| data lake | hồ dữ liệu |
| data steward | cán bộ quản trị dữ liệu |
| policy engine | bộ máy thực thi chính sách |
| event log, audit log | nhật ký sự kiện, nhật ký kiểm toán |
| access control | kiểm soát truy cập |
| single sign-on | đăng nhập một lần |
| least privilege | đặc quyền tối thiểu |
| proof of concept | thử nghiệm chứng minh tính khả thi |
| benchmark, baseline | đánh giá chuẩn, mức cơ sở hoặc phương án cơ sở |
| ranking, reranking | xếp hạng, tái xếp hạng |
| chunking | phân đoạn |
| hybrid | kết hợp, lai |
| online, offline | trực tuyến, ngoại tuyến |
| cloud | điện toán đám mây, đám mây |
| open source | nguồn mở |
| front end, back end | lớp giao diện, lớp xử lý phía máy chủ |
| server, client | máy chủ, máy khách |

Nếu lĩnh vực có thuật ngữ tiếng Việt chuẩn khác với bảng này, dùng thuật ngữ chuẩn của lĩnh vực và ghi quyết định trong `project-spec.md`.

## Quy trình rà soát

1. Lập danh mục thuật ngữ chính trước khi viết và ghi vào `project-spec.md`.
2. Ở lần sửa đầu, rà từng heading, bảng và chú thích vì đây là nơi dễ lẫn tiếng Anh nhất.
3. Tìm các từ/cụm tiếng Anh đứng riêng; thay bằng tiếng Việt hoặc xác nhận chúng thuộc ngoại lệ.
4. Kiểm tra mỗi chữ viết tắt đã được giải thích bằng tiếng Việt ở lần đầu.
5. Chạy validator. Mọi lỗi lẫn tiếng Anh phải được sửa; không được giải trình để bỏ qua lỗi.
6. Rà thủ công lần cuối vì bộ phát hiện tự động không thể nhận diện mọi thuật ngữ tiếng Anh.
