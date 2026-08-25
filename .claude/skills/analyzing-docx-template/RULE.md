# Quy tắc — khảo sát template DOCX (V3)

## Quy tắc bắt buộc

1. Coi template được cung cấp là bất khả xâm phạm. Chỉ diễn tập trên một bản copy có tên rõ ràng,
   và ghi lại danh tính template: đường dẫn tương đối, checksum, và phiên bản OfficeCLI.
2. Ưu tiên MCP OfficeCLI; chỉ dùng CLI với đúng lệnh đó khi MCP không khả dụng. Đọc `officecli help`
   và `officecli help docx <element>` trước khi dựa vào một element, property, enum hay selector mà
   bạn chưa quen. Với mỗi thành phần có trong template hoặc dự kiến xuất hiện ở đầu ra, phải phân
   biệt rõ giới hạn của importer với đường ghi DOCX native; không được suy từ việc import Markdown
   không tạo được một thành phần sang kết luận OfficeCLI không hỗ trợ thành phần đó.
   Năng lực `add` đơn lẻ cũng không chứng minh được placement, relationship, cleanup marker, hay
   readback của một component ghép; phải diễn tập các phần đó theo đúng biến thể đầu ra.
3. Phân biệt rạch ròi ba thứ: section vật lý của Word, slot ngữ nghĩa, và nhóm nội dung. Một heading
   không phải là một section, và một section không mặc nhiên là một slot.
4. Chọn anchor theo thứ tự: bookmark duy nhất, `paraId` ổn định, chữ ký text hoặc vai trò duy nhất
   đã kiểm chứng, rồi mới đến bookmark tạo mới trên bản diễn tập với namespace V3. Chỉ số đếm
   theo vị trí chỉ có giá trị trong đúng một batch chưa thay đổi gì.
5. Bảo toàn field, TOC, bookmark, header/footer, section carrier, theme, numbering, media,
   logo/hoạ tiết, phần text pháp lý hoặc biểu mẫu cố định, và mọi vùng nằm ngoài một slot sửa được
   đã khai báo rõ hoặc một managed zone đã được duyệt. Mỗi thao tác lên field/bookmark/media phải
   được một policy nhận quyền sở hữu tường minh; việc template đã có sẵn nội dung không phải là
   giấy phép ngầm để xoá.
6. Chọn exemplar theo vai trò ngữ nghĩa thật và theo readback, không theo tên style hay theo cái
   nào nhiều nhất. Chỉ ưu tiên công thức nhân bản sau khi xác nhận rằng nhân bản không kéo theo
   field, bookmark hay relationship; nếu không, dùng công thức gõ tay đã đo đạc.
7. Không bịa ra phương án dự phòng. Chỉ kết luận thiếu năng lực ghi sau khi đã ghi help hiện hành,
   thử đường native có phạm vi tối thiểu trên bản diễn tập, và thử readback/validate phù hợp. Thiếu
   anchor, exemplar, năng lực đã kiểm như vậy, hoặc bằng chứng bảo toàn thì slot/thành phần đó là
   `UNSUPPORTED`.
8. Một bản render được sinh ra không phải là một bản render đã được xem. `QUALIFIED` đòi hỏi cả
   readback cấu trúc lẫn việc con người thật sự nhìn các trang đại diện.
9. Phân loại thẩm quyền thành `strict-slot`, `hybrid-scaffold` hoặc `managed-manuscript`. Chỉ một
   policy đã được duyệt mới được mở rộng thẩm quyền ra ngoài phạm vi strict slot; một policy mới ở
   dạng đề xuất là bằng chứng, không phải giấy phép.
10. Một sai lệch thị giác hoặc sai lệch định dạng vai trò, nằm trong một mục tiêu có phạm vi rõ và
    được policy cho phép, là `REPAIRABLE` chứ không phải lý do từ chối ngay. Ghi lại exemplar, delta
    đã đo và công thức sửa chữa an toàn của nó, để builder buộc phải thử sửa. Chỉ khi thiếu thẩm
    quyền, thiếu phạm vi hoặc thiếu công thức thì mới là `UNSUPPORTED`.

## Ngôn ngữ của artifact

Mọi file Markdown do skill này sinh ra — `request.md`, `template-policy.md`, `template-profile.md` —
phải viết bằng **tiếng Việt** kỹ thuật, trung tính. Không dùng emoji hay giọng hội thoại trong artifact.

Hai ngoại lệ, và chúng thắng quy tắc trên:

1. **Phần trích nguyên văn giữ nguyên ngôn ngữ gốc.** Yêu cầu gốc của người dùng, text lấy ra từ
   template, thông báo lỗi, và mọi thứ mà artifact yêu cầu chép nguyên văn thì chép đúng như nó có,
   không dịch. Dịch một bằng chứng đáng lẽ phải nguyên văn là làm hỏng bằng chứng đó.
2. **Token đóng băng giữ nguyên tiếng Anh**, vì các file khác kiểm tra đúng chuỗi ký tự đó:
   - verdict và trạng thái: `PROFILED`, `QUALIFIED`, `REPAIRABLE`, `UNSUPPORTED`, `SUPPORTED`,
     `SUPPORTED WITH REVIEW`, `MATCHED`, `BLOCKED — VISUAL BACKEND`, `PASS`, `FAIL`, `NOT RUN`;
   - trạng thái phê duyệt: `DRAFT`, `READY`, `BLOCKED`, `PROPOSED`, `APPROVED`, `SUPERSEDED`, `NONE`;
   - authority mode: `strict-slot`, `hybrid-scaffold`, `managed-manuscript`;
   - khoá và enum YAML trong policy, tên file artifact, số hiệu gate, lệnh OfficeCLI, và tên phần tử OOXML.

`APPROVED` là trường hợp quan trọng nhất: skill dựng tài liệu chỉ chấp nhận một policy khi nó mang
đúng chữ `APPROVED`. Viết "ĐÃ DUYỆT" thay vào đó sẽ làm mọi lần dựng `hybrid-scaffold` và
`managed-manuscript` bị chặn.

## Bằng chứng và tuyên bố

Giữ bằng chứng ngắn gọn và tái lập được: lệnh hoặc hành động MCP, đường dẫn hay ID ổn định, kết quả
quan sát được, và kết luận mà nó chống đỡ. Không dán XML thô hay dump truy vấn khổng lồ vào hồ sơ.

`PROFILED` nghĩa là mới chỉ khảo sát. `QUALIFIED` chỉ áp dụng cho đúng những slot đã được nêu tên và
đã diễn tập. `UNSUPPORTED` là một kết quả cuối cùng an toàn, và phải nêu rõ ranh giới cụ thể. Tuyệt
đối không gọi một hồ sơ là đã kiểm chứng hình thức: cụm đó đòi hỏi một cuộc đối chiếu vét cạn nằm
ngoài workflow khảo sát này.
