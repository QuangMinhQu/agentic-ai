# DOCX Fidelity V3 — Agent-native implementation plan

Trạng thái: `IMPLEMENTED — DOCUMENTATION/WORKFLOW COMPLETE; RUNTIME QUALIFICATION ENVIRONMENT-GATED`
Cập nhật: 2026-08-19  
Nhánh tham chiếu hiện tại: `feat/docx-fidelity-v2`  
V2 checkpoint gần nhất: `f3e3ee6`

## 0.3 Implementation record (2026-08-19)

The V3 production workflow is now implemented in the two Markdown-only skill packages and the
DOCX coordinator. V1 skill-local scripts and stale V1 references were archived under
`experiments/retired-scripts/docx-v1-skill-legacy/`; the root `docx_fidelity_v2/` package remains
the rollback/formal bridge.

The initial style compatibility run is recorded in `experiments/docx-fidelity-v3/style-compat/`.
It produced a Markdown profile and group-level content plan but correctly stopped before mutation:
the environment has no OfficeCLI screenshot backend, required slot rehearsals cannot reach visual
acceptance, and the fixture supplies figure placeholders without image assets. Its `qa-report.md`
therefore records `REJECT`, not a fabricated `QA VERIFIED` claim. Complete runtime qualification,
multi-section/holdout execution, and retirement decisions remain gated on that evidence.

## 0. Quyết định kiến trúc

V3 sẽ xây lại hai skill DOCX theo mô hình **agent-native**:

- toàn bộ chỉ dẫn, quyết định semantic, template profile, content plan, build plan và QA report
  đều là Markdown;
- agent đọc tài liệu như con người, quyết định content group, semantic role và insertion slot;
- OfficeCLI MCP là đường thực thi ưu tiên; `officecli` command là fallback tương đương;
- Pandoc là bộ phân tích tùy chọn, không phải DOCX writer và không phải dependency mặc định;
- template được coi là một **scaffold sống** để chỉnh sửa trên bản sao, không phải vật liệu phải tái
  dựng toàn bộ trước mỗi build;
- không có project-specific Python, JavaScript, Lua hoặc PowerShell trong workflow V3;
- V2 được đóng băng làm benchmark và đường chứng minh formal cho tới khi V3 đạt Definition of
  Done. Không xóa hoặc sửa V2 trong các milestone đầu.

Đây không phải kế hoạch dịch từng script V2 sang văn xuôi. V3 thay đổi đơn vị tư duy từ
`block → recipe → operation` thành:

```text
template scaffold + content intent
              ↓
physical sections + semantic slots + preserved regions
              ↓
content groups + exceptions
              ↓
reviewed placement plan
              ↓
OfficeCLI mutation on a copy
              ↓
readback + render + visual audit
```

### 0.1. Các quyết định đã khóa

| Câu hỏi | Quyết định V3 |
|---|---|
| Một heading có phải một Word section không? | Không. Heading tạo semantic hierarchy; Word section là cấu trúc layout vật lý. |
| Có review từng paragraph không? | Không mặc định. Review theo content group; chỉ exception và component đặc biệt xuống cấp block. |
| Có tái dựng toàn bộ template để qualify không? | Không mặc định. V3 dùng slot rehearsal trên bản sao; V2 self-reconstruction vẫn là formal benchmark. |
| Có tạo standalone JSON artifact không? | Không. JSON chỉ được phép nằm trong fenced block của Markdown hoặc tồn tại tạm trong MCP/tool response. |
| Có dùng Pandoc để ghi DOCX không? | Không. Pandoc chỉ inspect/normalize content khi OfficeCLI Markdown subset không đủ. |
| Có tự bỏ equation/component không hỗ trợ không? | Không. Phải `UNSUPPORTED` hoặc có compatibility transform được người dùng cho phép và ghi rõ. |
| Có từ chối mọi multi-section template không? | Không. Chỉ từ chối khi không xác định được stable slot/anchor hoặc không bảo toàn được section semantics. |
| Có thể gọi kết quả là formally verified không? | Chỉ khi có exhaustive machine comparison từ OfficeCLI hoặc V2. V3 thuần Markdown ban đầu chỉ được gọi `QA VERIFIED`. |
| Có bắt người dùng duyệt request ở mọi lần chạy không? | Không. Chỉ dừng xin duyệt khi có semantic rewrite, loại nội dung, chọn nhầm slot có thể đổi nghĩa, hoặc yêu cầu mâu thuẫn. |

### 0.2. Baseline V2 mà V3 phải vượt hoặc giải thích được

| Case hiện tại | Bằng chứng V2 | Ý nghĩa đối với V3 |
|---|---|---|
| `style` self-reconstruction | `PASS`, 1.191 operations, 4.067 machine gates, visual accepted | Formal benchmark; V3 không được tự nhận bằng chứng tương đương nếu chỉ sample/read visual |
| `style + style_noidung.compat` | `PASS`, 78/78 bindings, 443 operations, 2.246 gates, 14,449 s | Vertical slice đầu tiên của scaffold build |
| `style + style_noidung` | `UNSUPPORTED`, 16 equation-bearing blocks, zero operations | Kiểm no-silent-loss và compatibility workflow |
| `no_style + no_style_noidung` | `UNSUPPORTED` vì component/recipe gaps | Fixture mở rộng list/code/blockquote/table |
| `test + test_noidung` | `UNSUPPORTED`: 2 sections, `bookmarkEnd`, `widowControl`, equations | Fixture chứng minh V3 tách placement khỏi các capability gap khác |
| V2 regression | 52/52 tests PASS; V1 regression PASS | Guardrail trong suốt migration |

V3 không cần tạo cùng số gate hoặc operation. Nó phải giảm ceremony và tăng khả năng suy luận mà
không che giấu sự khác biệt về assurance. Nếu output khác V2, plan/QA phải phân loại khác biệt là
semantic improvement, expected scaffold preservation, unsupported gap hoặc regression.

## 1. Đặt lại bài toán

### 1.1. Bài toán thật

Đầu vào không chỉ là `template.docx + content.md`. Agent phải giải đồng thời bốn bài toán:

1. **Hiểu template**: đâu là cover, main body, reference area, appendix, TOC, field, header/footer,
   section break và exemplar định dạng.
2. **Hiểu content**: đâu là front matter, manuscript, references, appendix; heading nào là hierarchy,
   paragraph nào là abstract/caption/body; component nào cần giữ nguyên nghĩa.
3. **Đặt content đúng chỗ**: semantic group phải đi vào đúng template slot mà không phá section,
   field hoặc preserved region.
4. **Chứng minh đầu ra**: file mở được chưa đủ; structure, semantics, formatting và visual đều phải
   được readback/review.

V2 giải mạnh bài toán 4 nhưng buộc bài toán 1–3 đi qua nhiều schema và compiler. V3 ưu tiên khả
năng suy luận của agent ở bài toán 1–3, đồng thời giữ OfficeCLI làm nguồn sự thật kỹ thuật.

### 1.2. Điều V3 không cố làm

V3 không nhằm:

- biến Markdown thành ngôn ngữ lập trình khác;
- nhét toàn bộ OfficeCLI dump vào một file `.md` để gọi đó là tài liệu;
- đạt byte-identical DOCX;
- tự đoán typography khi template không có exemplar;
- tự viết lại nội dung có ý nghĩa chỉ để làm template pass;
- map cứng `#` thành title, `##` thành Heading 2 hoặc mỗi heading thành một trang/section;
- thay thế formal verifier bằng một lời tuyên bố visual chung chung;
- xóa V1/V2 trước khi V3 chứng minh được giá trị trên corpus và holdout.

### 1.3. Tiêu chí giá trị

V3 chỉ đáng triển khai nếu đồng thời đạt bốn giá trị:

