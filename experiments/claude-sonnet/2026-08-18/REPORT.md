# DOCX skills — cải tiến và eval Claude Sonnet (2026-08-18)

## Kết luận

Hai skill đã chuyển từ trạng thái có thể **PASS sai** sang trạng thái phát hiện đúng các lỗi
định dạng quan trọng đã nêu: spacing/indent/numbering/font/color của heading, boolean OOXML,
template malformed, clustering thoái hoá, schema không có bằng chứng, và heading level rơi về
body style.

Writer vẫn là phần chắc nhất. Fixture styled tạo DOCX đẹp và qua gate. Fixture direct-formatted
tạo artifact nhìn tốt ở phần lớn trang nhưng bị từ chối đúng vì `\tag` và, sau live eval, vì
Header3 bị flatten. Hệ thống chưa production-ready cho mọi template: hiện nó đã **fail safe**
trên các khoảng trống này, nhưng chưa tự sinh mapping generic cho mọi block kind.

## Những thay đổi đã thực hiện

### Skill phân tích template

- `survey.py` thêm lexical preflight cho `w:sz` phân số và styleId trùng; dừng trước khi đốt
  thời gian đo.
- Thêm clustering preflight: từ 20 cụm có chữ trở lên, singleton ratio từ 85% bị phân loại
  `DEGENERATE-CLUSTERING` và compiler từ chối.
- `verdict.py` không còn chỉ so `size/bold/italic/align`. Nó so spacing, line rule, alignment,
  indent/hanging/first-line/right indent, pagination keeps, numbering, ba font slot, size,
  bold/italic, color, underline, strike, caps/smallCaps; đồng thời xử lý alias và font có dấu
  cách.
- `compile_map.py` dùng cùng parser verdict, cho `restyle[]` của style có sẵn giữ font và
  numbering đã đo; role style mới vẫn không được tự mang font/numbering.
- Map fixture được compile lại; `characterize.py` bỏ ngày sinh map khỏi semantic comparison
  nhưng vẫn kiểm stamp đầy đủ.

### Skill build và gate

- Boolean OOXML đọc đúng `w:val="0|false|off"` là tắt; strike gate không còn đếm sự hiện diện
  của element như giá trị hiển thị.
- Schema validator có bốn trạng thái: exit 0 nhưng không có output là `SKIP/LIMITED`, không
  còn bị gọi là document FAIL.
- Gate mới so effective heading formatting giữa template và output: spacing, line rule,
  indent, hanging indent, numbering, fonts, size, bold/italic, color, pagination.
- Gate mới bắt typed number cộng style `numPr` gây đánh số đôi.
- Heading gate bắt **partial fallback**: Heading1/2 đúng không còn che Header3 đã rơi về body.
- Fallback phi-heading (`CodeBlock`, `ListItem`, ...) được đưa vào TALLY dưới dạng WARN thay vì
  chỉ nằm trong `build.log`.
- Agent và skill hướng dẫn zoom trực tiếp từng trang bằng `officecli ... screenshot --page N`,
  tránh tạo crop script tạm rồi bị permission policy chặn.

### Eval harness

- Unit test cho full verdict vocabulary, boolean OOXML, partial heading fallback và block-kind
  warning.
- B10 được sửa để kiểm đúng tập cluster ID trong `evidence/pick.json`; compiled map cố ý chỉ
  mang executable data nên không thể dùng `len(styles) + len(map.skipped)`.
- Baseline build được cập nhật sau khi đọc từng drift.

## Live eval bằng agent `docx`, model Sonnet

CLI xác nhận cả ba phiên dùng `claude-sonnet-5`.

| Task | Thời gian | Agent verdict | Chấm máy | Đánh giá artifact |
|---|---:|---|---:|---|
| eval-0 styled build | 199 giây | `GATE PASS`, 23 OK / 3 WARN / 0 SKIP / 0 FAIL | 16/16 | Trang nội dung sạch; heading đen/đậm đúng template; equation và table không vỡ. Trang 1 trắng đúng WARN section trống. |
| eval-1 direct-format build | 114 giây | Ban đầu: REJECT vì `\tag`; gate mới: 22 OK / 2 WARN / 0 SKIP / 2 FAIL | 16/16 cấu trúc | Title/front matter, hanging numbering, bullet và equation nhìn tốt. Không được giao: Header3 rơi về body và hai `\tag` còn literal trong OOXML. |
| eval-2 analyze-only | 522 giây | `DIRECT-FORMATTED`, `truthful=false`, `map_required=true`, `UNVERIFIED` | 10/10 | Preflight sạch: 21 cụm có chữ, 10 singleton (47.6%). Sinh map, contract và evidence; không build khi không có content corpus. |

### Eval 0

- Agent gọi đúng shipped build script và dùng map cạnh template.
- Báo trung thực ba WARN: 1/2 section trống, typography coverage 3→2, một caption bracketed
  không có ảnh.
