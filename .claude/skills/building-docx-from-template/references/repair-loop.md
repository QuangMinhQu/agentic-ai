# Vòng lặp sửa chữa độ trung thực bắt buộc

## Khi nào nó chạy

Sau mỗi lần dựng cấu trúc, hãy đối chiếu từng vai trò vừa tạo với exemplar tương ứng trong hồ sơ.
Nếu định dạng hoặc kết quả thị giác khác biệt, và hồ sơ đánh dấu vai trò đó là `REPAIRABLE`, hãy vào
trạng thái `REPAIRING`; không trả về `REJECT` chỉ vì bản đầu ra đầu tiên trông sai.

Vòng lặp này là bắt buộc với các sai lệch nằm bên trong một managed zone đã được duyệt, hoặc một
strict slot. Nó không cho phép thay đổi các bề mặt được bảo toàn, các style dùng chung toàn cục, hay
nội dung nguồn chưa được định nghĩa.

## Sổ ghi delta

Tạo `fidelity-delta.md` trước lần sửa đầu tiên, và cập nhật nó sau mỗi vòng lặp.

| Vai trò/mục tiêu | Exemplar template và chuẩn có kiểu | Readback/quan sát thị giác của đầu ra | Delta và lý do | Sửa chữa có phạm vi | Vòng | Kết quả |
|---|---|---|---|---|---:|---|

Đối chiếu các property liên quan, không đối chiếu tên style: các slot font, cỡ chữ, màu, độ đậm,
nhấn mạnh, canh lề, giãn cách, quy tắc dòng, thụt lề, thiết lập keep/widow, hình học
numbering/danh sách, và kích thước/định dạng của bảng hoặc cell. Ghi selector, số mục tiêu và giá
trị exemplar/đầu ra cho mỗi property đã đánh giá; một kết luận `MATCHED` không có readback mới sau
lần sửa là không hợp lệ. Dẫn bằng chứng thị giác cho việc xuống dòng, cắt xén, phân cấp, giãn cách
và phân trang.

## Chu trình sửa chữa

1. Truy vấn lại các ID mục tiêu ở đầu ra, và chứng minh mọi mục tiêu đều nằm trong zone được cho phép.
2. Đối chiếu readback của mục tiêu và mẫu đã render với exemplar template đã ghi.
3. Phân loại nguyên nhân gốc: sai vai trò khi nhập, manifest/anchor sai, component native thiếu
   placement hoặc cleanup, parser/payload không tương thích, thiếu property có kiểu, thừa kế style
   dùng chung không an toàn, hình học danh sách/bảng, vấn đề vị trí/phân trang, hoặc vấn đề
   render/môi trường.
4. Bổ sung vào `build-plan.md` đúng một giả thuyết có giới hạn cùng kết quả readback dự kiến sau đó.
   Tuyệt đối không phát ra một lệnh định dạng hàng loạt ngoài kế hoạch.
5. Chỉ áp dụng công thức có kiểu đã đo lên đúng các mục tiêu đầu ra đã xác định, rồi save và truy vấn lại.
6. Chạy lại phần tuân thủ policy về cấu trúc, đối chiếu inventory bị ảnh hưởng, các phép kiểm ngữ
   nghĩa/định dạng bị ảnh hưởng, và phần xem bằng mắt với các trang rủi ro được chỉ rõ.
7. Chỉ giữ lại thay đổi nếu nó làm giảm delta đã ghi mà không làm hỏng một bất biến được bảo toàn;
   nếu không, huỷ bản copy đầu ra hoặc rollback batch nguyên khối đó, và ghi lại kết quả.

Mặc định dùng tối đa ba vòng lặp dựa trên bằng chứng, cho mỗi vai trò hoặc mỗi lớp vấn đề. Một policy
có thể đặt giới hạn tường minh nhỏ hơn hoặc lớn hơn. Lặp lại đúng một lệnh đã thất bại không tính là
một vòng lặp mới.

## Điều kiện kết thúc

Chỉ được bàn giao ở mức `REJECT` sau khi sổ ghi chứng minh được một trong các điều sau:

- không tồn tại phạm vi mục tiêu nào được policy cho phép;
- không tồn tại công thức ghi/readback OfficeCLI nào đã được đo;
- mọi ứng viên sửa chữa có giới hạn đều làm hỏng một bất biến được bảo vệ;
- đã dùng hết số vòng lặp sửa chữa khác biệt được phép mà vẫn không có delta nào được chấp nhận.

Cột `Vòng` bằng `0` không chứng minh được điều nào trong bốn điều trên. Một vai trò `REPAIRABLE` có
phạm vi mục tiêu và có công thức đã đo, mà sổ ghi ghi 0 vòng, thì lần chạy vẫn đang ở `REPAIRING`:
phải thử ít nhất một vòng có phạm vi và ghi lại kết quả thật của nó trước khi được nói tới `REJECT`.
"Chưa đủ bằng chứng để sửa an toàn" không phải một điều kiện kết thúc — nếu hồ sơ đã ghi exemplar và
công thức cho vai trò đó thì bằng chứng đã có sẵn; nếu hồ sơ chưa ghi, thì lỗi nằm ở bước lập hồ sơ
và phải quay lại đó, không phải dừng ở đây.

Trước hết hãy thử `officecli view <output.docx> screenshot --grid auto --out <path> --json`; một
lệnh `render` chung chung không tồn tại thì không phải là một phép kiểm tra backend thị giác. Nếu
chính thao tác screenshot không khả dụng, đánh dấu lần chạy đó là `BLOCKED — VISUAL BACKEND`, và giữ
lại file đầu ra cùng sổ ghi cho một môi trường xem bằng mắt được cho phép. Vẫn tiếp tục các lần sửa
có kiểu/readback không cần tới pixel, nhưng tuyệt đối không tuyên bố `PASS` thị giác hay
`UNSUPPORTED` chỉ vì một sandbox thiếu trình duyệt.

## Ví dụ: một H2 bị lệch

Nếu H2 nhập từ Markdown đang là màu đen, 14pt, hoặc sai font, trong khi H2 của template là màu xanh,
13pt, đậm, và có giãn cách đã đo, thì hãy chọn riêng các ID đoạn H2 đã nhập nằm trong managed zone.
Áp dụng công thức H2 có kiểu đã đo, đọc lại chính các ID đó, và soi bản render mẫu của chúng. Không
được sửa style `Normal` dùng chung, hay một style heading áp cho toàn template, nếu điều đó có thể
ảnh hưởng tới trang bìa hoặc tới phần TOC được bảo toàn.
