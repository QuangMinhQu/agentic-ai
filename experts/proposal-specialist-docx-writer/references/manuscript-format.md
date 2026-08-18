# Quy ước `manuscript.md`

Renderer hỗ trợ một tập Markdown có chủ đích để tạo Word ổn định.

## Cấu trúc tối thiểu

```markdown
# MỞ ĐẦU

Nội dung mở đầu...

# TÊN CHƯƠNG THỨ NHẤT

## TÊN MỤC CẤP HAI

### Tên mục cấp ba

Nội dung...

# KẾT LUẬN

Nội dung kết luận...

# TÀI LIỆU THAM KHẢO

1. Tài liệu thứ nhất...
2. Tài liệu thứ hai...
```

Không viết `CHƯƠNG 1`, `1.1`, `1.1.1` trong heading. Styles và numbering của DOCX mẫu tự sinh số. Các heading đặc biệt `MỞ ĐẦU`, `KẾT LUẬN`, `KIẾN NGHỊ`, `TÀI LIỆU THAM KHẢO`, `PHỤ LỤC` được renderer loại khỏi đánh số chương.

## Nội dung hỗ trợ

- Đoạn văn: các dòng liên tiếp, phân cách đoạn bằng dòng trống.
- Nhấn mạnh: `**đậm**`, `*nghiêng*`, `` `mã/thuật ngữ` ``.
- Danh sách không thứ tự: dòng bắt đầu bằng `- ` hoặc `* `.
- Danh sách thứ tự: dòng bắt đầu bằng `1. `, `2. `...
- Ngắt trang chủ động: `<!-- PAGE BREAK -->`.
- Bảng GFM: bắt buộc có dòng `Bảng: <chú thích>` ngay trước hàng tiêu đề; tiếp theo là hàng phân cách `|---|` và các hàng dữ liệu.
- Ảnh: `![Chú thích hình](duong-dan/anh.png)`; đường dẫn tương đối tính từ `manuscript.md`.
- Ảnh phải chứa đầy đủ nội dung ngay trong tệp nguồn, giữ khoảng trắng an toàn tối thiểu 3% ở bốn mép và không để chữ, đường hoặc mũi tên chạm khung vẽ. Phải mở kiểm tra PNG/JPEG nguồn trước khi dựng DOCX.

Ví dụ bảng:

```markdown
Bảng: So sánh hai mô hình theo tiêu chí kỹ thuật

| Tiêu chí | Mô hình A | Mô hình B |
|---|---|---|
| Khả năng mở rộng | Cao | Trung bình |
```

Ví dụ hình:

```markdown
![Kiến trúc tổng thể của mô hình đề xuất. Nguồn: nhóm tác giả xây dựng](figures/kien-truc.png)
```

Renderer tự chèn nhãn `Hình`, trường đánh số Word và đưa caption vào danh mục hình. Không ghi `Hình 1.1` trong alt text.
Renderer giữ nguyên tỷ lệ, tự co hình theo vùng in hẹp nhất của các section và dành chỗ cho chú thích; không kéo giãn hoặc cắt hình để lấp đầy khung.

## Giới hạn có chủ đích

- Không hỗ trợ HTML nhúng, công thức LaTeX, footnote Markdown hoặc bảng lồng nhau.
- Không dùng liên kết ảnh từ Internet; tải và kiểm chứng ảnh vào thư mục dự án trước.
- Mermaid không được Word render trực tiếp; phải xuất thành PNG/JPEG rồi mới chèn.
- URL và trích dẫn được giữ dưới dạng văn bản; renderer không tự tạo bibliography từ CSL/BibTeX.