- **Dễ hiểu**: một agent mới đọc Markdown artifact có thể biết vì sao nội dung được đặt và định
  dạng như vậy.
- **Thích ứng**: template khác không cần sửa code; agent chọn pattern/slot dựa trên evidence.
- **An toàn**: original không bị sửa, preserved region không bị phá, unsupported không bị nuốt.
- **Đủ kiểm chứng**: OfficeCLI readback và render cung cấp bằng chứng cụ thể cho mọi claim bàn giao.

## 2. Mục tiêu và Definition of Success

### 2.1. Mục tiêu chức năng

- Phân tích một DOCX template thành `template-profile.md` có physical sections, semantic slots,
  preserved regions, exemplars và support boundary.
- Phân tích content thành cây heading và các semantic content group.
- Ánh xạ `content group → template slot` bằng phán đoán của agent, có lý do ghi lại.
- Chỉnh sửa một bản sao của template bằng OfficeCLI MCP/cmd, ưu tiên clone exemplar và stable
  anchor thay vì tự dựng format từ trí nhớ.
- Hỗ trợ template một hoặc nhiều Word section khi xác định được placement rõ ràng.
- Hỗ trợ content phổ biến: title, author, affiliation, abstract, keywords, heading, body, list,
  rectangular table, caption, reference và appendix trong phạm vi template có exemplar.
- Bảo toàn header/footer, section properties, fields, TOC, bookmarks, numbering, styles, theme,
  relationships và media không thuộc vùng thay thế.
- Tạo `qa-report.md` ghi từng gate, evidence, lỗi đã sửa và mức claim cuối.

### 2.2. Mục tiêu vận hành

- Hai skill không có thư mục `scripts/` trong V3 package.
- Main `SKILL.md` ngắn, điều hướng theo progressive disclosure tới các file Markdown chuyên biệt.
- MCP-first, help-first, named/stable-address-first, atomic-batch-first.
- Số quyết định semantic tỉ lệ với số nhóm/ngoại lệ, không tỉ lệ trực tiếp với số paragraph.
- Một build thông thường dùng tối đa 1–3 mutation batch lớn, không mở/đóng DOCX cho từng block.
- Mọi lệnh làm thay đổi tài liệu phải xuất phát từ `build-plan.md` đã hoàn chỉnh.

### 2.3. Mức chứng minh

V3 dùng ba mức rõ ràng:

| Mức | Ý nghĩa | Được phép bàn giao |
|---|---|---|
| `PROFILED` | Template đã được inspect và có slot/exemplar model, chưa rehearsal | Không |
| `QA VERIFIED` | Mutation, schema, structure, semantics, representative formatting và visual audit đều PASS | Có, kèm giới hạn đã ghi |
| `FORMALLY VERIFIED` | Có exhaustive machine comparison trên critical scope bằng OfficeCLI native hoặc V2 verifier | Có, mức bằng chứng cao nhất |

`QA VERIFIED` không được diễn đạt như exhaustive proof. `FORMALLY VERIFIED` không được tự gán chỉ
vì `validate` hoặc screenshot đẹp.

## 3. Triết lý thiết kế skill

### 3.1. Agent quyết định ý nghĩa, OfficeCLI quyết định sự thật kỹ thuật

Agent quyết định:

- đoạn nào là title, abstract, caption, reference hoặc body;
- heading nào mở/đóng một semantic group;
- template region nào là cover, main body, appendix hoặc preserved;
- content group nào đi vào slot nào;
- khi nào cần gộp/tách group;
- visual output có chấp nhận được không.

OfficeCLI quyết định:

- tài liệu thực sự có bao nhiêu section, paragraph, table, field, bookmark và relationship;
- path/ID/property nào tồn tại;
- element/property nào add/set/get/query được;
- mutation có hợp lệ không;
- readback sau mutation là gì;
- render thực tế trông như thế nào.

### 3.2. Template-as-scaffold

V3 luôn bắt đầu từ một bản sao của template. Nó giữ nguyên phần đã đúng và chỉ thay vùng đã được
đánh dấu editable. Lợi ích:

- multi-section, header/footer, field và theme tồn tại sẵn;
- giảm số operation và khả năng drift;
- phù hợp với cách con người dùng template;
- qualification kiểm đúng thao tác giao hàng: thay/chèn nội dung vào slot.

Tạo blank DOCX rồi reconstruct chỉ dùng cho test formal hoặc template thật sự không có scaffold.

### 3.3. Group-first, exception-second

Một content group có default role/slot. Ví dụ toàn bộ paragraph dưới `3. Phương pháp` mặc định là
body trong `main-body`. Chỉ các block caption, table, quote, equation hoặc paragraph có semantics
khác mới là exception.

Không tạo 78 quyết định lặp lại nếu 49 body paragraph cùng một quy tắc có thể được review một lần.

### 3.4. Stable addressing trước mutation

Thứ tự ưu tiên anchor:

1. bookmark có tên duy nhất;
2. stable `paraId` do OfficeCLI readback;
3. element có role/text signature duy nhất và đã xác nhận;
4. bookmark V3 được tạo trên bản sao trước mutation;
5. numeric index chỉ dùng trong một batch khi cấu trúc trước đó không thay đổi.

Sau một mutation làm đổi thứ tự body, không được tiếp tục dùng index cũ nếu chưa re-query.

### 3.5. Help-first, không bịa capability

Khi không chắc element, property, enum, path hoặc readback:

```bash
officecli help docx
officecli help docx <element>
officecli help docx <verb> <element>
```

Nếu typed DOM không làm được, mới xem `dump`, rồi `raw/raw-set`. Raw fallback phải có lý do,
bounded target, readback và visual check. Không dùng raw để lách một lỗi semantic.

### 3.6. Không silent fallback và không silent content loss

- Không có recipe/exemplar phù hợp: `UNSUPPORTED`, không dùng Normal/body cho tiện.
- Không biết slot: dừng trước mutation.
- Equation không có exemplar: giữ nguyên content và báo unsupported; chỉ tạo compatibility variant
  khi người dùng cho phép.
- Block không render được: ghi rõ transform/omission proposal và xin duyệt nếu nó đổi nghĩa.
- Component được loại khỏi một compatibility fixture phải được liệt kê trong content plan.

### 3.7. QA là vòng lặp đóng

Chu trình bắt buộc:

```text
inspect → plan → mutate → readback → render → audit → fix → re-check
```

`validate PASS` chỉ chứng minh OOXML hợp lệ. `view issues` chỉ chứng minh một tập issue được phát
hiện. Visual review vẫn độc lập và bắt buộc cho `QA VERIFIED`.

### 3.8. Không sao chép máy móc skill PowerPoint

V3 học cấu trúc workflow, progressive disclosure, help-first, pattern library và adversarial QA.
V3 không sao chép các rule mang tính slide như font floor 18pt, card variety, motion hoặc bắt buộc
user approve mọi request. DOCX cần fidelity theo template, document hierarchy, pagination, field
và print layout thay cho presentation design rules.

## 4. Toolchain và ranh giới quyền lực

### 4.1. Công cụ được phép

| Công cụ | Vai trò |
|---|---|
| OfficeCLI MCP | Đường ưu tiên để inspect, mutate, validate, readback và render |
| `officecli` cmd | Fallback khi MCP không có hoặc command dài cần chạy trực tiếp |
| Pandoc cmd | Inspect/normalize Markdown phức tạp; không ghi DOCX giao hàng |
| Filesystem primitives | `cp`, `mkdir`, checksum, liệt kê file; không đọc/ghi OOXML semantics |
| Markdown files | Contract, profile, content plan, build plan, run log và QA evidence |

### 4.2. Công cụ không được phép trong V3 workflow

