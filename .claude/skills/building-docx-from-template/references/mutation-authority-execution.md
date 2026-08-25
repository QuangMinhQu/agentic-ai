# Thực thi một policy sửa đổi đã được duyệt

## Điều kiện tiên quyết

Builder chỉ được dùng `hybrid-scaffold` hoặc `managed-manuscript` khi hội đủ tất cả các điều sau:

1. `template-policy.md` được đánh dấu `APPROVED` một cách tường minh, cho đúng danh tính và phiên
   bản template đó.
2. Hồ sơ template ghi nhận một lần diễn tập `QUALIFIED` cho mọi managed zone và mọi thao tác thuộc
   quyền policy, trên cùng phiên bản OfficeCLI.
3. `content-plan.md` ánh xạ mọi heading/nhóm nguồn và mọi phần khuyết ở nguồn vào policy, đồng thời
   phân loại mọi text tồn đọng trong managed zone là giữ lại, thay thế, xoá, hoặc sinh mới có nguồn.
4. `build-plan.md` ghi lại đường dẫn policy, việc phê duyệt, mode, và bản kiểm kê dự kiến sau khi dựng.

Nếu không, chỉ được thực thi `strict-slot`; tuyệt đối không coi một template đã có nội dung là giấy
phép ngầm để thay thế toàn bộ tài liệu.

## Mô hình quyền sở hữu

Policy giao cho mỗi cấu trúc đúng một chủ sở hữu và một hành động:

| Chủ sở hữu | Hành động được phép | Kiểm tra bắt buộc |
|---|---|---|
| Bề mặt được bảo toàn | Chỉ đọc | Bản kiểm kê/bất biến định dạng khớp với lúc tiền kiểm |
| Managed zone | Thay thế/nối thêm/điền, đúng như đã khai báo | Ranh giới phân giải được; độ phủ và thứ tự của nguồn khớp |
| Hạ tầng managed | Tái sinh hoặc xoá bỏ, đúng như đã khai báo | Bản kiểm kê/readback ở trạng thái sau khớp dự kiến |
| Media thuộc quyền nội dung | Bảo toàn, thay từ đầu vào, hoặc xoá, đúng như đã khai báo | Relationship/caption và kết quả soi bằng mắt khớp policy |
| Phần khuyết ở nguồn | Bảo toàn, xoá, hoặc sinh mới, đúng như đã khai báo | Kế hoạch nội dung dẫn chiếu policy và nguồn đã được duyệt |

`generate` không bao giờ là giấy phép bịa ra văn xuôi, hình vẽ, hay dữ liệu. Nó cần nội dung được
cung cấp và đã được duyệt, cùng một công thức đã thẩm định.

## Thực thi theo thứ tự

1. Copy/mở file đầu ra từ template đã thẩm định, rồi phân giải mọi zone và mọi anchor được bảo toàn.
2. Chụp lại bản kiểm kê liên quan tới policy: section/carrier, header/footer, field, bookmark,
   media, bảng, text tồn đọng trong managed zone, và các exemplar định dạng bắt buộc. Ghi định danh
   và trạng thái trước cho từng bề mặt, thay vì chỉ ghi một count tổng quát.
3. Chỉ cài đặt những bookmark anchor V3 đã diễn tập, khi hồ sơ yêu cầu.
4. Xoá nội dung tồn đọng khỏi các managed zone, theo đúng thứ tự từ cuối lên đầu đã dự tính. Không
   xoá section carrier hay hàng xóm được bảo toàn.
5. Chèn các nhóm nguồn và các thành phần được hỗ trợ; truy vấn lại mọi đường dẫn bị ảnh hưởng.
6. Áp dụng các công thức định dạng đã thẩm định và đọc lại kết quả.
7. Chỉ thực hiện việc tái sinh/xoá bỏ thuộc quyền policy sau khi cấu trúc thân tài liệu đã chốt: ví
   dụ tạo lại TOC, refresh hoặc tạo lại bookmark của heading, hoặc xoá media tồn đọng thuộc quyền
   nội dung.
8. Save/close, rồi chạy QA độc lập về cấu trúc, ngữ nghĩa, định dạng và thị giác. Mọi delta vai trò
   sửa chữa được đều phải vào vòng lặp sửa chữa bắt buộc, trước khi có phán quyết bàn giao.

Nếu một hành động dự kiến không thể thực hiện chính xác, hãy huỷ bản copy đầu ra và trả về `REJECT`
hoặc `UNSUPPORTED`. Không giữ lại phần nội dung template tồn đọng mâu thuẫn chỉ để né thao tác đó.

## Bằng chứng bắt buộc

Với mọi hành động thuộc quyền policy, ghi lại bản kiểm kê đầu vào, selector/công thức, bản kiểm kê
kết quả, vị trí thị giác và phép so sánh trước/sau. Với mọi bề mặt được bảo toàn, ghi lại bất biến
trước/sau; với managed text, chứng minh không còn phần tồn đọng ngoài những câu được policy xếp là
giữ lại. Tuyên bố QA cuối cùng phải nói rõ policy đã được tuân thủ đầy đủ hay chưa; một lần
`validate` chung chung là không đủ. Với các mục tiêu trong thân tài liệu được policy cho phép, hãy
ghi thẩm quyền sửa chữa và giới hạn số vòng lặp vào kế hoạch dựng; tuyệt đối không dùng quyền sở hữu
theo policy làm thẩm quyền để đổi style toàn cục một cách không giới hạn.
