# Kế hoạch dựng

Trạng thái: PLANNED | EXECUTING | EXECUTED | REJECTED
Cập nhật lần cuối: YYYY-MM-DD

## Đầu vào và đầu ra

- Template:
- Hồ sơ template:
- Policy template/phê duyệt:
- Mode thẩm quyền:
- Kế hoạch nội dung:
- Bản copy đầu ra:

## Điều kiện tiên quyết

## Các bất biến được bảo toàn

## Inventory trước/sau bắt buộc

| Bề mặt policy sở hữu | Định danh/baseline trước | Trạng thái sau dự kiến | Query/so sánh độc lập |
|---|---|---|---|

## Transaction component

| Pha/adapter | Copy staging hoặc batch | Component/marker bị ảnh hưởng | Điều kiện commit/promote | Rollback/copy sạch |
|---|---|---|---|---|

## Quyền sở hữu managed và trạng thái dự kiến sau khi dựng

| Zone/cấu trúc | Hành động của policy | Kiểm kê trước | Trạng thái dự kiến sau khi dựng | Điểm kiểm tra bằng chứng |
|---|---|---|---|---|

## Thẩm quyền sửa chữa độ trung thực

- Policy cho phép sửa định dạng vai trò có phạm vi: có | không
- Số vòng lặp sửa chữa khác biệt tối đa cho mỗi vai trò/lớp vấn đề: 3
- Môi trường xem bằng mắt và đường bàn giao:

| Vai trò/lớp vấn đề | Exemplar template | Phạm vi mục tiêu đầu ra được phép | Kết quả có kiểu/thị giác dự kiến |
|---|---|---|---|

## Anchor

| Slot | Anchor | Phép kiểm phân giải | Có hiệu lực tới |
|---|---|---|---|

## Các pha sửa đổi theo thứ tự

| Pha | Ý định | Selector ổn định | Truy vấn lại sau đó? | Readback dự kiến |
|---:|---|---|---|---|

## Các batch OfficeCLI

<!-- Nhúng từng batch nguyên khối dưới dạng JSON trong code fence, hoặc mô tả chính xác thao tác MCP. Không dùng || true. Với native component, chỉ rõ source ID, anchor/sentinel, command, query/readback và cleanup sau commit. -->

## Quy tắc rollback/thử lại

<!-- Huỷ bản copy đầu ra khi một lần diễn tập hoặc một batch thất bại; sửa kế hoạch này trước khi thử lại. -->

## Các vòng lặp sửa chữa

<!-- Liên kết mỗi vòng lặp với fidelity-delta.md, với giả thuyết có giới hạn của nó, readback, kết quả thị giác, và phần rollback nếu có. -->

## Kết quả thực thi

<!-- Chỉ điền sau khi đã thực thi. -->