- project-specific Python/Node/Lua/PowerShell scripts;
- `python-docx`, LibreOffice writer/converter hoặc Word automation;
- Pandoc DOCX writer;
- sửa ZIP/XML bằng công cụ ngoài OfficeCLI;
- standalone JSON artifact làm source of truth;
- thao tác DOCX không được ghi trong build plan/run log;
- post-build manual edit sau QA mà không chạy lại gate.

V2 scripts vẫn tồn tại ngoài V3 workflow để regression/formal comparison cho tới migration cuối.

### 4.3. MCP-first policy

- Nếu OfficeCLI MCP khả dụng, dùng MCP để tránh shell escaping và giữ response có cấu trúc.
- Nếu MCP không khả dụng, dùng cùng command qua CLI; hành vi và gate không đổi.
- Mọi command quan trọng phải được ghi lại dạng dễ đọc trong `run-log.md` hoặc phần execution của
  `build-plan.md`; không cần chép toàn bộ JSON response, chỉ evidence phục vụ quyết định/gate.
- Ba mutation trở lên trên cùng file nên dùng `batch`; một item lỗi phải rollback toàn batch.

### 4.4. Pandoc decision policy

Không dùng Pandoc khi:

- Markdown nằm trong subset OfficeCLI hỗ trợ;
- agent có thể đọc heading/body/list/table rõ ràng;
- không cần kiểm inline AST phức tạp.

Dùng Pandoc chỉ khi:

- cần phân biệt inline/display math, citation, nested inline hoặc raw block;
- cần canonical outline/text từ Markdown không chuẩn;
- cần kiểm component nào sẽ bị OfficeCLI Markdown importer làm mất;
- input text cần chuyển về Markdown trước khi lập content plan.

Nếu dùng, Pandoc chỉ tạo evidence tạm hoặc một Markdown normalized được review. Không dùng
`pandoc -o output.docx`.

## 5. Domain model V3

### 5.1. Physical section

Word section là vùng layout vật lý do `sectPr`/section break định nghĩa. Profile phải ghi:

- section index và break type;
- carrier paragraph hoặc final body section;
- page size/orientation/margins/columns;
- header/footer refs và first/even-page behavior;
- page numbering và start value nếu có;
- semantic interpretation do agent đặt, ví dụ `cover`, `main`, `appendix-landscape`.

Physical section không được suy ra từ heading.

### 5.2. Semantic content group

Một group là đơn vị nội dung có mục đích chung:

- `front-matter`;
- `abstract`;
- `main-manuscript`;
- `references`;
- `appendix`;
- group domain-specific khác.

Group có:

- boundary bằng heading/text/content order;
- default role policy;
- target slot;
- child groups;
- exception list;
- transform/omission policy;
- review basis.

### 5.3. Template slot

Slot là vùng editable có stable start/end anchor và section membership. Mỗi slot ghi:

- ID semantic, ví dụ `title-area`, `main-body`, `references`;
- section vật lý;
- start/end anchor;
- insertion mode: `replace`, `append-before`, `append-after`, `fill-placeholder`;
- component kinds cho phép;
- exemplar mặc định và exception exemplars;
- preserved neighbors;
- rehearsal status.

### 5.4. Preserved region

Vùng không được chỉnh trừ khi request nói rõ:

- cover ornament/logo;
- TOC/field result;
- header/footer;
- watermark;
- section break;
- fixed legal text;
- form/signature region;
- media/relationship không thuộc slot.

Profile phải có lý do preserve và readback check tương ứng.

### 5.5. Exemplar/recipe

Exemplar là element thật trong template. Recipe ưu tiên một trong hai dạng:

1. **clone recipe**: `add --from <stable exemplar path>` rồi thay content;
2. **measured recipe**: add element typed và set property đã readback từ exemplar.

Clone recipe ưu tiên khi element có nhiều direct/run/cell formatting. Measured recipe ưu tiên khi
clone mang theo text, bookmark, field hoặc relationship không được nhân đôi.

### 5.6. Exception

Exception là block/component không dùng default group policy, ví dụ:

- caption giữa body paragraphs;
- table cần exemplar riêng;
- paragraph abstract italic;
- reference có hanging indent;
- equation;
- picture và caption pair;
- code block/blockquote.

Exception phải có role, exemplar, placement và review basis riêng, nhưng không bắt các block bình
thường phải lặp lại evidence.

## 6. Markdown artifacts và contract

### 6.1. Nguyên tắc chung

- Markdown là source of truth cho quyết định; DOCX là binary output.
- Mỗi artifact có heading cố định, trạng thái, input identity và last-updated.
- Bảng dùng cho inventory/mapping; prose dùng cho reasoning; code fence dùng cho command/batch.
- Không đưa raw XML hoặc dump hàng nghìn dòng vào profile. Lưu command/path để tái lấy khi cần.
- JSON batch được phép trong fenced block nhưng không tạo file `.json` riêng.
- Link tới input/output phải là relative path trong artifact để agent khác mở được.

### 6.2. `request.md`

Các mục bắt buộc:

- prompt/yêu cầu gốc;
- mục tiêu đầu ra và người đọc;
- template/content được phép dùng;
- quy tắc giữ nội dung;
- cho phép/không cho phép rewrite, omission, research;
- mức fidelity mong muốn;
- output path;
- ambiguity cần quyết định.

Không bắt buộc user duyệt lại nếu yêu cầu đã rõ và không có semantic mutation. Nếu cần bỏ equation,
gộp section có thể đổi nghĩa hoặc chọn giữa hai template slot hợp lý ngang nhau, request phải ghi
quyết định của user trước mutation.

### 6.3. `template-profile.md`

Cấu trúc tối thiểu:

```markdown
# Template profile

Status: PROFILED | QUALIFIED | UNSUPPORTED
Template: ../inputs/template.docx
OfficeCLI version: ...

## Structural inventory
## Physical sections
## Preserved regions
## Semantic slots
## Role exemplars
## Component support matrix
## Raw fallbacks
## Slot rehearsal evidence
## Known limitations
## Qualification verdict
```

Mỗi slot và exemplar phải có path/anchor, evidence và reason; không được chỉ ghi tên style.

### 6.4. `content-plan.md`

Cấu trúc tối thiểu:

```markdown
# Content plan

Content: ../inputs/content.md

## Content outline
## Semantic groups
## Group-to-slot mapping
## Default role policy
## Exceptions
## Unsupported components
## Approved transformations
## Coverage check
```

Coverage được chứng minh bằng boundary/order và exception list. Không yêu cầu một JSON row cho
mỗi paragraph nếu group policy đã bao phủ rõ.

### 6.5. `build-plan.md`

Cấu trúc tối thiểu:

```markdown
# Build plan

Status: PLANNED | EXECUTING | EXECUTED | REJECTED

## Inputs and output
## Preconditions
## Preserved invariants
## Anchors
## Ordered mutation phases
## OfficeCLI batches
## Expected readback
## Rollback/retry rule
## Execution result
```

Plan phải cho agent khác biết mutation nào diễn ra trước, selector nào vẫn ổn định sau mutation và
khi nào cần re-query. Không cần chép operation cho mọi run nếu dùng Markdown importer/clone recipe.

### 6.6. `run-log.md`

Ghi ngắn gọn:

- command/MCP action quan trọng;
- timestamp hoặc sequence;
- output path/ID/paraId nhận được;
- warning/error và cách xử lý;
- batch commit/rollback;
- mọi deviation so với build plan.

Không biến run log thành stdout dump. Evidence lớn được tái lấy bằng command đã ghi.

### 6.7. `qa-report.md`

Mỗi gate ghi `PASS`, `REJECT`, `UNSUPPORTED` hoặc `NOT RUN`; kèm command/evidence và issue đã sửa.
Cuối report phải có:

