# Thiết kế slot và anchor

Chọn anchor theo đúng thứ tự sau:

1. một bookmark có sẵn, tên là duy nhất;
2. một `paraId` ổn định do OfficeCLI trả về;
3. một chữ ký vai trò/text duy nhất và đã kiểm chứng;
4. một bookmark thêm mới trên bản diễn tập, đặt trong namespace V3;
5. một chỉ số đếm theo vị trí, và chỉ trong đúng một batch chưa có thao tác sửa đổi cấu trúc nào
   trước đó.

Ghi lại cả hai ranh giới, section mà nó thuộc về, các phần tử được bảo toàn ở xung quanh, và lý do
anchor đó là duy nhất. Phân giải lại anchor trên bản copy đầu ra trước khi xoá hoặc chèn. Xoá một
dải thay thế được thì xoá từ cuối ngược lên. Sau bất kỳ batch cấu trúc nào, truy vấn lại trước khi
dùng các đường dẫn mới. Một chữ ký bị trùng hoặc biến mất là điều kiện dừng, không bao giờ là lời
mời chọn đại kết quả đầu tiên.

`replace` chỉ xoá đúng vùng sửa được đã được xác lập. `append-before` và `append-after` bảo toàn cả
hai anchor. `fill-placeholder` chỉ hợp lệ nếu việc thay thế placeholder đó đã được diễn tập.

Với `hybrid-scaffold` hoặc `managed-manuscript`, một managed zone là một slot lớn hơn nhưng có cùng
yêu cầu về anchor. Ghi quyền sở hữu của nó tách bạch khỏi các cấu trúc bảo toàn nằm kề bên, rồi
kiểm chứng từng thao tác lên field, bookmark, caption, bảng và media mà policy nhận quyền sở hữu.
Một ranh giới body không được cắt qua một section carrier, trừ khi policy bảo toàn carrier đó một
cách tường minh và phần diễn tập chứng minh được thao tác không làm hỏng nó.
