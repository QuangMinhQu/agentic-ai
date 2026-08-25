# Hỗ trợ thành phần

Đây là bảng routing, không phải danh sách capability đóng. Với mỗi biến thể có trong source/template,
đọc [adapter thành phần native](component-adapters.md), tra help hiện hành và điền manifest trước
khi kết luận support. Một element OfficeCLI có `add` vẫn là `UNSUPPORTED` nếu không chứng minh được
placement, readback, cleanup hay format theo template.

| Thành phần | Quy tắc hỗ trợ |
|---|---|
| Title, tác giả, abstract, từ khoá, caption, tài liệu tham khảo | Phải có quyết định ngữ nghĩa tường minh và exemplar cho vai trò; tuyệt đối không suy ra theo số đông hay theo body. |
| Heading | Bảo toàn cả ngữ nghĩa outline thật lẫn hình thức hiển thị. |
| Danh sách | Đòi hỏi đường list/numbering đã diễn tập cùng exemplar, hoặc một công thức tường minh; tuyệt đối không làm phẳng về body. |
| Bảng chữ nhật | Đòi hỏi exemplar phù hợp, kiểm tra hình dạng, readback header/cell, caption khi policy/nội dung yêu cầu, và xem lại bản render. |
| Bảng gộp ô hoặc không chữ nhật | Không hỗ trợ, cho tới khi có một lần diễn tập riêng cho nó. |
| Ảnh kèm caption | Là component ghép: asset + `picture` native + caption paragraph theo exemplar, và `SEQ` field nếu cần numbering. `table.caption` chỉ là metadata accessibility. Kiểm asset provenance, `relId`, hình học, thứ tự ảnh–caption và render. |
| Footnote/endnote | Đòi hỏi adapter reference–note: marker nguồn, paragraph/index đã diễn tập, text note/readback, thứ tự reference và render chân/cuối trang. |
| Phương trình display | Đọc [adapter phương trình](equation-adapter.md). Đòi hỏi manifest block–anchor–`oMathPara`, parser/readback/cleanup; agent được phép tự viết lệnh `equation` native trên staging. |
| Phương trình inline | Không hỗ trợ mặc định: `mode=inline` không chứng minh placement giữa run. Chỉ hỗ trợ sau recipe tách/ghép run đã diễn tập theo đúng template. |
| Hyperlink/comment | Đòi hỏi anchor/range, target/author và readback relationship đã diễn tập; không suy từ text hiển thị. |
| Chart/shape/textbox/diagram | Đòi hỏi rehearsal đúng loại, anchor/kích thước/render và giới hạn chỉnh sửa đã biết; không gom các drawing thành một capability. |
| Code/trích dẫn khối | Đòi hỏi một mẫu template đã thẩm định; không có phương án lùi về body chung chung. |
| Field/TOC/bookmark | Mặc định bảo toàn; chỉ refresh khi có môi trường đã được chứng minh; bookmark điểm không chứng minh được là bookmark dải cũng được hỗ trợ. |

Với mọi thành phần đặc biệt, hãy ghi vào kế hoạch và báo cáo: manifest nguồn, vị trí đặt,
exemplar/công thức, help và diễn tập native mà nó dựa vào, transaction/rollback, readback độc lập,
cleanup marker và kết quả xem bằng mắt. `SUPPORTED WITH REVIEW` là phù hợp khi một đường có kiểu
chạy được, nhưng kết quả ngữ nghĩa hoặc thị giác của nó vẫn là ngoại lệ.
