# Khảo sát bằng OfficeCLI

Chạy `officecli help docx`, rồi tra help cho đúng những element mà template, yêu cầu hoặc lần dựng
dự kiến thật sự dùng. Ghi phiên bản OfficeCLI cùng với hồ sơ. Không dùng lại tuyên bố về năng lực
lấy từ một phiên bản cũ.

## Đối chiếu inventory thành phần với năng lực

Trước khi đưa ra support matrix, lập hai danh sách: thành phần đang có trong template (kể cả media,
field và phần tử native không hiện trong text) và thành phần có trong nội dung/yêu cầu dự kiến. Hợp
hai danh sách là phạm vi năng lực cần kiểm. Với từng thành phần sẽ được tạo, sửa, xoá, tái sinh hay
đọc lại, ghi lệnh `officecli help docx <element>` cùng operation/property/enum liên quan, sau đó
diễn tập đường ghi native tối thiểu và đường readback của chính nó trên bản copy.

Với component có vị trí trong paragraph, relationship, caption, marker nguồn hoặc nhiều node DOCX,
diễn tập toàn bộ adapter: nhận diện payload, anchor/sentinel duy nhất, write, query/readback, render
và cleanup. Một `add` thành công ở cuối body không thẩm định được việc đặt footnote giữa text, ảnh
kèm caption, equation cạnh đoạn dẫn, hay field dẫn tới bookmark.

Giới hạn của `add --type markdown` chỉ là giới hạn importer. Nó không thay thế việc tra help hoặc
diễn tập `paragraph`, `table`, `picture`, `equation`, `field` hay element native khác. Một kết luận
`UNSUPPORTED` phải nêu lệnh help, phép thử ghi/readback và lý do cụ thể đã thất bại; không được dựa
trên suy diễn từ một importer khác.

## Kiểm kê tối thiểu

```bash
officecli view template.docx outline
officecli view template.docx stats --json
officecli query template.docx section --json
officecli query template.docx paragraph --json
officecli query template.docx table --json
officecli query template.docx field --json
officecli query template.docx bookmark --json
```

Chỉ khảo sát hình ảnh, header, footer, phương trình và các thành phần khác khi chúng thật sự tồn
tại hoặc sẽ được tạo/sửa theo yêu cầu. Truy vấn từng element cụ thể trước khi dùng `dump`; chỉ dùng
`raw` cho một cuộc điều tra có giới hạn và có ghi chép. Stats/outline chỉ là chỉ báo: mọi thành
phần bảo toàn hoặc managed cần có query/get nhận diện được để làm inventory trước/sau.

## Những gì phải ghi lại

- Số đếm cấu trúc, cùng các đường dẫn ổn định và giá trị `paraId`.
- Hình học section, kiểu ngắt, cách đánh số trang, và đường dẫn tham chiếu header/footer.
- Bản kiểm kê field/TOC/bookmark và media.
- Bản đối chiếu inventory thành phần: nguồn/template, help đã tra, phép diễn tập ghi/readback,
  placement/cleanup và trạng thái support. Với media, ghi cả số lượng lẫn đường dẫn/relationship
  hoặc định danh OfficeCLI đọc lại được; một lời tuyên bố `preserve` không phải bằng chứng.
- Chính xác kết quả `get` readback cho từng exemplar ứng viên, cùng các run/cell đại diện của nó.
- Lệnh render, đường dẫn, và những trang đã thật sự được xem.

## Render để xem bằng mắt

Dùng thao tác screenshot, không đoán ra một lệnh `render`:

```bash
officecli view template.docx screenshot --grid auto --out work/template-contact.png --json
```

Chạy `officecli view --help` hoặc help của screenshot để biết các tuỳ chọn trang/lưới trước khi
thay đổi chúng. Nếu thao tác trả về `no_screenshot_backend` hoặc một lỗi trình duyệt tương đương,
hãy ghi chính xác lệnh và lỗi đó dưới dạng `BLOCKED — VISUAL BACKEND`; chỉ khi đó mới chuyển
artifact đã lưu sang một môi trường xem bằng mắt được cho phép. Một lệnh `officecli render` không
tồn tại không phải là bằng chứng về năng lực render.

OfficeCLI 1.0.144 cung cấp `open`, `save`, `close`, `batch`, `view`, `get`, `query`, `add`, `set`,
`remove`, `move`, `validate`, `raw`, và `raw-set`. Nó hỗ trợ readback có kiểu cho section, bao gồm
hình học, cách đánh số trang, và tham chiếu header/footer. Những dữ kiện này không chứng minh được
hành vi nhân bản, phạm vi của bookmark, hay bất kỳ property nào chưa được truy vấn; hãy diễn tập
riêng cho từng thứ đó.