- delivery claim (`QA VERIFIED`, `FORMALLY VERIFIED` hoặc không đủ điều kiện bàn giao);
- giới hạn còn lại;
- số trang/section;
- visual review status;
- output link;
- original input unchanged confirmation.

## 7. Thiết kế hai skill V3

### 7.1. `analyzing-docx-template`

Đề xuất package:

```text
.claude/skills/analyzing-docx-template/
├── SKILL.md
├── RULE.md
└── references/
    ├── officecli-inspection.md
    ├── template-model.md
    ├── document-patterns.md
    ├── slot-and-anchor-design.md
    └── qualification-gates.md
```

Vai trò từng file:

- `SKILL.md`: trigger, outcome, workflow 8–10 bước, routing tới reference và refusal boundary.
- `RULE.md`: template-first, original immutable, help-first, stable anchor, no silent fallback,
  evidence/claim vocabulary.
- `officecli-inspection.md`: các command `view/get/query/help/dump/raw` và cách đọc kết quả.
- `template-model.md`: physical section, slot, preserved region, exemplar và profile contract.
- `document-patterns.md`: academic paper, report có cover, thesis, form, multi-section,
  landscape appendix; pattern là gợi ý chứ không auto classification.
- `slot-and-anchor-design.md`: cách chọn bookmark/paraId/text signature, replace/append/fill mode,
  duplicate-anchor handling.
- `qualification-gates.md`: slot rehearsal, structural/visual checks, verdict rules.

Output duy nhất của skill là `template-profile.md` cùng rehearsal DOCX/contact sheet trong workdir;
không sinh JSON profile.

### 7.2. `building-docx-from-template`

Đề xuất package:

```text
.claude/skills/building-docx-from-template/
├── SKILL.md
├── RULE.md
└── references/
    ├── input-normalization.md
    ├── content-grouping.md
    ├── placement-and-mutation.md
    ├── officecli-recipes.md
    ├── component-support.md
    └── qa-gates.md
```

Vai trò từng file:

- `SKILL.md`: workflow end-to-end và điều kiện bàn giao.
- `RULE.md`: content fidelity, template fidelity, immutable original, no silent loss, plan-before-write.
- `input-normalization.md`: OfficeCLI Markdown subset, Pandoc decision, content compatibility variant.
- `content-grouping.md`: heading tree, preamble, group boundary, default role và exception.
- `placement-and-mutation.md`: group-to-slot mapping, multi-section, stable anchors, mutation order.
- `officecli-recipes.md`: clone/add markdown/add typed elements, `--before/--after`, batch, save/readback.
- `component-support.md`: title/abstract/list/table/caption/reference/image/equation/code/blockquote/field.
- `qa-gates.md`: scope, schema, structure, semantics, formatting, visual, delivery claim.

Output gồm `content-plan.md`, `build-plan.md`, `run-log.md`, `qa-report.md` và DOCX bàn giao.

### 7.3. Quy tắc progressive disclosure

- Main skill đủ để agent biết bước kế tiếp nhưng không lặp toàn bộ reference.
- `RULE.md` luôn đọc trước mutation.
- Chỉ đọc reference component liên quan khi content/template chứa component đó.
- `qa-gates.md` luôn đọc trước bàn giao.
- Một rule bắt buộc chỉ có một authoritative home; nơi khác link tới, không copy rồi drift.
- Các caveat đã runtime-probe phải ghi cạnh recipe tương ứng, không chôn trong changelog.

## 8. Workflow của skill phân tích template

### Bước A0 — Intake và workspace

- Xác định đúng template, mục đích và output workdir.
- Không tự dùng file khác chỉ vì cùng thư mục.
- Ghi template identity, OfficeCLI version và request vào Markdown.
- Tạo bản sao rehearsal; original read-only.

### Bước A1 — Capability check

- Chạy `officecli help docx` và help cho element xuất hiện trong template.
- Xác nhận `add/set/get/query/remove`, `--from`, `--before/--after`, `batch`, `dump`, `raw` và
  screenshot path cần dùng.
- Ghi capability chỉ khi đã đọc help/runtime; không copy claim cũ từ V2.

### Bước A2 — Structural inventory

Tối thiểu chạy:

```bash
officecli view template.docx outline
officecli view template.docx stats --json
officecli query template.docx section --json
officecli query template.docx paragraph --json
officecli query template.docx table --json
officecli query template.docx field --json
officecli query template.docx bookmark --json
```

Query theo component thực tế; không dump toàn bộ nếu query hẹp đủ evidence.

### Bước A3 — Visual/semantic inspection

- Render contact sheet và representative pages.
- Đọc outline/text bên cạnh screenshot.
- Đặt tên semantic cho physical sections và template regions.
- Phân biệt heading thật với TOC cached result, cover title, running header và label trang trí.
- Ghi ambiguity thay vì ép một kết luận thiếu evidence.

### Bước A4 — Preserved-region map

- Đánh dấu fields/TOC/bookmarks/header/footer/logo/fixed legal text/section carriers.
- Với mỗi region, ghi stable path/anchor và gate chứng minh preservation.
- Một region không hiểu nhưng nằm ngoài target slot được preserve, không bị xóa để đơn giản hóa.
- Nếu editable slot chồng lên field/signature region không tách được, template là `UNSUPPORTED`.

### Bước A5 — Slot discovery

Agent xác định slot bằng content intent + structure + visual evidence. Mỗi slot cần:

- stable boundary;
- physical section;
- mutation mode;
- supported block kinds;
- neighboring preserved regions;
- fallback/refusal rule.

Không có default “toàn body là main”. Cover/front matter có thể nằm chung physical section nhưng
vẫn là slot khác.

### Bước A6 — Exemplar selection

- Chọn exemplar theo vai trò thật, không chỉ style name hoặc majority.
- Readback base/direct/effective formatting ở paragraph và representative runs/cells.
- Quyết định clone hay measured recipe.
- Kiểm exemplar có bookmark/field/picture relationship không được clone mù quáng.
- Heading level dùng outline semantics thật; reference/caption là explicit semantic role.

### Bước A7 — Support matrix

Cho từng component:

- `SUPPORTED`: có slot + exemplar + writer/readback path;
- `SUPPORTED WITH REVIEW`: có typed path nhưng semantic/visual exception cần review;
- `UNSUPPORTED`: thiếu exemplar/capability/anchor hoặc preservation không chứng minh được.

Multi-section tự nó không phải unsupported reason.

### Bước A8 — Slot rehearsal

Trên rehearsal copy:

1. cài anchor/bookmark tạm nếu cần;
2. thay/chèn sentinel content đại diện cho từng supported role;
3. clone ít nhất một repeated body/heading/table exemplar;
4. remove/replace đúng slot mà không chạm preserved region;
5. validate, query section/field/bookmark, readback format;
6. render và so với template;
7. rollback bằng cách bỏ rehearsal copy, không sửa original.

Qualification là per-slot: slot chưa rehearsal không được dùng để giao file dù slot khác đã pass.

### Bước A9 — Profile verdict

`QUALIFIED` chỉ khi mọi slot dự kiến dùng có stable anchors, rehearsal PASS, preservation PASS và
visual accepted. Các slot/component khác có thể vẫn unsupported nếu được ghi rõ.

## 9. Workflow của skill build DOCX

### Bước B0 — Read contract

- Đọc `request.md`, `template-profile.md`, content và relevant references.
- Xác nhận template profile là cho đúng file/version và target slots đã qualified.
- Nếu request yêu cầu component ngoài support matrix, dừng trước output mutation.

### Bước B1 — Normalize/inspect content

