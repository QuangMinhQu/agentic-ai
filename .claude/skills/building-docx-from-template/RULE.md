# Quy tắc — dựng DOCX từ template (V3)

## Quy tắc bắt buộc

1. Đọc yêu cầu, đúng hồ sơ đã thẩm định đó, kế hoạch nội dung và kế hoạch dựng, trước khi sửa bất kỳ
   file nào. Template gốc và nội dung gốc là bất khả xâm phạm.
2. Mỗi nhóm nội dung có đúng một slot chính; mỗi thành phần nhìn thấy được đều phải được phủ bởi một
   chính sách nhóm mặc định, một công thức ngoại lệ, hoặc một quyết định `UNSUPPORTED` tường minh.
   Tuyệt đối không để một orphan rơi tự do xuống thành định dạng body.
   Mọi heading nguồn phải có đúng một biểu diễn đầu ra theo thứ tự — được chèn, được ánh xạ vào một
   heading scaffold đã nêu tên, hoặc là một ngoại lệ được phép — để không bỏ sót hay nhân đôi phần
   cuối tài liệu.
   Với component special/native, `content-plan.md` phải có manifest ID nguồn, native/composite đích,
   anchor/sentinel, recipe, readback, cleanup và verdict; một hàng support matrix chung chung không
   thay thế manifest.
3. Dùng anchor ổn định đã thẩm định. Nếu một anchor không còn phân giải ra kết quả duy nhất, dừng lại
   và lập hồ sơ lại hoặc cập nhật kế hoạch; không được quay về dùng chỉ số đếm theo vị trí cũ.
4. Mọi thao tác sửa đổi phải bắt nguồn từ một `build-plan.md` hoàn chỉnh. Tạo file đầu ra bằng cách
   copy template, ưu tiên MCP OfficeCLI và fallback sang CLI, gom các thao tác liên quan vào batch
   nguyên khối, và truy vấn lại sau mỗi thay đổi cấu trúc.
5. Bảo toàn mọi bất biến trong hồ sơ, trừ đúng những hành động managed đã được nêu rõ và được duyệt
   trong policy của template. Section carrier và thuộc tính section là hạ tầng, không phải nội dung
   vứt đi được. Không nhân bản một exemplar đã biết là có mang field, bookmark hay relationship, nếu
   chưa có công thức dọn dẹp đã diễn tập cho nó.
6. Pandoc chỉ là công cụ khảo sát Markdown tuỳ chọn. Không dùng Pandoc, LibreOffice, tự động hoá Word,
   python-docx, script riêng của dự án, hay sửa ZIP/XML để ghi file DOCX bàn giao.
7. Tuyệt đối không âm thầm bỏ bớt, làm phẳng, hay viết lại nội dung về mặt ngữ nghĩa. Việc biến đổi
   phương trình hoặc thành phần đòi hỏi người dùng cho phép tường minh, kèm một bản ghi trước/sau
   trong `content-plan.md`. Một giới hạn của importer chỉ buộc phải tra help và thử đường native đã
   được hồ sơ thẩm định; nó không cho phép đưa syntax nguồn ra như plain text hay gọi thành phần là
   `UNSUPPORTED` bằng suy diễn.
8. Truy vấn độc lập file đầu ra đã lưu, đối chiếu inventory trước/sau của mọi bề mặt policy sở hữu,
   render nó, xem bản render với phủ trang ghi lại, và chạy lại các gate bị ảnh hưởng sau mỗi lần sửa.
   Một lệnh chạy thành công, một lần validate schema đạt, hay một contact sheet không đọc được, tự nó
   không phải là kết quả bàn giao.
   Component mutation phải chạy trên staging copy hoặc batch có rollback đã diễn tập. Không dùng
   `|| true` hay cơ chế tương đương để che warning/lỗi, không xoá source marker trước write/readback
   thành công, và không tiếp tục trên file ở trạng thái một phần.
9. `hybrid-scaffold` và `managed-manuscript` đòi hỏi một policy đã được duyệt, một hồ sơ đã thẩm định
   khớp với nó, và một bản đồ quyền sở hữu đầy đủ. Một bản đề xuất, một file đầu ra cũ, hay sự tồn tại
   của nội dung tồn đọng, đều không phải là thẩm quyền để xoá, tái sinh hay giữ lại nội dung đó.
