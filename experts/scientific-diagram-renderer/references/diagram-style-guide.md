# Scientific Diagram Style Guide

## Mục tiêu

Tạo sơ đồ khoa học rõ ràng, tiết chế và ổn định khi chèn vào DOCX/PDF.

## Quy tắc nhanh

1. Không đặt tiêu đề hình hoặc dòng nguồn trong bitmap.
2. Một sơ đồ chỉ có một hướng đọc chính.
3. Mỗi node tối đa 3–4 dòng.
4. Không dùng font dưới 9 pt ở kích thước chèn thực tế.
5. Mỗi edge phải có nguồn, đích và ngữ nghĩa.
6. Flowchart dùng Graphviz `dot` + `splines=ortho`.
7. Dùng port `s/n` hoặc `e/w` cho cạnh quan trọng.
8. Vòng phản hồi dùng nét đứt và màu đỏ sẫm.
9. Giữ SVG làm master, PNG 300 DPI để chèn DOCX.
10. Mỗi hình có manifest và QA.

## Kích thước mục tiêu

- Trang dọc: rộng 14,5–15,5 cm.
- Trang ngang: rộng 22–24 cm.
- PNG: chiều dài lớn nhất tối thiểu 1600 px, khuyến nghị 2400 px.
- Lề trắng trong hình: vừa đủ, không dư thừa.

## Palette

| Vai trò | Màu |
|---|---|
| Chính | `#DCEAF7` |
| Nhóm phụ | `#E5F1DD` |
| Điểm nhấn | `#FFF0CC` |
| Trung tính | `#EEF1F4` |
| Phản hồi/cảnh báo | `#C62828` |
| Chữ | `#1F2933` |
| Cạnh | `#4A4A4A` |

## Anti-patterns

- Tự đặt tọa độ rectangle và arrow bằng matplotlib.
- Mũi tên không chạm node.
- Dòng nguồn nằm trong ảnh.
- Tiêu đề dài chiếm phần lớn ảnh.
- Box chứa cả đoạn văn.
- Màu sắc không có ý nghĩa.
- Edge chéo qua node.
- Trộn hướng top-down và left-right.
- Vòng phản hồi không có nhãn.
