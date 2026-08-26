---
name: building-docx-from-template
description: "Dựng file DOCX bằng cách đặt các nhóm nội dung Markdown vào những slot template đã thẩm định thông qua OfficeCLI, với kế hoạch bằng Markdown và QA dựa trên bằng chứng. Dùng khi cần build/tạo tài liệu .docx từ nội dung markdown theo đúng format của một template có sẵn."
---

# Dựng DOCX từ template (V3)

Dựng trên một bản copy của template đã thẩm định. Mọi quyết định đều lấy từ một bộ artifact Markdown
đã được rà soát: `request.md`, `template-profile.md`, `content-plan.md`, `build-plan.md`,
`run-log.md`, `fidelity-delta.md`, và `qa-report.md`. OfficeCLI là engine DOCX duy nhất.

## Bắt đầu ở đây

1. Đọc yêu cầu, đúng hồ sơ template đó, nội dung, và [RULE.md](RULE.md). Với `hybrid-scaffold`
   hoặc `managed-manuscript`, bắt buộc phải có thêm một `template-policy.md` đã được duyệt.
2. Lập [kế hoạch nội dung](templates/content-plan.md) ở mức nhóm; không mặc định ra quyết định
   riêng cho từng đoạn.
3. Lập inventory mọi thành phần và heading của nguồn, rồi đối chiếu từng mục với support matrix,
   help và diễn tập native trong hồ sơ trước khi copy hoặc mở file đầu ra. Giới hạn importer Markdown
   không phải là phán quyết về năng lực DOCX native.
4. Viết đầy đủ [kế hoạch dựng](templates/build-plan.md) trước mọi thao tác sửa đổi.
5. Chỉ thực thi đúng kế hoạch, trên một bản copy của template, rồi hoàn tất run log và
   [báo cáo QA](templates/qa-report.md).

## Chỉ đọc phần mà đầu vào thật sự cần

- Luôn đọc trước khi dựng: [chuẩn hoá đầu vào](references/input-normalization.md),
  [gom nhóm nội dung](references/content-grouping.md),
  [đặt nội dung và sửa đổi](references/placement-and-mutation.md), và
  [gate QA](references/qa-gates.md).
- Khi thẩm quyền vượt ra ngoài phạm vi strict slot:
  [thực thi thẩm quyền sửa đổi](references/mutation-authority-execution.md).
- Khi định dạng đầu ra hoặc kết quả xem thị giác lệch so với exemplar:
  [vòng lặp sửa chữa bắt buộc](references/repair-loop.md).
- Khi chọn hoặc thực thi một thao tác sửa đổi bằng OfficeCLI:
  [công thức OfficeCLI](references/officecli-recipes.md).
- Khi nội dung có một thành phần đặc biệt: [hỗ trợ thành phần](references/component-support.md).
- Khi một component cần viết native hoặc gồm nhiều node: [adapter thành phần native](references/component-adapters.md).
- Khi nội dung có display equation hoặc inline math: [adapter phương trình](references/equation-adapter.md).

## Workflow bắt buộc

`đọc hợp đồng/policy → inventory nguồn và khảo sát/chuẩn hoá nội dung → gom nhóm → ánh xạ mọi
heading/nhóm vào slot hoặc managed zone → gate tương thích → lập kế hoạch → sửa đổi trên bản copy →
đối chiếu inventory trước/sau và readback độc lập → readback định dạng phủ HẾT số đoạn của vùng →
render/soi có phủ trang → đối chiếu song song template ↔ đầu ra theo từng vai trò → cleanup marker
sau thành công → chẩn đoán delta →
vòng lặp sửa chữa bắt buộc có phạm vi → kiểm lại → bàn giao`

Hai bước in đậm ở trên là hai bước dễ bị bỏ nhất, và bỏ chúng thì `QA VERIFIED` trở thành một tuyên
bố sai: đo hết số đoạn chứ không chỉ những đoạn mình vừa sửa, và xem đầu ra **cạnh** template chứ
không xem một mình.

Ưu tiên MCP OfficeCLI, fallback sang đúng lệnh CLI tương ứng. Giữ một phiên tài liệu resident khi
khả thi; dùng 1–3 batch nguyên khối mạch lạc, truy vấn lại anchor sau mỗi thay đổi cấu trúc, và
save/close trước khi công cụ bên ngoài đọc file đầu ra. Pandoc được phép khảo sát hoặc chuẩn hoá
Markdown; tuyệt đối không được dùng để ghi file DOCX bàn giao.

## Tuyên bố bàn giao

- `QA VERIFIED`: Gate 0–7 trong `qa-report.md` đều đạt, bao gồm cả việc thật sự xem bằng mắt. Đây là
  mức bảo đảm về định dạng và readback trên các mẫu đại diện, không phải chứng minh vét cạn.
- `FORMALLY VERIFIED`: đạt `QA VERIFIED`, cộng thêm bằng chứng máy vét cạn đã được ghi lại từ
  OfficeCLI hoặc từ cầu nối V2.
- Ngoài ra, dùng `REJECT`, `UNSUPPORTED` hoặc `NOT RUN` một cách trung thực. Tuyệt đối không âm thầm
  bỏ bớt, viết lại, làm phẳng hay dời nội dung chỉ để tài liệu dựng được.
- Dùng `BLOCKED — VISUAL BACKEND` khi không có bộ render. Giữ lại artifact sửa chữa để chuyển sang
  một môi trường xem được bằng mắt; không được gán nhãn một lỗi môi trường thành template không hỗ trợ.

V2 vẫn còn ở `docx_fidelity_v2/`, chỉ để đối chiếu khi di trú; không script V2 nào thuộc đường dựng
V3 mặc định.
