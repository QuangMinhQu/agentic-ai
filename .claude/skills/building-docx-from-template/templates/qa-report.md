# Báo cáo QA

Đầu ra: `../output/document.docx`
Cập nhật lần cuối: YYYY-MM-DD

| Gate | Trạng thái | Lệnh làm bằng chứng/lượt rà soát | Kết quả và các lần sửa |
|---:|---|---|---|
| 0 Phạm vi và toàn vẹn nội dung | NOT RUN | | |
| 1 Năng lực và điều kiện tiên quyết | NOT RUN | | |
| 2 Toàn vẹn thực thi | NOT RUN | | |
| 3 Schema và issue | NOT RUN | | |
| 4 Tuân thủ policy về cấu trúc | NOT RUN | | |
| 5 Cấu trúc ngữ nghĩa | NOT RUN | | |
| 6 Readback định dạng | NOT RUN | | |
| 7 Soi bằng mắt | NOT RUN | | |
| 8 Tuyên bố bàn giao | NOT RUN | | |

## Tuyên bố bàn giao

`REJECT` | `UNSUPPORTED` | `BLOCKED — VISUAL BACKEND` | `QA VERIFIED` | `FORMALLY VERIFIED`

## Giới hạn và các phép biến đổi

## Mức tuân thủ policy

| Hành động managed | Trạng thái sau bắt buộc | Trạng thái sau quan sát được | Trạng thái |
|---|---|---|---|

## Đối chiếu inventory trước/sau

| Bề mặt | Định danh/baseline trước | Kết quả sau | Delta policy cho phép | Trạng thái |
|---|---|---|---|---|

## Độ phủ nội dung và thị giác

| Hạng mục | Bằng chứng |
|---|---|
| Heading/khối nguồn | |
| Sentinel, placeholder và text tồn đọng | |
| Tổng số trang và trang đã xem ở cỡ đọc được | |
| Ranh giới/role thành phần được phủ | |
| Khoảng trống chưa được xem | |

## Độ phủ readback định dạng

<!-- Phạm vi là nội dung của đầu ra, không phải danh sách thao tác đã làm.
     "Đã đo" phải bằng "tổng số đoạn"; chênh lệch là FAIL. -->

| Slot/managed zone | Tổng số đoạn có text | Số đoạn đã đo | Số đoạn không có định dạng tường minh | Trạng thái |
|---|---:|---:|---:|---|

## Đối chiếu song song template ↔ đầu ra

<!-- Mỗi vai trò: mở trang template và trang đầu ra CẠNH NHAU ở cỡ đọc được.
     Ba dòng đầu là bắt buộc khi nguồn có phần đầu tài liệu. -->

| Vai trò | Trang template | Trang đầu ra | Họ font | Cỡ chữ | Đậm/nghiêng | Canh lề | Chữ hoa | Trạng thái |
|---|---|---|---|---|---|---|---|---|
| Title | | | | | | | | |
| Tác giả | | | | | | | | |
| Đơn vị công tác | | | | | | | | |

## Đối chiếu manifest component

| Source ID/component | Native/composite output | Placement/readback | Cleanup marker/syntax | Trang đã xem | Trạng thái |
|---|---|---|---|---|---|

## Delta độ trung thực và vòng lặp sửa chữa

Sổ ghi: `fidelity-delta.md`

| Vai trò/vấn đề | Delta ban đầu | Các vòng sửa chữa | Trạng thái có kiểu/thị giác cuối cùng | Kết quả |
|---|---|---:|---|---|

## Dữ kiện của đầu ra

- Số trang/section:
- Trạng thái xem bằng mắt:
- Template gốc không đổi: có | không
- Nội dung gốc không đổi: có | không
