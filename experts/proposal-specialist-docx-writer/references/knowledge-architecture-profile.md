# Hồ sơ chuyên đề mô hình tri thức và kiến trúc hệ thống

## Điều kiện kích hoạt

Áp dụng khi sản phẩm hoặc công việc yêu cầu nghiên cứu/đề xuất/lựa chọn mô hình quản lý tri thức, mô hình tri thức hoặc kiến trúc hệ thống. Đây là profile cục bộ; không áp dụng cho chuyên đề không có các đầu ra này.

## Hợp đồng sản phẩm

Phân biệt **đầu ra trung tâm** được nêu trong tên/mục tiêu sản phẩm với **kết quả trung gian** được yêu cầu ở các công việc. Không mặc định mọi công việc là một sản phẩm ngang hàng.

- Nếu tên/mục tiêu chỉ yêu cầu mô hình tri thức và kiến trúc hệ thống, hai hiện vật này là đầu ra trung tâm; tổng quan và mô hình quản lý tri thức là cơ sở dẫn xuất, trừ khi bảng sản phẩm quy định khác.
- Nếu tên/mục tiêu nêu riêng việc lựa chọn mô hình quản lý tri thức, quyết định lựa chọn là một đầu ra trung tâm và phải đạt Cổng 1.
- MỞ ĐẦU phải tuyên bố trực diện số đầu ra trung tâm và vai trò của từng kết quả trung gian.
- Không dùng cụm chung chung “mô hình kết hợp”. Đặt tên riêng cho mô hình quản lý, mô hình tri thức và kiến trúc truy xuất để tránh nhập nhằng cấp phân tích.

## Cổng 1 - Bằng chứng lựa chọn mô hình

### Đầu vào bắt buộc

- Báo cáo khảo sát của nội dung trước hoặc hồ sơ khảo sát tương đương.
- Danh mục nguồn/loại/quy mô/chất lượng dữ liệu.
- Sơ đồ hoặc mô tả quy trình nghiệp vụ hiện hành.
- Nhóm người dùng, nhu cầu và khó khăn thực tế.
- Yêu cầu phân loại, phân quyền, bảo mật.
- Điều kiện hạ tầng, nhân lực, vận hành.
- Ý kiến chuyên gia hoặc biên bản xác nhận tiêu chí và kết quả.

### Phương pháp tối thiểu

1. Tạo ít nhất ba phương án có ý nghĩa, không dùng tên sản phẩm công nghệ làm tên mô hình quản lý tri thức.
2. Xây tiêu chí từ yêu cầu đơn vị; mỗi tiêu chí có nguồn bằng chứng và người/xuất xứ xác nhận.
3. Xác định trọng số hoặc thứ tự ưu tiên; giải thích cách xử lý tiêu chí loại trừ như bảo mật.
4. Đánh giá từng phương án bằng dữ liệu khảo sát, không chấm điểm suy đoán.
5. Phân tích độ nhạy hoặc kịch bản khi trọng số thay đổi.
6. Kết luận rõ mô hình được lựa chọn và điều kiện áp dụng.

Chỉ được viết câu “Trên cơ sở kết quả khảo sát và đánh giá, đề tài lựa chọn...” khi các bước trên có bằng chứng. Nếu thiếu, dùng “đề xuất để tiếp tục đánh giá” và ghi sản phẩm chưa hoàn tất yêu cầu lựa chọn.

## Cổng 2 - Mô hình tri thức khái niệm

Phần này phải độc lập với mô hình quản lý tri thức và có tối thiểu:

### Danh mục lớp thực thể

Danh mục lớp phải được suy ra từ sản phẩm và Báo cáo khảo sát. Đối với thuyết minh KHCN Hóa học - Môi trường, tối thiểu kiểm tra:

- Nhiệm vụ/đề tài, tổ chức, cá nhân/vai trò, mốc nghiệp vụ.
- Kết quả, sản phẩm, sáng kiến, tài liệu, bài viết/bài tham luận.
- Dự án môi trường, địa điểm, chất phân tích/đại lượng quan trắc, mẫu, lần quan trắc/phân tích, phương pháp và kết quả đo.
- Từ vựng/thuật ngữ, quy định, tệp và các biểu diễn số.

Với lĩnh vực khác, thay toàn bộ nhóm lớp bằng khái niệm của lĩnh vực đó; không sao chép máy móc danh sách trên.

