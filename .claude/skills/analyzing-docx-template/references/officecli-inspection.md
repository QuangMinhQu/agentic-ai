# Khảo sát bằng OfficeCLI

Chạy `officecli help docx`, rồi tra help cho đúng những element mà template thật sự dùng. Ghi phiên
bản OfficeCLI cùng với hồ sơ. Không dùng lại tuyên bố về năng lực lấy từ một phiên bản cũ.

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
tại. Truy vấn từng element cụ thể trước khi dùng `dump`; chỉ dùng `raw` cho một cuộc điều tra có
giới hạn và có ghi chép.

## Những gì phải ghi lại

- Số đếm cấu trúc, cùng các đường dẫn ổn định và giá trị `paraId`.
- Hình học section, kiểu ngắt, cách đánh số trang, và đường dẫn tham chiếu header/footer.
- Bản kiểm kê field/TOC/bookmark và media.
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