10. Một sai lệch định dạng hoặc sai lệch thị giác trên một vai trò đã có mục tiêu thẩm định và có
    phạm vi rõ là một trạng thái `REPAIRING` bắt buộc. Tạo hoặc cập nhật `fidelity-delta.md`, thử các
    lần sửa có giới hạn và khác nhau, rồi chạy lại các gate bị ảnh hưởng. Chỉ được từ chối khi hội đủ
    bằng chứng kết thúc nêu trong [repair-loop.md](references/repair-loop.md); tuyệt đối không sửa
    một style dùng chung trên diện rộng chỉ để bản render đầu tiên trông đẹp hơn.
11. Thiếu backend chụp ảnh là `BLOCKED — VISUAL BACKEND`. Vẫn tiếp tục các bước sửa an toàn bằng gõ
    tay và readback, rồi chuyển artifact sang một môi trường xem được bằng mắt; không được tuyên bố
    `PASS` thị giác, cũng không được gọi template là không hỗ trợ chỉ vì lỗi thuộc về môi trường.
12. Phạm vi của gate 6 và gate 7 là **nội dung của file đầu ra**, không phải danh sách thao tác mà
    lần chạy này đã làm. Tuyệt đối không kết luận `PASS` bằng cách chỉ đo những mục tiêu chính mình
    vừa sửa: mọi đoạn có text nằm trong slot hoặc managed zone đều phải được gán một vai trò và được
    đo, và số đoạn đã đo phải khớp với tổng số đoạn của vùng đó. Một đoạn không mang định dạng tường
    minh nào không phải là một đoạn "đạt"; nó là một đoạn **chưa được đo**, và phải được đối chiếu với
    exemplar của vai trò tương ứng.
13. Mọi vai trò mà lần dựng tạo ra đều phải được xem **cạnh exemplar tương ứng trong template**, ở cỡ
    đọc được, trước khi tuyên bố `QA VERIFIED`. Phần đầu tài liệu — title, tác giả, đơn vị công tác,
    abstract — là bắt buộc, vì đó là chỗ Markdown importer ánh xạ sai nhiều nhất: một `# Tiêu đề` của
    nguồn rất dễ rơi vào style `heading 1` dành cho heading mục thay vì vào vai trò title của
    template. Một bản render đầu ra xem một mình không phải là bằng chứng đối chiếu.

## Ngôn ngữ của artifact

Mọi file Markdown do skill này sinh ra — `content-plan.md`, `build-plan.md`, `run-log.md`,
`fidelity-delta.md`, `qa-report.md` — phải viết bằng **tiếng Việt** kỹ thuật, trung tính. Không dùng
emoji hay giọng hội thoại trong artifact.

Hai ngoại lệ, và chúng thắng quy tắc trên:

1. **Phần trích nguyên văn giữ nguyên ngôn ngữ gốc.** Nội dung nguồn được trích dẫn, text đọc ra từ
   tài liệu, lệnh đã chạy, và thông báo lỗi thì ghi đúng như nó có, không dịch. Một bản ghi
   trước/sau mà đem dịch thì không còn là bằng chứng.
2. **Token đóng băng giữ nguyên tiếng Anh**, vì các file khác kiểm tra đúng chuỗi ký tự đó:
   - verdict và trạng thái: `QA VERIFIED`, `FORMALLY VERIFIED`, `REPAIRING`, `REJECT`,
     `UNSUPPORTED`, `NOT RUN`, `BLOCKED — VISUAL BACKEND`, `PASS`, `FAIL`, `MATCHED`;
   - trạng thái của kế hoạch và sổ ghi: `PLANNED`, `EXECUTING`, `EXECUTED`, `ACCEPTED`, `REJECTED`;
   - trạng thái phê duyệt policy: `APPROVED`, `PROPOSED`, `SUPERSEDED`, `NONE`;
   - authority mode: `strict-slot`, `hybrid-scaffold`, `managed-manuscript`;
   - khoá và enum YAML trong policy, tên file artifact, số hiệu gate, lệnh OfficeCLI, và tên phần tử OOXML.

`APPROVED` là trường hợp quan trọng nhất: điều kiện tiên quyết ở
[mutation-authority-execution.md](references/mutation-authority-execution.md) đòi hỏi
`template-policy.md` mang đúng chữ `APPROVED`. Một policy ghi "ĐÃ DUYỆT" sẽ không được chấp nhận.

## Tuyên bố

`QA VERIFIED` đòi hỏi mọi gate QA đều đạt, kể cả việc xem bằng mắt. Nó không phải chứng minh máy vét
cạn. `FORMALLY VERIFIED` đòi hỏi thêm bằng chứng đối chiếu vét cạn đã được ghi lại. Nếu một gate bắt
buộc không được chạy, hạ mức tuyên bố xuống; không được suy diễn rằng nó đã đạt.