### Danh mục quan hệ

Mỗi quan hệ phải có tên, miền, phạm vi, lực lượng/chiều, thời gian hiệu lực, nguồn chứng minh và trạng thái xác nhận. Đối với thuyết minh KHCN Hóa học - Môi trường, tối thiểu kiểm tra các chuỗi:

- Nhiệm vụ → tạo ra → kết quả → hình thành → sản phẩm.
- Nhiệm vụ → liên quan/ứng dụng → sáng kiến.
- Dự án môi trường → triển khai tại → địa điểm.
- Địa điểm → có → mẫu → được phân tích bằng → phương pháp → tạo kết quả.
- Tài liệu → mô tả/chứng minh/trích dẫn → nhiệm vụ, kết quả, sản phẩm hoặc dự án.

### Thuộc tính và nguồn gốc

- Thuộc tính nhận dạng tối thiểu, định danh ổn định và khóa liên kết ngoài.
- Nguồn tạo lập, người/đơn vị xác nhận, thời điểm và phương pháp tạo.
- Phiên bản, trạng thái dự thảo/đã duyệt/hết hiệu lực và thời gian hiệu lực.
- Quan hệ giữa bản gốc, bản giấy được số hóa, bản dẫn xuất, đoạn trích, chỉ mục và biểu diễn vectơ.
- Quan hệ do AI đề xuất phải tách khỏi quan hệ đã xác nhận; lưu căn cứ, độ tin cậy, phiên bản mô hình và người duyệt.

Bắt buộc có một sơ đồ mô hình tri thức riêng, không dùng sơ đồ kiến trúc thay thế.

## Cổng 3 - Giá trị của mô hình đối với các phân hệ

Mục này phải giúp người đọc hiểu mô hình tri thức tạo ra giá trị gì, không chỉ chứng minh hình thức rằng tên phân hệ đã được nhắc đến.

1. Phân loại các phân hệ thành `nghiệp vụ tạo dữ liệu` và `năng lực dùng chung` như tìm kiếm, báo cáo, quản trị.
2. Với phân hệ nghiệp vụ, có thể dùng bảng phân tích:

| Phân hệ nghiệp vụ | Đối tượng đưa vào mô hình | Liên kết xuyên phân hệ | Câu hỏi/nghiệp vụ được hỗ trợ |
|---|---|---|---|

3. Với năng lực dùng chung, giải thích bằng văn xuôi hoặc bảng nếu thực sự tạo thêm giá trị phân tích:

| Năng lực dùng chung | Cách sử dụng mô hình tri thức | Giá trị cho người dùng | Yêu cầu kiểm soát |
|---|---|---|---|

4. Bổ sung ít nhất một tình huống truy vấn xuyên ba phân hệ trở lên để chứng minh vì sao cần mô hình tri thức thay vì các kho dữ liệu rời rạc. Không bắt buộc hai bảng riêng nếu một bảng và phần diễn giải đã làm rõ được hai nhóm.

Đối với thuyết minh KHCN Hóa học - Môi trường, tối thiểu kiểm tra các nhóm nếu chúng có trong danh mục sản phẩm: đề tài/nhiệm vụ; tài liệu/công trình; thông tin KHQS; môi trường và khắc phục hậu quả chất độc hóa học; sáng kiến; chức danh; bài tham luận; tìm kiếm; báo cáo/phân tích; quản lý hệ thống. Với thuyết minh khác, dùng toàn bộ phân hệ được cam kết trong chính thuyết minh đó.

Không coi phần này đạt nếu một hàng chỉ lặp tên phân hệ, liệt kê chung chung `hồ sơ/tệp/tra cứu`, hoặc dùng các cột kiến trúc và kiểm soát mà không chỉ ra liên kết xuyên phân hệ và câu hỏi người dùng có thể trả lời.

## Cổng 4 - Ranh giới kiến trúc

### Nội dung 2 được phép

- Bên liên quan và mối quan tâm.
- Lớp trách nhiệm lô-gic, luồng dữ liệu/tri thức và điểm kiểm soát.
- Mẫu tích hợp, nguyên tắc thay thế/mở rộng và giao diện ở mức khái niệm.
- Vai trò và mức cần thiết của từng năng lực, được giải thích trong lập luận thay vì trình bày như backlog sản phẩm.

### Chuyển sang Nội dung 3