- Đọc Markdown trực tiếp.
- Dùng OfficeCLI Markdown subset mặc định.
- Nếu có advanced inline/math/raw/nested constructs, dùng Pandoc inspect và ghi kết quả vào content
  plan; không tự strip.
- Không sửa original content; compatibility variant là file mới và phải liệt kê transformation.

### Bước B2 — Content outline và grouping

Tạo heading tree và group theo thuật toán mục 10. Ghi:

- preamble/front matter;
- main manuscript boundaries;
- references/appendix boundaries;
- default role per group;
- special component exceptions;
- orphan blocks không thuộc group.

Một orphan block phải được gán/review hoặc declared unsupported; không tự rơi về body.

### Bước B3 — Group-to-slot mapping

Mỗi group có đúng một primary target slot. Child group thừa kế slot trừ khi exception ghi khác.
Nếu hai slot đều hợp lý và lựa chọn ảnh hưởng output đáng kể, xin user quyết định.

### Bước B4 — Compatibility gate

So content plan với support matrix:

- block kind;
- heading levels;
- table shape/column count;
- image availability;
- equation exemplar;
- list/numbering;
- reference/caption role;
- section/slot capacity;
- field/TOC expectation.

Gate thất bại phải tạo danh sách cụ thể. Không bắt đầu OfficeCLI mutation.

### Bước B5 — Build plan

Plan mutation theo thứ tự ít làm path drift nhất:

1. copy template;
2. open output;
3. query và xác nhận anchors;
4. cài V3 bookmarks nếu cần;
5. xử lý preserved/fixed regions không thay đổi;
6. remove replaceable content từ cuối về đầu;
7. insert front matter/special roles;
8. insert main Markdown group;
9. apply role/exception recipes;
10. insert tables/images/equations/captions/references;
11. verify anchors/sections;
12. save/close.

Expected readback phải được ghi trước execution.

### Bước B6 — Execute on copy

- Không overwrite template.
- Ưu tiên one resident session và atomic batches.
- `add --before/--after` dùng bookmark/paraId anchor.
- Sau batch cấu trúc, re-query IDs trước batch format nếu path có thể đổi.
- Warning được đọc và quyết định; không coi exit code 0 là đủ.
- Batch rollback phải được ghi trong run log; retry chỉ sau khi cập nhật plan/reason.

### Bước B7 — Independent readback

Không dùng dữ liệu vừa gửi cho writer làm evidence. Query output lại:

- section and header/footer refs;
- outline/heading levels;
- text/order/group boundaries;
- styles/effective font-size/spacing cho mỗi role exemplar và mọi exception;
- table dimensions/cell formats;
- field/bookmark/TOC inventory;
- media/picture count;
- no placeholder/sentinel content.

### Bước B8 — Render and visual audit

- Render mọi page hoặc contact sheet + representative full-size pages.
- So page order, blank pages, orphan heading, table wrapping, caption proximity, font fallback,
  clipped content, header/footer, page breaks và section transitions.
- Visual issue phải sửa rồi chạy lại structural/visual gate liên quan.
- Không accept screenshot chỉ vì file tồn tại.

### Bước B9 — Delivery

- Save/close trước khi tool ngoài đọc file.
- `qa-report.md` phải hoàn chỉnh.
- Bàn giao output, claim level, limitation và component transformation.
- Original template/content unchanged được xác nhận.

## 10. Thuật toán content grouping

### 10.1. Heading tree

- Heading mở một node semantic; body/list/table sau nó thuộc node đó cho tới heading cùng hoặc cao
  hơn.
- Heading level thấp hơn là child; level cao hơn hoặc bằng đóng các node cần thiết.
- Preamble trước heading đầu không tự là body; nó là ứng viên title/author/affiliation/abstract.
- Heading labels như `Tóm tắt`, `Abstract`, `Tài liệu tham khảo`, `References`, `Phụ lục` là semantic
  boundary candidate, không phải rule tuyệt đối; agent xác nhận theo nội dung.

### 10.2. Group formation

- Gộp các node cùng mục đích vào một group dù có nhiều heading.
- Không tách group chỉ vì heading mới nếu target slot và role policy không đổi.
- Một group mỏng có thể nhập group cha; việc gộp không được xóa heading semantics.
- Table/caption/image có thể là một compound exception nằm trong main group.
- References là group riêng khi template có recipe/slot riêng, dù cùng physical section với main.

### 10.3. Coverage

Content plan phải chứng minh:

- mọi top-level block nằm trong một group hoặc exception;
- mọi group có target slot;
- mọi visible component có recipe hoặc unsupported decision;
- mọi transformation có before/after description;
- không có content bị bỏ chỉ vì importer không hỗ trợ.

### 10.4. Review granularity

Review một lần cho:

- group boundary;
- default role;
- target slot;
- exemplar mapping.

Review riêng cho:

- title/abstract/keywords nếu selector mơ hồ;
- caption/reference;
- table shape;
- picture/equation;
- blockquote/code/raw content;
- block phá default policy.

## 11. Placement và multi-section

### 11.1. Nguyên tắc

- N Word sections không yêu cầu N content groups.
- N content groups không yêu cầu N Word sections.
- Slot là lớp ánh xạ giữa hai thế giới.
- Section break và carrier paragraph là preserved infrastructure trừ khi plan nói rõ.

### 11.2. Placement table bắt buộc

Ví dụ:

| Content group | Template slot | Physical section | Mode | Anchor |
|---|---|---:|---|---|
| front-matter | title-area | 1 | replace | bookmark `V3_Title` |
| abstract | abstract-area | 1 | replace | paraId `...` |
| manuscript | main-body | 2 | append-before | bookmark `V3_MainEnd` |
| references | main-body | 2 | append-before | bookmark `V3_MainEnd` |

### 11.3. Stable insertion procedure

1. Query section and paragraph IDs on output copy.
2. Resolve slot boundaries and compare with profile signatures.
3. Nếu profile anchor không còn tồn tại, stop; không fallback index.
4. Add V3 bookmark anchor nếu typed operation đã rehearsal.
5. Remove replaceable content from end boundary backward.
6. Add/import group `--before` end anchor hoặc `--after` start anchor.
7. Query section count, break type, geometry và header/footer refs ngay sau structural batch.

### 11.4. Multi-section refusal boundary

Multi-section template chỉ `UNSUPPORTED` khi:

- section carrier không address được ổn định;
- editable content và section break không tách được;
- slot boundary cắt ngang field/form/signature region;
- header/footer relationship phải đổi nhưng typed/raw path chưa rehearsal;
- output cần chuyển group giữa section nhưng layout semantics không xác định;
- section property critical không readback được.

`test` corpus có hai section nên là fixture bắt buộc cho Milestone 5, nhưng còn `bookmarkEnd`,
`widowControl` và equation content phải được xử lý như ba capability riêng, không gộp mọi lỗi thành
“multi-section”.

## 12. Mutation recipes

### 12.1. Clone exemplar

Ưu tiên:

```bash
officecli add output.docx /body --from '/body/p[@paraId=...]' \
  --before '/body/p[@paraId=ANCHOR]'
```

Sau đó set text/run cần thiết và query readback. Không clone exemplar chứa field/bookmark/picture
relationship nếu chưa có cleanup recipe.

### 12.2. Markdown group insertion

Khi group nằm trong OfficeCLI Markdown subset:

```bash
officecli add output.docx /body --type markdown \
  --prop src=work/main-manuscript.md \
  --before '/body/p[@paraId=ANCHOR]'
```

Phải runtime-probe rằng multi-block insertion tôn trọng `--before` và trả đủ path/ID để apply role
format. Nếu không, dùng add typed elements hoặc scratch-at-end + move theo stable IDs.

