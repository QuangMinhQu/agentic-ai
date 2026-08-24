# Mô hình template

## Section vật lý

Một section của Word là một vùng bố cục, được mang bởi `sectPr` hoặc bởi một đoạn ngắt section. Lập
hồ sơ cho nó gồm: chỉ số, kiểu carrier/ngắt, hình học trang, số cột, cách đánh số trang, các tham
chiếu header/footer, và một diễn giải ngữ nghĩa thận trọng như `cover`, `main`, hay
`appendix-landscape`. Tuyệt đối không suy ra section từ độ sâu của heading.

## Slot ngữ nghĩa

Một slot là một vùng sửa được, có ranh giới, nằm trong một section vật lý. Nó có ID ngữ nghĩa,
anchor đầu và cuối, mode (`replace`, `append-before`, `append-after`, `fill-placeholder`), các loại
thành phần được hỗ trợ, exemplar mặc định và exemplar ngoại lệ, các hàng xóm được bảo toàn, và kết
quả diễn tập. Một section có thể chứa nhiều slot; một nhóm chỉ được trải qua nhiều section khi từng
vị trí đặt nội dung đều được nêu tường minh.

## Thẩm quyền sửa đổi

Thẩm quyền tuyên bố template thuộc loại `strict-slot`, `hybrid-scaffold`, hay `managed-manuscript`.
Nó gán mọi bề mặt vào một trong hai quyền sở hữu — `preserved` hoặc `managed` — và nêu rõ hành động
được phép sau khi dựng. Thẩm quyền được định nghĩa trong
[tài liệu thẩm quyền sửa đổi](mutation-authority.md), không được suy ra từ việc template có sẵn
nội dung cũ.

## Vùng bảo toàn

Mặc định bảo toàn: header/footer, section carrier, field/TOC, bookmark, numbering, theme, media,
hoạ tiết trang bìa, text pháp lý, vùng biểu mẫu/chữ ký, và mọi nội dung chưa được phân loại nằm
ngoài một slot. Mỗi vùng bảo toàn cần một anchor và một phép kiểm tra sau khi dựng. Một vùng managed
cần đúng những bằng chứng đó, cộng thêm một kết cục thay thế/tái sinh/xoá bỏ đã được nêu rõ.

## Exemplar

Một exemplar là một phần tử có thật, được chọn theo vai trò ngữ nghĩa. Chỉ dùng công thức nhân bản
khi các phần tử con của nó an toàn để nhân bản; nếu không, hãy đo các property đã gõ của nó bằng
readback độc lập. Tên style là bằng chứng hỗ trợ, tự nó không bao giờ đủ.

## Kết quả hỗ trợ

`SUPPORTED` cần có slot, exemplar, đường ghi/readback, và diễn tập. `SUPPORTED WITH REVIEW` cần một
lượt rà soát ngoại lệ cụ thể về thị giác hoặc ngữ nghĩa. `UNSUPPORTED` nghĩa là thiếu một trong
những thứ trên.
