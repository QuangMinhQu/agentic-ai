# Kế hoạch nội dung

Nội dung: `inputs/content.md`
Cập nhật lần cuối: 2026-08-25

## Dàn ý nội dung

1. `CƠ SỞ LÝ THUYẾT`
   - Tầm quan trọng dữ liệu ảnh huấn luyện trong thị giác máy tính
   - Các thách thức phổ biến liên quan đến dữ liệu
   - Các lĩnh vực ứng dụng chính
   - Các phương pháp sinh dữ liệu ảnh truyền thống
     - Thu thập dữ liệu ảnh thủ công
     - Tăng cường dữ liệu ảnh
2. `ỨNG DỤNG VÀ ĐỊNH HƯỚNG PHÁT TRIỂN AI`
   - Tối ưu hóa hiệu năng và trí tuệ nhân tạo trên thiết bị biên
   - Retrieval-Augmented Generation, quản lý tri thức và trách nhiệm AI
3. `TÀI LIỆU THAM KHẢO`

## Sổ ánh xạ heading và thành phần nguồn

| Thứ tự nguồn | Heading/thành phần | Biểu diễn đầu ra duy nhất | Nhóm/ngoại lệ | Bằng chứng support |
|---:|---|---|---|---|
| 1–11 | 11 heading Markdown | Nhập đúng một lần vào `main-manuscript` hoặc `references-source` | heading groups | paragraph/heading support |
| xuyên suốt | paragraphs | Nhập nguyên văn | body | paragraph support |
| xuyên suốt | pipe tables | Nhập bảng chữ nhật | table exception | table support |
| xuyên suốt | `$$...$$` | Native display equation, không để marker LaTeX hiển thị | equation exception | equation support |

## Các nhóm ngữ nghĩa

| Nhóm | Ranh giới/thứ tự | Chính sách vai trò mặc định | Nhóm con | Căn cứ rà soát |
|---|---|---|---|---|
| Thân bản thảo | từ H1 đầu đến trước H1 TÀI LIỆU THAM KHẢO | H1/H2/H3/body/list/table/equation | hai H1 lớn và các mục con | heading tree nguồn |
| Tài liệu tham khảo | H1 cuối đến hết file | heading/body/list | không có mục con trong phần đã khảo sát | source heading |

## Ánh xạ nhóm vào vị trí đặt

| Nhóm | Slot/managed zone mục tiêu chính | Section vật lý | Hành động của policy | Lý do |
|---|---|---:|---|---|
| Thân bản thảo | `main-manuscript` | 2 | replace | zone đã thẩm định |
| Tài liệu tham khảo | `references-source` | 2 | replace | source có heading cuối |

## Chính sách vai trò mặc định

| Nhóm | Heading | Body | Danh sách | Bảng | Tài liệu tham khảo |
|---|---|---|---|---|---|
| Thân bản thảo | exemplar H1/H2/H3 | exemplar body | list native/importer đã khảo sát | bảng chữ nhật | không áp dụng |
| Tài liệu tham khảo | H1 cuối | body/list | list nếu có | không có | giữ nguyên văn |

## Các ngoại lệ

| Ranh giới nội dung | Vai trò/thành phần | Slot/exemplar | Căn cứ đặt nội dung/rà soát |
|---|---|---|---|
| mỗi `$$...$$` | equation display | native equation exemplar | help equation + query |
| mỗi pipe table | table | tbl[2] rectangle | query table/cells |

## Thành phần không được hỗ trợ

| Ranh giới nội dung | Thành phần | Lý do | Cần người dùng quyết định |
|---|---|---|---|
| ảnh nguồn | picture mới | Không có ảnh trong input | Không; không sinh mới |

## Phần khuyết ở nguồn được policy xử lý

| Thành phần template không có ở nguồn | Quyết định của policy | Nguồn đã duyệt nếu sinh mới | Vị trí đặt/phép kiểm |
|---|---|---|---|
| GIỚI THIỆU/KẾT LUẬN placeholder | remove trong managed zone | none | query text/outline |
| media mẫu | preserve | template-owned | query picture |
| TOC/field | preserve, không refresh | template-owned | query field + outline |

## Các phép biến đổi đã được duyệt

| Nguồn | Trước | Sau | Thẩm quyền cho phép |
|---|---|---|---|
| Markdown heading | Markdown `#`/`##`/`###` | Word heading role tương ứng | policy managed zone |
| Markdown `$$...$$` | LaTeX display | native equation display | policy, native support |
| Markdown pipe table | pipe syntax | rectangular Word table | policy, table support |

## Kiểm tra độ phủ

Mọi heading nguồn được liệt kê trong dàn ý và ánh xạ đúng một lần. Mọi paragraph thuộc nhóm cha của heading. Mọi bảng và công thức là ngoại lệ có tên. Không có orphan được phép rơi xuống body mặc định.