- Contact sheet quá cao nên agent chỉ thấy bố cục tổng thể. Kiểm tra độc lập các trang 1, 2,
  5, 15, 30 xác nhận trang 2/5/15 đẹp và trang trắng là thật, không phải lỗi render.
- Deliverable: `eval-0-build-styled/outputs/out.docx`.

### Eval 1

- Agent không route quanh gate và nói rõ `out.docx` chỉ là diagnostic artifact.
- Live run lộ một lỗi gate mới: build log đã nói `Header3`, `ListItem`, `CodeBlock` fallback,
  nhưng tally cũ vẫn cho heading OK. Gate hiện tại sửa điều này thành Header3 FAIL và
  CodeBlock/ListItem WARN.
- Ảnh trang 1/2/4/7 cho thấy front matter và phần lớn hierarchy đẹp; tuy nhiên appearance tốt
  ở vài trang không thay thế semantic style coverage.
- Diagnostic artifact: `eval-1-direct-format/outputs/out.docx`.

### Eval 2

- Agent qua lexical/clustering preflight, đọc evidence và viết `pick.json`, sau đó compile map
  và contract bằng shipped compiler.
- Verdict mới lật đúng lỗi mà bộ bốn property cũ bỏ qua: named heading styles bị chính paragraph
  của chúng mâu thuẫn; map restyle `heading 1/2/3` và `List Paragraph`.
- Giới hạn quan trọng được agent nói đúng: title selector trên template round-trip chạm `Mục
  lục`, không chạm title direct-formatted đã đo. Không có content corpus nên đây chỉ là giả
  thuyết. 10/10 là mức **mechanical completeness**, không phải chứng nhận semantic mapping.
- Artifacts: `eval-2-analyze/outputs/template.map.json`, `template.contract.md`, và
  `template.evidence/`.

## Regression cuối

- Skill validation: cả hai `SKILL.md` hợp lệ.
- Unit suite: tất cả pass.
- Characterize: 3/3 fixture tái tạo oracle.
- Mutation validator: 19 CAUGHT, 1 WAIVED, 0 MISSED/OVER-REJECTED, 0 drifted.
- Build regression: 3/3 khớp baseline:
  - `test`: PASS — 23/3/0/0.
  - `style`: PASS — 23/3/0/0.
  - `no_style`: REJECT — 22/2/0/2, đúng hai FAIL Header3 fallback và `\tag`.

## Backlog production + generic

### P0 — block-kind coverage phải được giải quyết ở compile time

Khi có content corpus, compiler nên lập census mọi Pandoc block kind và yêu cầu mỗi
`HeaderN`, `ListItem`, `CodeBlock`, caption... có role, `blockStyles`, built-in style hợp lệ,
hoặc waiver có lý do. Gate hiện bắt được hậu quả, nhưng production nên từ chối map trước build.

### P0 — sinh hierarchy role khi template thiếu Heading level

Template có Heading1/2 nhưng content có Header3 là trường hợp generic. Không nên tự map
Header3 về Heading2. Cần policy tạo role style mới từ evidence gần nhất và scale/indent được
khai báo, hoặc yêu cầu reviewer chọn cluster; lựa chọn phải được content dry-run kiểm chứng.

### P1 — hỗ trợ equation number thay vì chỉ từ chối `\tag`

Hoặc chuyển `\tag{n}` thành OMML equation + run số/cell phải, hoặc source preflight dừng trước
build với fix-it rõ. Trạng thái hiện tại an toàn nhưng chưa đủ tính năng cho manuscript.

### P1 — placement theo section

Writer hiện nối mọi block vào cuối body; template nhiều section có thể để section đầu trắng.
Cần role/anchor cho section placement, không chỉ giữ nguyên `sectPr`.

### P1 — visual audit thích ứng

Contact sheet toàn tài liệu có thể cao 55,897 px và bị preview nén còn 49 px bề ngang. Agent
nên tự lấy page count, chọn first/content-heading/table/equation/last page, render từng trang,
và ghi chính xác trang đã xem. Có thể tự động cảnh báo trang quá thưa hoặc orphan heading,
nhưng không nên gọi đó là chứng minh thẩm mỹ hoàn chỉnh.

### P2 — list/code và numbering fidelity

- Tạo generic role cho list/code khi template không định nghĩa style tương ứng.
- Điều tra WARN `List Paragraph` numId template 7 → output 10: có thể chỉ là renumbered abstract
  id nhưng gate hiện so id thay vì numbering semantics.
- Thay typography coverage count đơn giản bằng coverage theo role cần thiết; giảm số cỡ chữ có
  thể hoàn toàn hợp lệ nếu front matter không xuất hiện.

## Verdict cuối

Chưa “gần hoàn hảo”. Trên template styled, pipeline hiện cho kết quả đẹp và có kiểm chứng tốt.
Trên template direct-formatted/thiếu hierarchy, pipeline đã tiến một bước quan trọng: không còn
PASS nhầm, nhưng vẫn cần P0 block census + hierarchy synthesis trước khi gọi là generic và
production-ready.
