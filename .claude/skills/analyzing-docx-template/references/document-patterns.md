# Mẫu hình tài liệu

Mẫu hình chỉ để định hướng việc khảo sát; chúng không bao giờ tự động phân loại nội dung.

| Mẫu hình | Slot thường gặp | Cần bảo toàn cẩn thận |
|---|---|---|
| Paper học thuật | title/tác giả, abstract, thân bài, tài liệu tham khảo | TOC, header, section carrier |
| Bìa kèm báo cáo | các field trên bìa, thân bài, tham khảo/phụ lục | bố cục bìa, việc đánh số trang lại từ đầu |
| Luận văn | phần đầu tài liệu, các chương, tham khảo, phụ lục | TOC, header khác nhau cho trang đầu/trang chẵn, section nằm ngang |
| Biểu mẫu/chữ ký | chỉ các field điền có tên | control, chữ ký, text pháp lý, chế độ bảo vệ |
| Phụ lục nằm ngang | thân bài, bảng phụ lục | điểm ngắt đổi hướng trang và carrier của nó |

Xác nhận cách diễn giải bằng outline/text, bằng readback của section vật lý, và bằng các trang đã
render. Heading được TOC cache lại, running header, và text trang trí đều không phải heading của
bản thảo. Nếu slot mong muốn cắt vào một vùng field/biểu mẫu/chữ ký không tách rời được, hoặc cắt
vào một section carrier, hãy báo `UNSUPPORTED` thay vì dựng lại template.