`work/main-manuscript.md` chỉ được tạo khi cần isolate một group; nó vẫn là Markdown artifact và
phải link về source boundaries, không phải bản rewrite bí mật.

### 12.3. Typed element insertion

Dùng cho title, abstract, caption, reference, image, equation, field và component cần recipe riêng.
Property luôn lấy từ profile/help/readback, không từ default nhớ lại.

### 12.4. Batch

Batch JSON được nhúng trong fenced `json` của build plan hoặc gửi trực tiếp qua MCP. Mỗi batch phải
có một mục đích atomic, ví dụ `replace-main-slot` hoặc `format-reference-group`. Không tạo batch
khổng lồ trộn destructive remove, raw fallback và visual-only tweak không liên quan.

### 12.5. Raw fallback

Chỉ dùng khi:

- typed DOM không biểu diễn được operation;
- target XML bounded và được inspect trước;
- replacement không dựa vào global wildcard mơ hồ;
- plan ghi xpath/part/action;
- validate + independent readback + render đều chạy sau đó.

Raw fallback chưa rehearsal làm template slot/component đó `UNSUPPORTED`.

## 13. Component support policy

### 13.1. Paragraph roles

- Title/author/affiliation/abstract/keywords/reference/caption phải là semantic decision.
- Body và heading có thể dùng group default nếu hierarchy rõ.
- Heading cần style + `outlineLvl`, không chỉ visual bold/size.
- Inline emphasis giữ trên run; không promote majority run formatting lên toàn paragraph.

### 13.2. Lists

- OfficeCLI Markdown/list typed API được probe cho ordered/unordered/nesting/restart.
- Template phải có list exemplar hoặc explicit numbering recipe.
- Không chuyển list thành body paragraphs chỉ để pass.

### 13.3. Tables

- Match theo semantic purpose và rectangular shape, không chỉ số cột.
- Clone table exemplar khi cell formatting phức tạp; không clone fixed data/bookmark.
- Readback tất cả header cells và representative body/exception cells.
- Merged/non-rectangular table chỉ supported sau targeted rehearsal.

### 13.4. Images và captions

- Ảnh phải tồn tại và được inspect.
- Kích thước/crop lấy từ request/exemplar, không đoán.
- Caption là exception gắn với asset và phải nằm gần asset sau render.
- Missing image không được silently biến thành caption-only nếu request cần hình thật.

### 13.5. Equations

- OfficeCLI có equation writer nhưng template cần exemplar hoặc policy typography rõ.
- Pandoc có thể giúp phát hiện Math AST; không tự bỏ math.
- `\tag{...}` và construct ngoài capability được ghi unsupported.
- Compatibility content phải giữ giải thích bằng prose chỉ khi user cho phép.

### 13.6. Fields, TOC và bookmarks

- Mặc định preserve existing field regions.
- Không hứa refresh page number nếu không có Word/Windows capability.
- Bookmark target cần readback sau khi heading/body đổi.
- Tạo bookmark V3 chỉ làm insertion anchor; đặt namespace rõ để không đụng `_Toc*`.
- `bookmarkEnd` span phức tạp phải được probe riêng, không coi point bookmark là tương đương.

### 13.7. Code block và blockquote

- OfficeCLI Markdown importer có typed expansion nhưng template vẫn cần exemplar/recipe.
- Nếu template không có semantic/visual pattern tương ứng, không fallback body.
- Pattern library có thể đề xuất bordered/shaded paragraph chỉ khi template evidence hỗ trợ.

## 14. Qualification V3

### 14.1. Vì sao đổi từ self-reconstruction sang slot rehearsal

V3 không tạo document từ blank; nó chỉnh template copy. Vì vậy rebuild toàn bộ template kiểm một
writer path khác với production path. Slot rehearsal kiểm trực tiếp:

- anchor có ổn định không;
- remove/insert có giữ section break không;
- clone/import có giữ format không;
- preserved region có còn không;
- readback/render có chấp nhận không.

### 14.2. Qualification scope

Qualification gắn với:

- template identity/version;
- OfficeCLI version;
- slot ID;
- supported component list;
- mutation recipes;
- render path và review date.

Một template có thể qualified cho `main-body` nhưng unsupported cho `appendix-landscape`.

### 14.3. Rehearsal fixture

Sentinel content phải bao phủ:

- paragraph ngắn/dài;
- heading levels được claim;
- inline emphasis;
- list nếu supported;
- table shape nếu supported;
- caption/reference;
- page overflow đủ tạo hơn một trang;
- component đặc biệt của slot.

Không dùng một dòng “Hello world” để qualify main manuscript slot.

### 14.4. Formal bridge với V2

Trong migration:

- V3 output có thể chạy qua V2 verifier khi input/profile tương thích;
- V2 result được ghi vào `qa-report.md` như external formal evidence;
- V3 skill không gọi V2 script trong production workflow;
- khi OfficeCLI có native `compare/score docx`, formal bridge chuyển sang OfficeCLI và V2 được retire.

## 15. QA gates V3

### Gate 0 — Scope/content integrity

- đúng request/template/content;
- original unchanged;
- mọi content group covered;
- transformations/omissions được phép;
- không placeholder/sentinel còn sót.

### Gate 1 — Capability/precondition

- đúng OfficeCLI version/profile;
- target slots qualified;
- anchors resolve uniquely;
- component support matrix đủ;
- không dùng untested raw fallback.

### Gate 2 — Execution integrity

- output là copy, không phải original;
- mutation khớp build plan;
- batch success/rollback rõ;
- warning đã review;
- save/close hoàn tất.

### Gate 3 — Schema/issues

```bash
officecli validate output.docx
officecli view output.docx issues --json
```

Schema error hoặc critical issue là `REJECT`.

### Gate 4 — Structural preservation

- section count/break/geometry;
- header/footer refs;
- fields/TOC/bookmarks;
- styles/numbering/theme presence;
- media/relationship inventory;
- no unexpected blank main section/page.

Các invariant được query theo profile; không dùng memory của agent.

### Gate 5 — Semantic structure

- outline hierarchy;
- text/order;
- group boundaries;
- title/abstract/caption/reference roles;
- list/table/image/equation placement;
- no body fallback.

### Gate 6 — Formatting readback

Exhaustive trên:

- mọi special role/exception;
- mọi heading;
- mọi table header;
- component có raw fallback.

Representative sampling trên repeated body paragraph trong `QA VERIFIED`; exhaustive per-run chỉ
claim khi OfficeCLI/V2 formal comparison đã chạy.

Critical readback gồm style, effective font slots, size, emphasis, alignment, spacing, indent,
outline/numbering, table/cell formatting và section placement theo component.

### Gate 7 — Visual audit

Render contact sheet và full-size representative pages; nếu số trang nhỏ, xem mọi trang full-size.
Checklist:

- title/author/abstract hierarchy;
- font fallback/caps/italic/bold;
- heading orphan/widow và page break;
- paragraph wrapping/line spacing;
- list indentation/numbering;
- table width/wrap/cell contrast;
- caption proximity;
- TOC/header/footer/page number;
- section transition/orientation;
- blank/cropped/overflow content;
- references hanging indent;
- visual consistency với template.

### Gate 8 — Delivery claim

- Gate 0–7 PASS → `QA VERIFIED`.
- Có exhaustive formal evidence thêm → `FORMALLY VERIFIED`.
- Gate không chạy được → không được mặc định PASS; ghi `NOT RUN` và hạ claim.
- `UNSUPPORTED` trước mutation không phải failure của agent; đó là support-boundary result.

## 16. Milestone triển khai

### Milestone 0 — Freeze và baseline

Trạng thái ban đầu: `PENDING`.

Công việc:

