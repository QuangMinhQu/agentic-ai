# Hồ sơ bằng chứng mã nguồn sản phẩm

## Mục đích

Dùng mã nguồn làm bối cảnh nội bộ để nhận diện thuật ngữ, nhóm chức năng và ràng buộc tích hợp, không biến chuyên đề nghiên cứu thành tài liệu mô tả sản phẩm. Thuyết minh vẫn là nguồn chuẩn cho yêu cầu; Báo cáo khảo sát là nguồn chuẩn cho đặc thù đơn vị. Chỉ dùng mã nguồn để kiểm toán trạng thái triển khai khi người dùng yêu cầu rõ.

## Chế độ sử dụng

### `context-only` - mặc định

- Ghi công nghệ, mô hình tổ chức ứng dụng, nhóm chức năng và loại tích hợp vào `source-evidence.md` nội bộ.
- Dùng kết quả để chọn thuật ngữ và tránh đề xuất xa rời nền tảng hiện có.
- Không đưa công nghệ, cấu hình, locator, đường dẫn tệp, URL/điểm cuối, tên lớp/hàm hoặc trạng thái mã nguồn vào DOCX theo mặc định.
- Không dùng mã nguồn làm cột trong bảng truy vết mô hình tới phân hệ; bảng đó phải dựa trên phân hệ cam kết trong thuyết minh.

### `implementation-audit` - theo yêu cầu rõ của người dùng

- Được lập `source-module-map.md`, phân loại trạng thái và dùng locator đã làm sạch.
- Phần kiểm toán phải tách khỏi phần mô hình/kiến trúc; không trộn đường dẫn mã vào bảng truy vết học thuật.
- Chỉ công bố locator trong DOCX nếu người dùng yêu cầu báo cáo kiểm toán mã nguồn.

## Đường cơ sở theo từng dự án

Không lưu công nghệ, đường dẫn hoặc ánh xạ mô-đun của một dự án cụ thể trong skill. Mỗi lần chạy phải kiểm kê lại phạm vi người dùng cung cấp và ghi kết quả vào `source-evidence.md` của chính dự án đó.

## Thứ tự bằng chứng

1. Mã thực thi và luồng gọi/nhận kết quả.
2. Cấu hình và hợp đồng giao tiếp đã làm sạch bí mật.
3. Tuyến, mô-đun, lớp và mô hình dữ liệu phía giao diện.
4. Kiểm thử tự động/kết quả chạy nếu có.
5. Bình luận, tên tệp và mã không được gọi chỉ là dấu hiệu, không phải bằng chứng hoàn thành.

## Trạng thái bằng chứng dùng trong hồ sơ nội bộ hoặc chế độ kiểm toán

| Trạng thái | Khi được dùng | Cách diễn đạt trong báo cáo kiểm toán |
|---|---|---|
| `giao diện đã có` | Có tuyến/thành phần và luồng xử lý giao diện | “Mã giao diện thể hiện...” |
| `đã thấy điểm tích hợp` | Có dịch vụ/lời gọi và xử lý phản hồi | “Mã giao diện có điểm tích hợp tới...” |
| `chỉ khai báo/bình luận` | Chỉ có tên, cấu hình hoặc bình luận | “Có dấu hiệu/khai báo, chưa xác minh thực thi” |
| `không tìm thấy` | Đã tìm đầy đủ phạm vi mà không thấy | “Không tìm thấy trong phạm vi mã đã cung cấp” |
| `không thể xác minh` | Thiếu máy chủ, CSDL, manifest, kiểm thử hoặc môi trường chạy | “Không thể xác minh do thiếu...” |

Không dùng trạng thái “đã triển khai đầu-cuối” nếu chưa có cả giao diện, xử lý máy chủ/CSDL liên quan và bằng chứng chạy hoặc kiểm thử phù hợp.

## Quy trình kiểm kê

1. Ghi đường dẫn gốc, ngày kiểm kê và nếu có thì mã commit/phiên bản.
2. Tìm manifest và cấu hình dựng trước khi suy luận công nghệ/phiên bản.
3. Lập danh sách tuyến tải lười và mô-đun có thể truy cập.
4. Lập danh sách dịch vụ HTTP, chỉ ghi đường dẫn tương đối; làm sạch máy chủ, địa chỉ mạng và tham số nhạy cảm.
5. Đọc thành phần gọi dịch vụ để xác định dữ liệu vào, xử lý phản hồi và trạng thái giao diện.
6. Kiểm tra guard, interceptor, vai trò/quyền và nhật ký; phân biệt phía giao diện với phía máy chủ.
7. Kiểm tra mã máy chủ, mô hình dữ liệu, migration/lược đồ CSDL và kiểm thử; nếu vắng thì ghi giới hạn.
8. Đối chiếu từng phân hệ trong thuyết minh, kể cả phân hệ không tìm thấy.

## Ánh xạ nội bộ

Chỉ lập ánh xạ mô-đun theo mã thực tế trong `source-module-map.md` khi chạy `implementation-audit`. Không đặt ánh xạ mặc định trong skill và không đưa một mô-đun vào chuyên đề chỉ vì nó tồn tại trong mã.

## Bảo vệ thông tin

- Không ghi lại giá trị `target`, IP, tên máy, cổng, khóa, mã thông báo hoặc chuỗi kết nối.
- Không chép nội dung lưu trữ cục bộ của người dùng hoặc dữ liệu mẫu có thông tin cá nhân.
- Locator chỉ dùng đường dẫn tương đối và số dòng trong hồ sơ nội bộ hoặc báo cáo kiểm toán được yêu cầu.
- Nếu tệp có bí mật, ghi “đã kiểm tra cấu hình nhạy cảm” và mô tả loại rủi ro, không chép giá trị.

## Cổng chất lượng

- Chế độ sử dụng mã nguồn đã được ghi trong `project-spec.md`.
- Với `context-only`, DOCX không có công nghệ/cấu hình suy ra từ mã nguồn, locator, đường dẫn mã, URL/điểm cuối nội bộ hoặc bảng trạng thái triển khai theo mặc định.
- Với `implementation-audit`, mọi phân hệ kiểm toán có một hàng trong `source-module-map.md`; mỗi trạng thái có locator.
- Không có kết luận máy chủ/CSDL khi phạm vi chỉ có giao diện.
- Bình luận mã không được dùng làm bằng chứng duy nhất cho công nghệ triển khai.
- Mã nguồn không dùng thay bằng chứng lựa chọn mô hình phù hợp với đơn vị.
- Bản thảo và hồ sơ phát hành không chứa giá trị nhạy cảm.