- Sơ đồ triển khai vật lý, mạng, nút và cổng.
- Lược đồ dữ liệu, bảng/trường/khóa.
- Đặc tả API và hợp đồng tích hợp chi tiết.
- Ma trận quyền và luật phân quyền chi tiết.
- Phiên bản sản phẩm, cấu hình, định cỡ, dự phòng và phương án an toàn cụ thể.

Phần thân chuyên đề chỉ nêu các biến số ảnh hưởng đến định cỡ khi chúng cần cho lập luận kiến trúc. Cấu hình, bảng đối chiếu tài sản và mâu thuẫn thông số phải nằm trong hồ sơ nội bộ hoặc sản phẩm thiết kế tiếp theo, không đưa vào DOCX chuyên đề mô hình tri thức.

### Truy vết xuyên cấp

Khi chuyên đề đồng thời có mô hình quản lý, mô hình tri thức và kiến trúc, phải làm rõ chuỗi dẫn xuất giữa chúng. Ưu tiên một bảng tổng hợp duy nhất theo cấu trúc:

| Vấn đề ban đầu | Cơ chế quản lý | Khái niệm tri thức | Quyết định kiến trúc | Nội dung kiểm chứng |
|---|---|---|---|---|

Bảng này phải thể hiện quan hệ nhân quả và được giải thích sau bảng; không thêm cột trạng thái `đạt/chưa đạt`, gói công việc hoặc locator nội bộ.

## Cổng 5 - Vai trò AI và tìm kiếm nâng cao

Lập bảng quyết định trong **hồ sơ nội bộ** để kiểm soát phạm vi, không mặc định chèn bảng này vào chuyên đề:

| Năng lực | Căn cứ trong thuyết minh/chỉ tiêu | Mức `bắt buộc/tùy chọn/mở rộng` | Điều kiện kích hoạt | Rủi ro/kiểm soát |
|---|---|---|---|---|

- Nếu thuyết minh chỉ nêu định hướng AI nhưng không có chỉ tiêu sản phẩm riêng, AI là năng lực hỗ trợ có điều kiện.
- Đồ thị tri thức, RAG, tìm kiếm vectơ và mô hình ngôn ngữ không mặc nhiên bắt buộc.
- Không cam kết độ chính xác, hiệu quả hay cấu hình khi chưa thử nghiệm.
- Mọi AI phải lọc quyền trước truy xuất, dẫn nguồn, ghi nhật ký và có con người kiểm tra đối với đầu ra quản lý.

## Phân gói subagent bắt buộc

| Gói | Yêu cầu cục bộ | Không được xử lý |
|---|---|---|
| `survey-audit` | Kiểm tra bằng chứng thực tiễn và điền `selection-evidence.md` | Không viết kết luận lựa chọn |
| `km-review` | Tổng quan mô hình quản lý tri thức | Không thiết kế mô hình tri thức miền |
| `selection` | Ma trận tiêu chí, trọng số, độ nhạy và quyết định | Không viết kiến trúc vật lý |
| `conceptual-model` | Lớp, quan hệ, thuộc tính, nguồn gốc, sơ đồ | Không chọn nền tảng tìm kiếm |
| `module-trace` | Ánh xạ toàn bộ phân hệ | Không mở rộng yêu cầu phân hệ |
| `reference-architecture` | Kiến trúc khái niệm và ranh giới Nội dung 3 | Không định cỡ/cấu hình chi tiết |
| `ai-scope` | Phân loại bắt buộc/tùy chọn/mở rộng | Không biến AI thành sản phẩm mới |
| `decision-review` | Kiểm tra độc lập căn cứ lựa chọn | Không sửa bản thảo trực tiếp |

## Điều kiện sẵn sàng nghiệm thu

Chỉ ghi “sẵn sàng nghiệm thu” khi:

- Cổng bằng chứng lựa chọn đạt.
- Có mô hình tri thức khái niệm độc lập và sơ đồ riêng.
- Bảng truy vết bao phủ toàn bộ phân hệ cam kết.
- Kiến trúc giữ đúng ranh giới với nội dung thiết kế.
- Vai trò AI/tìm kiếm nâng cao được phân loại theo chỉ tiêu.
- Reviewer độc lập không còn blocker.

Validator DOCX `PASS` chỉ xác nhận kỹ thuật tệp, không thay các cổng nội dung trên.