- tạo branch/worktree V3 từ checkpoint hiện tại;
- ghi SHA V1/V2 và baseline outputs;
- không sửa `.claude/skills/*/scripts` hoặc `docx_fidelity_v2/`;
- lưu kết quả V2 hiện có: 52/52 tests, `style` self PASS, `style_compat` PASS;
- xác định nơi đặt V3 work artifacts, tránh commit run output lớn.

Exit criteria:

- V1/V2 working tree reproducible;
- diff V3 không chứa thay đổi ngoài plan/skill Markdown;
- rollback path rõ.

### Milestone 1 — V3 contracts và skeleton

Công việc:

- tạo hai skill package Markdown theo mục 7;
- viết `RULE.md` và artifact templates;
- định nghĩa state/claim vocabulary;
- định nghĩa directory convention `inputs/work/output`;
- viết MCP-first/cmd-fallback policy;
- viết Pandoc decision policy.

Deliverables:

- main `SKILL.md` có routing hoàn chỉnh;
- năm artifact templates;
- không có script mới.

Exit criteria:

- agent mới có thể mô tả chính xác output của từng skill;
- không có rule bắt buộc mâu thuẫn/duplicate-authority;
- artifact Markdown đọc được mà không cần schema JSON.

### Milestone 2 — Template inspection skill

Công việc:

- hoàn thiện OfficeCLI inspection recipes;
- inventory physical sections/preserved regions;
- template pattern library;
- exemplar selection và clone-vs-measure decision;
- profile `style_format_template.docx` thành Markdown bằng V3.

Exit criteria:

- profile nhận đúng `style` có một section, TOC/fields/bookmarks/pictures/tables;
- phân biệt TOC cached headings với manuscript headings;
- nhận diện được main slot và preserved TOC region;
- profile không chứa generated per-paragraph JSON.

### Milestone 3 — Content grouping và compatibility

Công việc:

- triển khai workflow heading tree/content group trong skill text;
- lập `content-plan.md` cho `style_noidung.compat.md`;
- group-level review + exception review;
- lập plan refusal cho `style_noidung.md` có equations;
- probe OfficeCLI Markdown importer trên headings/body/list/table và inline variations.

Exit criteria:

- 78 blocks của compat được bao phủ bằng số quyết định nhỏ hơn đáng kể 78;
- title/abstract/reference/caption không bị majority/default body nuốt;
- 16 equation-bearing block của original được báo cụ thể, không silently strip;
- Pandoc chỉ được gọi khi evidence cho thấy cần.

### Milestone 4 — Single-section scaffold build

Công việc:

- build `style_format + style_noidung.compat` trên template copy;
- stable anchors;
- replace/insert main slot;
- clone/typed recipe cho special roles/tables;
- preserve TOC/field/header/footer/theme/media;
- hoàn thiện build/run/QA Markdown artifacts.

Exit criteria:

- output `QA VERIFIED`;
- visual accepted;
- original unchanged;
- V2 formal verifier chạy ngoài workflow cho kết quả không regression hoặc mọi khác biệt được phân
  loại rõ;
- tool-call count và timing được ghi.

### Milestone 5 — Multi-section placement

Công việc:

- profile `test` theo physical sections và slots;
- tách ba vấn đề: placement, `bookmarkEnd`, `widowControl`;
- tạo equation-free `test` compatibility content chỉ khi user cho phép, giữ original;
- rehearsal main slot trong section mục tiêu;
- chứng minh section break/header-footer/geometry preserved;
- thử front-matter + main-manuscript mapping.

Exit criteria:

- template không còn bị từ chối chỉ vì section count = 2;
- main group vào đúng physical section;
- không blank first/main section;
- `bookmarkEnd` và `widowControl` có typed/raw recipe đã rehearsal hoặc limitation riêng;
- output ít nhất `QA VERIFIED` trên compatible input.

### Milestone 6 — Component expansion

Công việc theo thứ tự:

1. ordered/unordered/nested list;
2. code block và blockquote;
3. table variants/merged cells;
4. picture + caption;
5. reference groups;
6. equations với equation-bearing template;
7. fields/TOC refresh boundary;
8. bookmark spans;
9. landscape appendix slot.

Mỗi component chỉ `SUPPORTED` sau targeted rehearsal + readback + render. Không mở rộng bằng prose
claim chưa chạy.

### Milestone 7 — QA system và adversarial evals

Công việc:

- viết QA gates chi tiết;
- tạo Markdown eval scenarios thay cho unit script mới;
- fault cases: wrong slot, deleted section break, lost header ref, wrong heading outline, body font
  drift, caption-as-body, table-cell fallback, lost bookmark, field region mutation, orphan heading;
- fresh-eyes review workflow nếu có agent khác;
- tối đa ba vòng fix-verify trước khi báo không converge.

Exit criteria:

- mỗi known fidelity defect có gate/evidence phát hiện;
- QA report không thể claim visual PASS nếu screenshot chưa được xem;
- `QA VERIFIED` và `FORMALLY VERIFIED` không bị trộn.

### Milestone 8 — Rewrite production skills

Công việc:

- thay nội dung hai production skill bằng V3 Markdown workflow;
- giữ V1/V2 rollback note;
- cập nhật `.claude/agents/docx.md` để điều phối hai skill;
- bỏ đường gọi script khỏi default workflow, chưa xóa implementation cũ;
- test skill trigger, progressive disclosure và handoff artifacts.

Exit criteria:

- task bình thường không gọi project-specific script;
- OfficeCLI MCP/cmd là writer duy nhất;
- skill không chứa stale capability claim;
- agent mới chạy được vertical slice chỉ từ docs.

### Milestone 9 — Corpus, holdout và performance

Công việc:

- chạy matrix mục 17;
- chọn ít nhất một template chưa dùng khi viết skill làm blind holdout;
- đo tool-call count, OfficeCLI open cycles, mutation batches, wall time và review time;
- so V2/V3 output và failure explanations;
- sửa docs/pattern library theo evidence, không hard-code fixture.

Exit criteria:

- `style_compat` PASS;
- một multi-section compatible case PASS;
- một component-rich case PASS;
- holdout ít nhất QA VERIFIED;
- original V1/V2 regression không đổi.

### Milestone 10 — Migration/retirement decision

Chỉ sau Milestone 9:

- quyết định V3 thay default hay chỉ là fast/agent-native mode;
- nếu formal assurance vẫn cần V2, giữ dual-mode rõ ràng;
- chỉ retire script khi OfficeCLI native đã thay thế exhaustive gates hoặc user chấp nhận giảm claim;
- không xóa lịch sử/baseline; move vào `retired/` hoặc tag checkpoint nếu cần.

## 17. Test matrix

### 17.1. Corpus hiện có

| Case | Mục tiêu V3 | Expected ban đầu |
|---|---|---|
| `style_format_template + style_noidung.compat` | Single-section scaffold, full common roles | `QA VERIFIED`, bridge V2 PASS |
| `style_format_template + style_noidung` | Equation refusal | `UNSUPPORTED` trước mutation |
| `no_style + no_style_noidung` | Lists/code/blockquote/table discovery | `UNSUPPORTED` cho equation/thiếu exemplar, sau đó compatible fixture |
| `test + test_noidung` | Multi-section + fields/bookmarks | Tách reason; không từ chối chỉ vì 2 sections |
| `style` slot rehearsal | Template qualification V3 | `QUALIFIED` cho used slots |

Không sửa ba original content file. Compatibility fixtures có suffix `.compat.md` và transformation
log trong content plan.

### 17.2. Targeted fixtures cần thêm

- single-section minimal body/heading/list;
- cover + main two-section;
- portrait main + landscape appendix;
- reference/caption ambiguity;
- table with styled header and exception cell;
- equation-bearing template + equation content;
- field/TOC/bookmark preservation;
- duplicate heading/text anchors;
- template without stable paraId requiring V3 bookmark;
- unsupported form/signature overlap.

