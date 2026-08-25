---
name: analyzing-docx-template
description: "Lập hồ sơ một template DOCX thành scaffold Markdown V3 dùng lại được: section vật lý, slot ngữ nghĩa sửa được, vùng bảo toàn, exemplar và ranh giới hỗ trợ đã diễn tập. Dùng khi cần analyze/profile một template .docx bằng OfficeCLI trước khi dựng tài liệu."
---

# Khảo sát template DOCX (V3)

Tạo đúng một file `template-profile.md` người đọc được, cho đúng template và đúng phiên bản
OfficeCLI đó. Hồ sơ là bằng chứng để sửa scaffold an toàn, không phải công thức dựng lại tài liệu
và cũng không phải JSON schema. Kết quả bàn giao duy nhất là một hồ sơ đã thẩm định, kèm bản
diễn tập và các render/bằng chứng phủ thị giác dùng một lần trong thư mục làm việc đã chọn.

## Bắt đầu ở đây

1. Copy template sang `work/rehearsal.docx`; bản gốc là bất khả xâm phạm.
2. Tạo `request.md` từ [mẫu có sẵn](templates/request.md), rồi ghi lại hash của template và
   `officecli --version`.
3. Đọc [RULE.md](RULE.md) trước mọi thao tác sửa đổi. Nếu template đã có nội dung hoặc không có
   slot nào được giới hạn rõ, phải xin hoặc soạn [policy sửa đổi](templates/template-policy.md).
4. Lập một inventory thành phần của template và yêu cầu dự kiến, tra help của từng bề mặt sẽ dùng,
   rồi khảo sát quyền sở hữu, slot và exemplar. Diễn tập mọi thao tác mà một lần dựng sẽ dùng tới,
   bao gồm đường ghi/readback native của từng thành phần, rồi viết [hồ sơ](templates/template-profile.md).
5. Chỉ trả về `QUALIFIED` cho các slot đã diễn tập. Trả về `UNSUPPORTED` trước khi thực hiện một
   thao tác sửa đổi phá huỷ, khi không chứng minh được anchor, ranh giới bảo toàn hoặc công thức.

## Chỉ đọc phần mà template thật sự cần

- Luôn đọc: [khảo sát bằng OfficeCLI](references/officecli-inspection.md),
  [mô hình template](references/template-model.md),
  [thẩm quyền sửa đổi](references/mutation-authority.md), và
  [gate thẩm định](references/qualification-gates.md).
- Khi chọn anchor hoặc ranh giới thay thế: [thiết kế slot và anchor](references/slot-and-anchor-design.md).
- Khi nhận diện template dạng bìa, paper, biểu mẫu, phụ lục hoặc nhiều section:
  [mẫu hình tài liệu](references/document-patterns.md).
- Khi thiết lập cơ sở đối chiếu vai trò đầu ra và phạm vi sửa chữa:
  [chuẩn đối chiếu thị giác](references/visual-baseline.md).
- Khi yêu cầu hoặc template có component native/ghép như equation, note, ảnh–caption, field hay
  drawing: đọc thêm [khảo sát bằng OfficeCLI](references/officecli-inspection.md) theo inventory
  component; hồ sơ phải thẩm định placement và cleanup, không chỉ thao tác `add`.

## Workflow bắt buộc

`tiếp nhận → kiểm tra thẩm quyền/policy → inventory thành phần → kiểm tra help/năng lực theo
thành phần → kiểm kê → khảo sát thị giác và ngữ nghĩa → bản đồ vùng bảo toàn/managed → slot →
exemplar và support matrix → diễn tập →
phán quyết hồ sơ`

Dùng MCP `officecli` khi có; chỉ dùng đúng thao tác đó qua CLI khi phải fallback. Ghi lệnh và
bằng chứng ngắn gọn bằng Markdown, tuyệt đối không sinh hồ sơ JSON và không dump OOXML thô. Không
dùng script riêng của dự án, không dùng Pandoc để ghi DOCX, không dùng LibreOffice, không tự động
hoá Word, không dùng công cụ ZIP/XML.

## Từ vựng phán quyết

- `PROFILED`: đã khảo sát nhưng chưa diễn tập; không bao giờ là giấy phép bàn giao.
- `QUALIFIED`: mọi slot được nêu tên hoặc mọi thao tác managed đều có anchor ổn định, policy quyền
  sở hữu đã được duyệt, kiểm tra bảo toàn, công thức đã diễn tập và bằng chứng thị giác được chấp nhận.
- `REPAIRABLE`: cấu trúc và quyền sở hữu đã an toàn, hồ sơ cũng đã cung cấp công thức vai trò có
  phạm vi rõ, nhưng định dạng hoặc mức khớp thị giác vẫn cần vòng lặp sửa chữa bắt buộc của
  builder. Đây không phải giấy phép bàn giao.
- `UNSUPPORTED`: một slot hoặc thành phần được yêu cầu không có đường đi nào an toàn và đã được
  chứng minh. Đây là kết quả ranh giới, không phải giấy phép thay thế bằng định dạng body.

V2 dưới `docx_fidelity_v2/` vẫn là bản rollback và là cầu nối đối chiếu hình thức tuỳ chọn. Nó
không thuộc workflow thông thường của skill này.
