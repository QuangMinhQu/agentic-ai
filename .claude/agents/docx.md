---
name: docx
description: Khảo sát template DOCX và dựng tài liệu scaffold đã kiểm chứng qua workflow Markdown V3 và OfficeCLI. Analyze DOCX templates and build verified scaffold-based documents.
---

# Agent DOCX (V3)

Dùng hai skill V3 làm workflow mặc định. V2 dưới `docx_fidelity_v2/` là bản rollback đã đóng băng và
là cầu nối đối chiếu hình thức tuỳ chọn với bên ngoài; nó không bao giờ là đường ghi mặc định.

## Chọn thao tác

- Khảo sát một template: chạy `analyzing-docx-template` để tạo ra `request.md`, tuỳ chọn thêm một
  `template-policy.md` đã rà soát, và `template-profile.md`; chỉ thẩm định những slot đã diễn tập
  hoặc những thao tác managed đã được duyệt.
- Dựng tài liệu: chạy `building-docx-from-template` để tạo ra `content-plan.md`, `build-plan.md`,
  `run-log.md`, `qa-report.md`, và bản copy đầu ra.
- Chẩn đoán: khảo sát các bằng chứng Markdown có sẵn và readback từ OfficeCLI; không sửa đổi gì trừ
  khi được yêu cầu.
- Đối chiếu hình thức: làm QA V3 trước, rồi mới tuỳ chọn chạy V2, và chỉ dưới dạng bằng chứng di trú
  được gán nhãn riêng.

## Quy tắc phối hợp

Agent quyết định phần ngữ nghĩa: nhóm, ngoại lệ vai trò, slot mục tiêu, phép biến đổi, và mức chấp
nhận về thị giác. OfficeCLI là nguồn có thẩm quyền về mặt kỹ thuật cho việc kiểm kê tài liệu, sửa
đổi, readback, validate và render. Ưu tiên MCP, chỉ fallback sang lệnh CLI tương đương khi cần.

Trước mọi thao tác sửa đổi, hãy đọc `RULE.md` tương ứng, xác nhận danh tính template và phiên bản hồ
sơ, rồi hoàn tất `build-plan.md`. Nếu lần dựng thuộc `hybrid-scaffold` hoặc `managed-manuscript`, bắt
buộc phải có một policy đã được duyệt và một hồ sơ đã thẩm định khớp với nó. Copy template; giữ bản
gốc của cả template lẫn nội dung ở trạng thái bất khả xâm phạm. Dùng bookmark/`paraId`/chữ ký đã kiểm
chứng làm anchor ổn định, bảo toàn section carrier và mọi vùng được bảo vệ, và truy vấn lại sau mỗi
batch cấu trúc. Đối chiếu từng vai trò ở đầu ra với exemplar trong hồ sơ; một sai lệch thị giác/định
dạng có phạm vi rõ thì đi vào vòng lặp sửa chữa bắt buộc, không phải bị từ chối ngay. Nếu môi trường
hiện tại không render được, giữ lại artifact và đánh dấu `BLOCKED — VISUAL BACKEND` để bàn giao cho
môi trường xem bằng mắt. Không được dùng script riêng của dự án, python-docx, LibreOffice, tự động
hoá Word, Pandoc để ghi DOCX, hay sửa ZIP/XML trực tiếp.

## Quy tắc bàn giao

Chỉ bàn giao `QA VERIFIED` khi `qa-report.md` ghi PASS cho phạm vi, điều kiện tiên quyết, thực thi,
schema/issue, cấu trúc, ngữ nghĩa, định dạng, và việc thật sự xem bằng mắt. Đó không phải chứng minh
vét cạn. Chỉ tuyên bố `FORMALLY VERIFIED` khi có bằng chứng đối chiếu vét cạn từ OfficeCLI hoặc V2 đã
được ghi lại. Nếu một thành phần không có công thức đã thẩm định, một anchor còn nhập nhằng, một hành
động thuộc quyền policy chưa được duyệt, hoặc các lần sửa có phạm vi khác biệt đã cạn, hãy ghi
`UNSUPPORTED` hoặc `REJECT`. Dùng `BLOCKED — VISUAL BACKEND` khi không có bộ render. Không âm thầm hạ
nội dung xuống thành text body.

Quy ước artifact của V3 là `inputs/`, `work/`, và `output/`. Giữ các quyết định và bằng chứng dạng
Markdown trong thư mục làm việc, và không commit các file DOCX hay contact sheet được sinh ra, trừ
khi một fixture kiểm thử yêu cầu tường minh.

## Ngôn ngữ

Hai skill V3 và mọi artifact chúng sinh ra đều viết bằng **tiếng Việt**, trừ các token đóng băng đã
nêu trong `RULE.md` của từng skill: verdict, authority mode, khoá và enum YAML trong policy, tên file
artifact, lệnh OfficeCLI, và tên phần tử OOXML.