Fixtures là DOCX/MD nhỏ và Markdown expected behavior; không cần test script mới.

### 17.3. Adversarial scenarios

Mỗi scenario có input, deliberate fault, OfficeCLI evidence và expected verdict:

- chèn manuscript vào cover section;
- xóa section carrier;
- đổi margin/orientation;
- mất header/footer ref;
- heading nhìn đúng nhưng mất outline level;
- body dùng font/size sai;
- abstract mất italic;
- reference thành caption;
- list flatten thành body;
- table header/cell font fallback;
- equation bị bỏ;
- bookmark target mất;
- TOC field result bị nhân đôi;
- placeholder/sentinel còn trong output;
- screenshot generated nhưng chưa review.

## 18. Performance và ergonomics

V3 không chỉ đo wall time; đo cả cognitive/tool overhead:

- số OfficeCLI calls;
- số open/save cycles;
- số mutation batches;
- số group decisions;
- số exception decisions;
- số vòng render/fix;
- tổng wall time;
- thời gian agent review.

Mục tiêu ban đầu cho `style_compat`:

- không quá 12 group/exception decisions thay vì 78 per-block decisions, trừ khi evidence yêu cầu;
- 1 structural batch + 1–2 formatting/component batches;
- một resident session cho mutation;
- không query lại toàn document sau từng paragraph;
- profile reuse khi template identity/OfficeCLI version không đổi;
- tổng OfficeCLI processing thấp hơn V2 cold content-build 14,449 s, không tính thời gian human-like
  semantic/visual review;
- mọi tối ưu không được giảm gate/claim một cách im lặng.

## 19. Rủi ro và biện pháp

### 19.1. Markdown biến thành JSON đội lốt

Biện pháp: artifact chỉ giữ decision/evidence human-scale; dump lớn tái lấy bằng command/path.

### 19.2. Agent không nhất quán giữa các run

Biện pháp: fixed artifact headings, explicit basis, pattern library, stable claim vocabulary, slot
rehearsal và adversarial QA.

### 19.3. Group-level review che mất exception

Biện pháp: component census trước grouping; exception checklist bắt buộc; orphan/unsupported gate.

### 19.4. Path drift sau insert/remove

Biện pháp: bookmark/paraId first, remove từ cuối, batch atomic, re-query sau structural mutation,
numeric index lifetime được ghi trong plan.

### 19.5. Clone exemplar nhân đôi field/bookmark/media

Biện pháp: inspect exemplar children/relationships; clone-safe flag; typed measured recipe cho
exemplar không an toàn.

### 19.6. Template-as-scaffold giữ sample content thừa

Biện pháp: replaceable-region boundary, text/order gate, placeholder scan, visual audit.

### 19.7. Không còn exhaustive verifier

Biện pháp: claim `QA VERIFIED` trung thực; V2 bridge trong migration; đề xuất OfficeCLI native
compare/score cho long-term formal proof.

### 19.8. OfficeCLI Markdown importer làm mất semantics

Biện pháp: support subset rõ, runtime probe, exception typed insertion, Pandoc inspect khi cần,
không silent degradation.

### 19.9. Multi-section nhìn giống nhau nhưng semantics khác

Biện pháp: section interpretation dựa trên break/header/footer/page numbering và screenshot, không
chỉ geometry; ambiguity có thể làm slot `UNSUPPORTED`.

### 19.10. Skills quá dài và khó dùng

Biện pháp: main skill ngắn, references theo bước, authoritative-home rule, examples tách khỏi rule,
review độ dài sau mỗi milestone.

## 20. Chiến lược commit

Mỗi commit phải nhỏ, có outcome rõ và không trộn V2 mutation:

1. `docs: define docx v3 agent-native contracts`
2. `docs: add v3 template analysis skill`
3. `docs: add v3 content grouping and placement model`
4. `docs: add v3 officecli mutation recipes`
5. `docs: add v3 qa and qualification gates`
6. `test: record v3 style scaffold rehearsal`
7. `test: record v3 multi-section placement rehearsal`
8. `docs: switch docx agent default workflow to v3`
9. `docs: record v3 corpus and holdout results`

Trước mỗi commit:

- kiểm diff chỉ chứa file đúng scope;
- kiểm Markdown links;
- chạy V1/V2 regression hiện có nếu commit ảnh hưởng production skills/agent;
- xác nhận không có generated output lớn hoặc secret;
- cập nhật milestone status/evidence trong plan.

## 21. Definition of Done

V3 chỉ được xem là hoàn tất khi:

- hai production skill chỉ gồm Markdown và không gọi project-specific script trong default path;
- request/profile/content-plan/build-plan/run-log/qa-report contract ổn định;
- agent group content theo semantics, không per-block JSON mặc định;
- physical section, content group và template slot được phân biệt rõ;
- multi-section supported khi có stable slot/anchor;
- original template/content luôn bất biến;
- OfficeCLI MCP/cmd là document engine duy nhất;
- Pandoc chỉ là optional inspector, không ghi DOCX;
- template slot rehearsal thay thế qualification không liên quan tới production path;
- `style_format + style_noidung.compat` đạt `QA VERIFIED` và không regression theo V2 bridge;
- ít nhất một multi-section compatible fixture đạt `QA VERIFIED`;
- ít nhất một blind holdout đạt `QA VERIFIED`;
- unsupported equation/component bị từ chối hoặc transformed có approval/evidence;
- schema, structure, semantics, formatting readback và visual gates đều có evidence;
- claim `QA VERIFIED`/`FORMALLY VERIFIED` được dùng trung thực;
- V1/V2 vẫn là rollback path cho tới khi migration decision được duyệt.

## 22. Trình tự triển khai đề xuất cho agent tiếp theo

1. Tạo branch/worktree V3, freeze V2 SHA và baseline.
2. Viết artifact templates trước khi viết skill prose.
3. Viết `RULE.md` của analyzer và builder.
4. Viết main `SKILL.md` ngắn và routing references.
5. Profile `style_format_template.docx` bằng Markdown/OfficeCLI, không dùng V2 JSON làm source of
   truth; chỉ dùng nó để cross-check sau khi profile độc lập xong.
6. Rehearse `main-body` slot trên template copy.
7. Group `style_noidung.compat.md`, build và QA.
8. Chạy V2 bridge để phân loại khác biệt.
9. Profile `test` và triển khai multi-section placement riêng khỏi equation/widow/bookmark issues.
10. Mở rộng component theo Milestone 6.
11. Chạy corpus + holdout, cập nhật performance/evidence.
12. Chỉ sau đó đổi production agent default và thảo luận retirement V2.

## 23. Câu hỏi chỉ mở khi implementation cung cấp evidence mới

Các câu hỏi sau không chặn viết skill skeleton nhưng phải được probe trước milestone tương ứng:

- `add --type markdown --before/--after` có trả/giữ stable IDs cho toàn bộ expanded block không?
- clone paragraph/table bằng `--from` mang theo bookmark/field/relationship nào?
- typed section readback có đủ header/footer/page numbering scope của fixtures không?
- `widowControl` hiện đã có typed writer/readback trong OfficeCLI version đang dùng chưa?
- OfficeCLI có hoặc sẽ có native `compare/score docx` để thay V2 formal verifier không?
- MCP response có giữ đầy đủ warning/batch rollback evidence như CLI `--json` không?
- bookmark span nhiều paragraph có thể rehearsal bằng typed API hay cần raw fallback?

Mỗi câu hỏi phải được trả lời bằng `officecli help` + runtime rehearsal và ghi vào reference phù
hợp; không cập nhật skill chỉ dựa trên suy đoán.
