# Kế hoạch triển khai DOCX Fidelity V2

## 1. Trạng thái an toàn trước triển khai

- Checkpoint Git: `ddcdc3c`
- Commit message: `checkpoint: preserve pre-fidelity-rewrite workspace`
- Phạm vi checkpoint: toàn bộ additions, modifications và deletions có trong workspace trước khi bắt đầu V2.
- Checkpoint hiện chỉ nằm local, chưa push.
- V1 phải được giữ nguyên cho tới khi V2 vượt qua toàn bộ regression và holdout test.

Nếu cần mở lại trạng thái checkpoint mà không thay đổi branch đang làm việc:

```bash
git switch -c restore-pre-fidelity ddcdc3c
```

Không dùng `git reset --hard` như một thao tác rollback mặc định. Ưu tiên tạo branch hoặc worktree mới từ checkpoint để bảo toàn công việc đang có.

### 1.1. Trạng thái handoff hiện tại

Cập nhật lần cuối: 2026-08-19 (vòng thứ hai).

- Branch triển khai: `feat/docx-fidelity-v2`.
- V1 checkpoint: `ddcdc3c`; V1 scripts vẫn byte-identical, V1 build corpus vẫn khớp 3/3 baseline.
- **`style_format_template.docx` đã đạt `qualified=true`** — self-reconstruction đầu tiên được
  chấp nhận. 20/20 qualification gate PASS, 4.067 machine gate PASS/0 reject, visual review
  đã thực sự so sánh hai bản render và được accept.
- Content build `style_noidung.md` **từ chối đúng** với `UNSUPPORTED`, zero operations: 16 khối
  chứa công thức toán mà template không có equation exemplar nào để đo. Đây là giới hạn thật của
  cặp content/template, không phải lỗi engine.
- Không template nào trong corpus có equation, cả ba content file đều có. Muốn có một strict
  content-build `PASS` cần template có equation hoặc content không có equation.
- Chưa chọn holdout, chưa có cache/warm-run.

Quy ước trạng thái trong tài liệu:

- `COMPLETE`: deliverable của milestone đã có và exit criteria trong scope hiện tại đã đạt.
- `PARTIAL`: đã có implementation/evidence chạy được nhưng còn exit criteria chưa đạt.
- `PENDING`: chưa bắt đầu hoặc mới có preflight, chưa có implementation đủ để đánh giá.
- `BLOCKED`: chỉ dùng khi không thể tiếp tục nếu thiếu quyết định/quyền truy cập bên ngoài. Hiện
  không có milestone nào bị blocked; các phần chưa đạt đều có next action kỹ thuật rõ ràng.

### 1.2. Bảng tiến độ tổng

| Phần | Trạng thái | Bằng chứng hiện có | Việc còn lại |
|---|---|---|---|
| Milestone 0 — Đóng băng V1 | `COMPLETE` | Branch riêng, baseline manifest, V1 unit/build regression khớp 3/3 baseline | Giữ V1 nguyên trạng tới khi migration xong |
| Milestone 1 — Strict spec | `COMPLETE` | `STRICT_FIDELITY_SPEC.md`, support matrix, status/tolerance/refusal rules | Chỉ cập nhật khi support boundary mở rộng |
| Milestone 2 — Capability probe | `COMPLETE` | OfficeCLI 1.0.144, 16 runtime probes gồm field/TOC/bookmark/`updateFields`/positional insert/raw field-region replay | Chỉ thêm probe khi xuất hiện raw OOXML fallback mới |
| Milestone 3 — Analyzer V2 | `COMPLETE` | Full paragraph/table/cell/section measurement, base/direct/effective formatting, font slots, provenance, body/field/bookmark/picture/relationship inventory, accounting 139/139 trên `style` | Chỉ mở rộng khi support boundary đổi |
| Milestone 4 — Semantic binding | `COMPLETE` | Stable AST IDs, `binding-review-v1` một quyết định + một lý do cho mỗi block, blanket confirm bị strict mode từ chối, role overlay V2 không tự claim | Chỉ mở rộng khi thêm role/selector mới |
| Milestone 5 — Compiler/executor | `COMPLETE` | Body sequence, preserved field region qua raw OOXML có provenance, structural paragraph kèm break kind, bookmark, picture theo kích thước đo được, 1.191 operations atomic | Insertion-slot model cho multi-section (P2) |
| Milestone 6 — Verifier | `COMPLETE` | 4.067 gates trên self-reconstruction: run formatting theo từng ký tự, break kind, per-cell, field/TOC/bookmark readback, raw-fallback readback | Chỉ mở rộng theo capability mới |
| Milestone 7 — Qualification | `COMPLETE` | `style_format_template.qualification.json` với `qualified=true`, 20/20 gate, scope so sánh được khai báo, 9 non-critical divergence có mẫu | Áp dụng cho template kế tiếp |
| Milestone 8 — Regression/holdout | `PARTIAL` | 41/41 V2 tests; V1 regression khớp baseline; 4 corpus runs; accepted self-reconstruction | Blind holdout PASS; fault injection cho field region và insertion |
| Milestone 9 — Skills/agent | `COMPLETE` | Hai skill và `.claude/agents/docx.md` đã chuyển sang V2, V1 rollback path vẫn được ghi rõ | Cập nhật command theo workflow qualification mới |
| Definition of Done | `PARTIAL` | Self-reconstruction PASS đã có; fail-closed gates hoạt động | Chưa có holdout PASS và chưa có strict content-build PASS |
| P0 — `style` qualification | `COMPLETE` | `qualified=true`, machine + visual đều accept | — |
| P1 — Holdout/performance | `PARTIAL` | Cold benchmark 17,20s; verifier chiếm 53,5% | Chưa cache, chưa warm benchmark, chưa có accepted holdout |
| P2 — Mở rộng template | `PENDING` | `no_style`, `test` đều fail closed, zero operations | Chỉ bắt đầu sau khi holdout đạt PASS |

### 1.3. Kết quả đo gần nhất

- Self-reconstruction `style`: 17,1974 giây; 102 binding đều `reviewed`; 1.191 operations;
  fidelity report `PASS` với 4.067 gate, 0 reject, 0 limited; qualification `PASS` 20/20;
  visual `accepted` sau khi so sánh hai bản render ở full resolution.
- `style` + `style_noidung.md`: 1,4979 giây; `UNSUPPORTED`; zero operations; 16 khối equation.
- `no_style`: 2,8044 giây; `UNSUPPORTED`; zero operations.
- `test`: 3,0852 giây; `UNSUPPORTED`; zero operations.
- Bottleneck của self-reconstruction: verifier 53,5%, execute 18,5%, profile 17,7%,
  self-content 8,2%; parse + bind + compile khoảng 2,0%.

Ba lỗi fidelity thật do gate mới bắt được (chi tiết trong `QUALIFICATION_REPORT.md`):

1. Title mất `caps` — 2.690 gate máy vẫn PASS, chỉ visual review nhìn ra. Nguyên nhân kép:
   rollup cấp paragraph của OfficeCLI không surface `caps`, và không có gate nào so sánh run
   formatting.
2. Ô bảng mất `font.cs` nên renderer rơi về Angsana New; cột xuống dòng khác và pagination lệch.
3. Đoạn keywords bị bold toàn bộ vì rollup cấp paragraph là majority chứ không phải unanimous.

Nguồn chi tiết:

- `experiments/docx-fidelity-v2/QUALIFICATION_REPORT.md`;
- `experiments/docx-fidelity-v2/PERFORMANCE_REPORT.md`;
- `experiments/docx-fidelity-v2/FAULT_INJECTION_REPORT.md`;
- `experiments/templates/style_format_template.qualification.json`;
- `experiments/templates/style_format_template.self-review.json`.

## 2. Mục tiêu

Xây dựng pipeline generic nhận hai input chính:

1. `template.docx` — nguồn chân lý về style, typography, cấu trúc và bố cục.
2. `content.md` — nguồn chân lý về nội dung và cấu trúc logic.

Output chỉ được gọi là đạt `strict-fidelity` khi:

- sử dụng đúng base style hoặc đúng cơ chế direct formatting của template;
- font, size, emphasis, spacing, indentation và alignment khớp exemplar của template;
- heading, list, table, caption, equation và reference giữ đúng semantics Word;
- content được đặt đúng section hoặc insertion slot;
- không có implicit formatting fallback;
- mọi block đều được bind vào một role hoặc bị từ chối rõ ràng;
- readback của OfficeCLI xác nhận output khớp specification;
- visual review thực sự đã được thực hiện.

Mục tiêu không phải chỉ tạo DOCX schema-valid hoặc làm cho gate hiện tại chuyển xanh. Mục tiêu là tạo một tài liệu mà khi mở cạnh template, người đọc nhận ra nó thuộc cùng một hệ thống xuất bản.

## 3. Nguyên tắc kiến trúc

### 3.1. Generic engine, instance-specific data

Code không được hardcode:

- tên template;
- tên style riêng của một template;
- font family;
- cỡ chữ;
- ngôn ngữ của heading/reference;
- vị trí cố định của title, author hoặc reference;
- regex dành cho một nội dung mẫu cụ thể.

Những thông tin riêng của từng template và content phải nằm trong artifact được sinh trong mỗi lần chạy.

### 3.2. OfficeCLI là document engine và nguồn capability truth

OfficeCLI được dùng để:

- đo style, paragraph, run, section, table và numbering;
- đọc direct formatting và effective formatting;
- tạo hoặc chỉnh sửa phần tử DOCX;
- thực hiện batch plan;
- readback kết quả;
- validate package;
- render outline, HTML và screenshot;
- thao tác raw OOXML khi typed API chưa đủ.

Không suy đoán property hoặc command từ trí nhớ. Mọi capability quan trọng phải được kiểm tra bằng `officecli help` hoặc runtime probe.

### 3.3. Agent quyết định semantics, máy thực hiện measurements

Agent được phép quyết định:

- cluster/exemplar nào là title, author, body, caption, reference hoặc role khác;
- content block nào thuộc role nào;
- section hoặc insertion slot phù hợp;
- một claim có đúng nghĩa hay không;
- visual output có thực sự giống template hay không.

Agent không được tự nghĩ ra:

- font;
- size;
- spacing;
- indentation;
- alignment;
- numbering geometry;
- style ID.

Các giá trị này phải được sao chép từ measurements.

### 3.4. Không có silent fallback

Trong `strict-fidelity`:

- body role là bắt buộc;
- mọi heading level xuất hiện trong content phải có recipe;
- mọi block kind phải có mapping hoặc explicit refusal;
- property ảnh hưởng thị giác không ghi được phải làm build REJECT;
- không được rơi về `Normal`, body style hoặc default style mà không có assertion;
- không được đổi FAIL thành WARN để giao file.

### 3.5. Mọi thao tác phải tái lập được

Không cấm agent dùng OfficeCLI trực tiếp, nhưng mọi thay đổi đi vào output phải được ghi lại trong một plan có thể replay.

Một output V2 phải tái lập được từ:

```text
template.docx
content.md
template.profile.v2.json
content.binding.json
```

Không cho phép post-build edit không được ghi lại sau khi gate đã chạy.

## 4. Kiến trúc dữ liệu V2

```text
template.docx
    |
    +-- OfficeCLI measurement --> template.profile.v2.json
    |
content.md --> Pandoc AST --> content.blocks.json
                                 |
                      agent semantic binding
                                 |
                         content.binding.json
                                 |
profile + binding --> officecli-plan.json
                                 |
                         OfficeCLI execute
                                 |
                             out.docx
                                 |
                    OfficeCLI readback/render
                                 |
                       fidelity-report.json
```

### 4.1. `template.profile.v2.json`

Profile là mô tả reusable của template, không chứa selector phụ thuộc content cụ thể.

Mỗi role/exemplar cần lưu:

- source element path;
- semantic role name do agent đặt;
- base style ID và style name;
- direct paragraph properties;
- unanimous direct run properties;
- effective paragraph properties;
- effective run properties theo các font slot;
- outline level và numbering;
- keep/pagination properties;
- section index và placement metadata;
- table/list/caption metadata nếu áp dụng;
- measurement provenance;
- OfficeCLI capability status cho từng property.

Ví dụ định hướng:

```json
{
  "schema": "template-profile-v2",
  "template_sha": "...",
  "roles": {
    "body": {
      "exemplars": ["/body/p[15]", "/body/p[16]"],
      "baseStyle": {
        "id": "Normal",
        "name": "Normal"
      },
      "paragraphDirect": {},
      "runDirect": {
        "font.ascii": "Times New Roman",
        "font.hAnsi": "Times New Roman",
        "size": "13pt"
      },
      "effective": {
        "align": "both",
        "lineSpacing": "1.15x",
        "spaceAfter": "6pt"
      }
    }
  }
}
```

### 4.2. `content.blocks.json`

Pandoc tiếp tục được dùng để parse Markdown thành AST. Mỗi block phải có stable ID và các thông tin tối thiểu:

- AST block kind;
- heading level nếu có;
- plain text preview;
- source order;
- parent list/table/blockquote context;
- inline feature census;
- image/equation metadata.

### 4.3. `content.binding.json`

Binding là artifact riêng cho từng build:

- stable content block ID;
- semantic role;
- template exemplar hoặc recipe ID;
- section/insertion slot;
- agent verification status;
- lý do hoặc claim preview;
- explicit unsupported/refusal nếu không có template exemplar phù hợp.

Ví dụ:

```json
{
  "schema": "content-binding-v1",
  "bindings": [
    {
      "blockId": "b-0037",
      "kind": "Para",
      "role": "reference",
      "recipe": "reference",
      "sectionSlot": "main",
      "verified": true
    }
  ]
}
```

### 4.4. `officecli-plan.json`

Plan chứa toàn bộ thao tác sẽ tác động lên output:

- template package copy/merge;
- insertion/removal operations;
- paragraph/table/list/equation creation;
- base style assignment;
- direct pPr/rPr application;
- raw OOXML fallback có lý do;
- expected readback fingerprint cho mỗi operation group.

### 4.5. `fidelity-report.json`

Report máy phải phân biệt:

- package validity;
- semantic binding coverage;
- style provenance;
- formatting fidelity;
- placement/section fidelity;
- visual verification state;
- unsupported capabilities;
- final delivery verdict.

## 5. Milestone 0 — Đóng băng V1

**Trạng thái: `COMPLETE`.** Branch, checkpoint, baseline manifest và dual-run regression đã có.
V1 build corpus khớp cả ba baseline; không sửa V1 scripts.

### Công việc

- Tạo branch triển khai riêng từ `ddcdc3c`.
- Không đổi hành vi V1 trong khi xây V2.
- V2 dùng file/script/schema riêng hoặc feature flag rõ ràng.
- Ghi baseline hash và baseline output của các fixture.

### Deliverable

- Branch V2.
- Baseline manifest.
- Danh sách command tái lập V1.

### Exit criteria

- V1 vẫn chạy như tại checkpoint.
- Có thể chạy V1 và V2 cạnh nhau trên cùng input.

## 6. Milestone 1 — Strict-fidelity specification

**Trạng thái: `COMPLETE`.** Spec, support matrix, acceptance/counterexample, tolerance và status
machine đã được version hóa.

### Công việc

- Định nghĩa rõ `strict-fidelity` và `normalized-styles` là hai mode khác nhau.
- Xác định property nào là delivery-critical.
- Định nghĩa sai số hợp lệ cho twips, màu và renderer.
- Xác định support boundary cho template structure.
- Định nghĩa status machine: `PASS`, `REJECT`, `UNSUPPORTED`, `LIMITED`.
- Chuyển screenshot generation và screenshot review thành hai trạng thái khác nhau.

### Quyết định bắt buộc

- Font hoặc size mismatch: REJECT.
- Implicit fallback: REJECT.
- Required role không có binding: REJECT.
- Unsupported property ảnh hưởng thị giác: REJECT trong strict mode.
- Template có front matter hoặc multi-section cần placement nhưng chưa có insertion model: UNSUPPORTED.
- Contact sheet được tạo nhưng chưa đọc: visual status `UNREVIEWED`, không phải PASS.

### Deliverable

- `STRICT_FIDELITY_SPEC.md`.
- Support matrix theo element/property.
- Bộ acceptance examples và counterexamples.

## 7. Milestone 2 — OfficeCLI capability probes

**Trạng thái: `COMPLETE`.** 16 runtime check, 0 `unsupported`. Ngoài paragraph, run, style,
list, table, cell, equation, picture, atomic batch và output spill, probe hiện đo thêm Word
field, TOC, bookmark, `updateFields` (đường dẫn `/`, không phải `/document`), positional insert
bằng `index` trong batch, và raw OOXML replay của một field region nhiều đoạn qua `raw-set`.

Kết quả quyết định thiết kế:

- `toc`, `field`, `bookmark` đều `typed-roundtrip`; instruction và cached result đọc lại được.
- `refresh` cần Word trên Windows, nên page number của một TOC mới sinh không thể tính được ở
  đây: build nào tự sinh TOC phải bật `updateFields` và báo field result là `LIMITED`.
- Replay raw một field region nhiều đoạn giữ nguyên field readback (`raw-required`), nên đây là
  cơ chế hợp lệ duy nhất để bảo toàn TOC gốc kèm cached page numbers.

### Công việc

- Query runtime schema bằng `officecli help`.
- Tạo scratch DOCX và probe từng property thực tế.
- Ghi property bằng typed API, save, close và readback.
- Phân loại:
  - `typed-roundtrip`;
  - `typed-lossy`;
  - `raw-required`;
  - `unsupported`.
- Probe paragraph, run, style, list, table, section, picture và equation.
- Kiểm tra batch output inline và `data.outputFile` spill.

### Deliverable

- Capability probe script.
- `officecli-capabilities.json`.
- Regression tests cho capability parser.

### Exit criteria

- Không có property quan trọng nào được coi là writable chỉ dựa trên documentation.
- Mọi raw fallback đều có validate/readback test.

## 8. Milestone 3 — Analyzer V2

**Trạng thái: `COMPLETE`.** Analyzer đo base/direct/effective formatting, mọi font slot,
paragraph/table/cell/section inventory và provenance. Bổ sung `package_inventory`: một record cho
mỗi body-level element (style, outline, text, field char, instruction, bookmark, hyperlink,
picture, equation, sectPr carrier), cộng field/bookmark/picture/media/relationship census.

`field_regions` phát hiện complex field trải trên nhiều body element và biến nó thành
**preserved region** — đơn vị duy nhất có thể replay nguyên vẹn. Trên `style` nó tìm đúng một
region, ordinal 16–41 (26 element, instruction `TOC \o "1-3" \h \z \u`, 25 PAGEREF target).

Accounting hiện là điều kiện của `support.status`: nếu còn body element analyzer không giải
thích được thì template là `UNSUPPORTED`. Kết quả: `style` 139/139 addressable, `complete=true`;
`test` bị chặn đúng vì có `w:bookmarkEnd` ở body level chưa có writer path.

### Công việc

- Đo tất cả paragraph, không lọc chỉ `Normal`.
- Đo named-style paragraph có direct override.
- Thu thập base style, direct face và effective face riêng biệt.
- Roll up run properties chỉ khi mọi text run thống nhất.
- Giữ inline variation riêng khỏi paragraph role.
- Đo mọi font slot: ascii, hAnsi, eastAsia và cs.
- Đo list/numbering, table/cell, caption, image và section placement.
- Nhóm exemplar theo formatting fingerprint có provenance.
- Tạo contact sheet và representative page render phục vụ agent đặt tên role.
- Bắt buộc xác định dominant body recipe.

### Không được làm

- Không tự gọi cluster là reference/caption chỉ bằng số đo.
- Không bỏ font vì role style hiện tại không ghi font.
- Không coi named style là đủ bằng chứng về appearance.
- Không bỏ qua singleton chỉ vì khó tổng quát hóa.

### Deliverable

- `extract_profile_v2.py` hoặc module tương đương.
- Schema validator cho `template.profile.v2.json`.
- Profile của các fixture hiện có.

### Exit criteria

- 100% element có nội dung được account hoặc có explicit exclusion.
- Body role tồn tại.
- Mỗi role có exemplar path và full effective fingerprint.
- Không có visually relevant property bị silently dropped.

## 9. Milestone 4 — Semantic binding workflow

**Trạng thái: `COMPLETE`.** Verification giờ đến từ artifact `binding-review-v1`: mỗi block một
quyết định và một lý do viết ra. Blanket `--confirm` vẫn chạy được nhưng được ghi là
`blanket-confirmed` và bị strict compile từ chối; nó chỉ sống sót trên đường
`--allow-unqualified` vốn đã bị cap dưới `PASS`.

Self-binding không còn dùng selector của manuscript khác: `extract_self_content.py` đi qua body
của chính template, đề xuất role kèm bằng chứng, và review sửa lại chỗ nào sai. Trên template
`style`, 9/102 đề xuất bị sửa — trong đó một reference bị chấm điểm thành author line và một
caption `Hình 6` bị chấm thành table caption.

`template.roles.v2.json` là overlay chỉ dành cho V2: nó thêm role mà template thật sự có nhưng
map V1 chưa đặt tên (`abstract`, `figure`, `figure-caption-cont`) mà không đụng vào map V1 và
các hash mà gate V1 vẫn kiểm. Role overlay không bao giờ tự claim bằng selector.

### Công việc

- Sinh stable IDs từ Pandoc AST.
- In claim preview cho từng block.
- Cho agent xem template exemplar và content block cạnh nhau.
- Agent dùng OfficeCLI outline/stats/screenshot khi cần.
- Agent tạo `content.binding.json` thay vì viết selector reusable vào template profile.
- Kiểm tra duplicate claim, missing claim và incompatible block kind.
- Hỗ trợ explicit optional role.

### Nguyên tắc

- Regex/index có thể giúp tìm candidate, nhưng không phải bằng chứng cuối cùng.
- Claim count khác claim correctness.
- Template profile không phụ thuộc nội dung cụ thể.
- Binding là per-build và reviewable.

### Deliverable

- `extract_content_blocks.py`.
- Binding schema và validator.
- Agent workflow/reference ngắn cho semantic binding.

### Exit criteria

- 100% content block được bind, ignored có lý do, hoặc unsupported.
- Không còn selector `index: 1` có thể lặng lẽ lấy author làm title.
- Caption/reference phải được phân biệt bằng explicit binding.

## 10. Milestone 5 — OfficeCLI plan compiler và executor

**Trạng thái: `COMPLETE` trong scope single-flow.** Compiler nhận thêm một body sequence từ
binding và phát ba loại phần tử: content block, structural element (đoạn rỗng hoặc chỉ có
break, kèm đúng loại break), và preserved field region replay nguyên văn bằng một raw OOXML
operation có provenance. Bookmark được khai báo lại để `PAGEREF` trong region giữ nguyên đích;
picture dùng kích thước đo được thay cho 14cm đoán bừa.

Ba raw fallback được ghi nhận, mỗi cái có readback test riêng: TOC field region, `tblPr`/
`tblGrid` của bảng, và run properties của hyperlink. Trường `provenance` nằm trong plan chứ
không đi ra wire — executor cắt nó trước khi gọi OfficeCLI và ghi lại số operation đã cắt.

Multi-section insertion-slot model vẫn thuộc P2.

### Công việc

- Compile profile + binding thành deterministic OfficeCLI plan.
- Copy/merge template package.
- Preserve style tree, theme, numbering, headers/footers và section properties.
- Dùng đúng base style ID của exemplar.
- Áp lại direct paragraph/run formatting.
- Cho phép font đã được đo từ template; cấm font ngoài vocabulary.
- Không tạo `Tpl *` style mặc định trong strict mode.
- Dùng typed OfficeCLI API trước, raw OOXML sau.
- Lưu toàn bộ operation plan và expected readback.
- Batch phải atomic; partial success là REJECT.

### Placement scope ban đầu

V2 đầu tiên chỉ giao output cho template có một content flow rõ ràng.

Hard-refuse khi:

- template có cover/front matter cần giữ nhưng không có insertion anchor;
- nhiều section cần content riêng;
- form/signature block cần điền tại vị trí cụ thể;
- writer không thể address đúng insertion slot.

Sau khi single-flow đạt fidelity mới xây insertion model cho:

- bookmark;
- content control;
- marker paragraph;
- explicit section slot.

### Deliverable

- `compile_officecli_plan.py`.
- `execute_officecli_plan.py`.
- Plan schema và replay test.

### Exit criteria

- Same four inputs tạo cùng operation plan.
- Zero implicit fallback.
- Zero unrecorded post-build edit.
- Mỗi generated element có expected recipe và readback path.

## 11. Milestone 6 — Fidelity verifier V2

**Trạng thái: `COMPLETE` trong scope hiện tại.** 4.067 gate trên self-reconstruction. Bốn nhóm
gate mới, mỗi nhóm ra đời từ một lỗi thật:

- **run formatting theo từng ký tự** — writer gộp hay tách run thì không bị phạt, nhưng làm rơi
  một property trên một phần dòng thì bị bắt. Gate này ra đời vì 2.690 gate cũ vẫn PASS trên bản
  dựng lại đã mất `caps` của title.
- **break kind** — page break khác line break, và nhầm hai cái làm lệch phân trang.
- **per-cell comparison** — mọi property đo được trên ô nguồn phải đọc lại được trên ô dựng lại,
  kể cả paragraph bên trong ô.
- **field/TOC/bookmark readback và raw-fallback readback** — mọi raw operation phải có test đọc
  lại, nếu không nó là một sửa đổi thầm lặng.

### Property-level verification

Với từng output block đã bind, so sánh:

- base style ID/name;
- font ascii/hAnsi/eastAsia/cs;
- size, bold, italic, underline, strike, caps và small caps;
- color và shading;
- alignment;
- spacing before/after;
- line spacing và line rule;
- left/right/first-line/hanging indent;
- keepNext, keepLines và pageBreakBefore;
- numbering, num level và outline level;
- table/list/caption properties;
- section placement.

### Gate semantics

- Font mismatch: FAIL.
- Size mismatch: FAIL.
- Required effective property missing: FAIL.
- Block fallback: FAIL.
- Wrong base style trong strict mode: FAIL.
- Property critical nhưng OfficeCLI không ghi được: UNSUPPORTED/REJECT.
- Renderer-only difference đã chứng minh: LIMITED, không được silently PASS.

### Visual verification

Phân biệt:

- `generated`: screenshot đã được tạo;
- `reviewed`: người/vision model đã đọc;
- `accepted`: không thấy defect;
- `rejected`: phát hiện defect;
- `unreviewed`: không được gọi là visual PASS.

### Deliverable

- `verify_fidelity_v2.py`.
- `fidelity-report.json`.
- Human-readable fidelity summary.

### Exit criteria

- Gate phát hiện được các lỗi body 12pt/13pt, font sai, reference thành caption và heading mất outline.
- Gate không tự xác nhận visual chỉ vì contact sheet tồn tại.

## 12. Milestone 7 — Self-reconstruction qualification

**Trạng thái: `COMPLETE` cho `style_format_template.docx`.** `qualified=true`, 20/20 gate.

Điểm thiết kế quan trọng: qualification so sánh **delivery-critical property scope** của spec
chứ không phải mọi key trong readback. Word revision id, proofing language, paragraph-mark run
properties và provenance key của OfficeCLI không có writer path nào, nên so sánh chúng là dựng
một gate không writer nào qua được. Scope được khai báo ngay trong artifact, và mọi khác biệt
nằm ngoài scope vẫn được đếm kèm mẫu trong `nonCriticalDivergences` — hiện có 9 key, lớn nhất
là `bdr` (88 lần, đều là border `none`) và `tblLook` flags (giới hạn thật của OfficeCLI).

Đây là test quan trọng nhất trước khi template được phép build content mới.

### Quy trình

1. Trích content mẫu của chính template.
2. Sinh semantic binding cho content đó.
3. Dựng lại template bằng chính V2 writer.
4. So original và reconstruction có cùng nội dung.
5. Diff style provenance và full effective formatting.
6. Render từng trang.
7. So visual ở cùng page/content coordinates.

### Điều kiện qualification

Một template chỉ được đánh dấu `qualified=true` khi:

- full required role fingerprint khớp;
- section placement khớp;
- outline semantics khớp;
- không có blank-page regression;
- không có unexpected pagination/layout defect;
- visual review được accept.

Nếu pipeline không dựng lại được chính template, không được sử dụng template đó để giao content mới trong strict mode.

## 13. Milestone 8 — Regression, holdout và fault injection

**Trạng thái: `PARTIAL`.** V2 unit/fault suite đạt 41/41, V1 regression khớp baseline, corpus
benchmark đầy đủ, và self-reconstruction đã được accept. Còn thiếu blind holdout PASS và fault
injection cho preserved field region / insertion slot.

### Regression corpus

- Các fixture trong `experiments/templates/`.
- Các task Sonnet ngày 2026-08-18.
- Các run Codex blind đã tạo.
- Một hoặc nhiều holdout template không được dùng khi phát triển.

### Fault injection bắt buộc

- Body giảm hoặc tăng 1pt.
- Font family hoặc font slot bị đổi.
- Reference bị áp caption format.
- Caption bị áp body format.
- Heading đúng text nhưng mất outline level.
- Named style đúng nhưng effective formatting sai.
- Một block rơi về body fallback.
- Section đầu bị trắng.
- Content bị append vào section sai.
- Role claim đúng số lượng nhưng sai semantic block.
- Batch readback spill sang `data.outputFile`.

### Success criteria

- 100% content block coverage.
- 0 implicit fallback.
- 0 required role missing.
- 0 font/size mismatch trên claimed blocks.
- Full critical-property match trong tolerance.
- Exact section placement cho scope được hỗ trợ.
- Self-reconstruction pass.
- Holdout visual review pass.
- Mọi injected defect quan trọng đều bị gate bắt.

## 14. Milestone 9 — Viết lại skills và agent

**Trạng thái: `COMPLETE`.** Hai skill và DOCX agent đã được rút gọn để route sang artifact
pipeline V2, ghi rõ responsibility/refusal boundary và giữ V1 làm rollback path.

Chỉ cập nhật instructions sau khi engine đã có bằng chứng hoạt động.

### `analyzing-docx-template`

- Hướng dẫn agent chạy OfficeCLI measurement/profile workflow.
- Giải thích phần agent phải đặt tên role.
- Không chứa danh sách font, size hoặc style cụ thể.
- Route tới profile schema và capability matrix.

### `building-docx-from-template`

- Hướng dẫn parse content, semantic binding, plan compilation và verification.
- Strict mode là mặc định.
- Unsupported template phải được từ chối trước build.
- Không cho phép unrecorded OfficeCLI edit.

### `.claude/agents/docx.md`

- Chọn đúng mode.
- Dùng OfficeCLI để quan sát và xác minh.
- Agent chịu trách nhiệm claim semantics và visual judgement.
- Scripts chịu trách nhiệm measurement, execution và comparison.

### Documentation cleanup

- Chuyển incident history dài sang engineering notes hoặc tests.
- Loại bỏ capability claim trùng lặp/mâu thuẫn.
- Giữ `SKILL.md` ngắn, tập trung vào outcome, workflow và refusal boundary.
- Không dùng advisory prose thay cho gate/script assertion.

## 15. Chiến lược commit

Mỗi milestone có commit riêng và không trộn refactor không liên quan:

1. `docs: define strict docx fidelity v2 contract`
2. `test: add officecli capability probes`
3. `feat: add template profile v2 extractor`
4. `feat: add explicit content binding workflow`
5. `feat: compile reproducible officecli plans`
6. `feat: execute strict-fidelity docx plans`
7. `feat: verify role-level docx fidelity`
8. `test: add self-reconstruction and fault injection suite`
9. `docs: migrate docx skills and agent to v2`

Sau mỗi milestone:

- chạy unit tests liên quan;
- chạy ít nhất một fixture end-to-end;
- kiểm tra `git diff`;
- commit khi vertical slice ổn định;
- không sửa hoặc squash checkpoint `ddcdc3c`.

## 16. Rủi ro và biện pháp kiểm soát

### OfficeCLI typed API không đủ

Biện pháp:

- capability probe;
- raw OOXML fallback có validate/readback;
- strict refusal nếu property critical không thể tái tạo.

### Agent semantic binding sai

Biện pháp:

- exact claim text;
- exemplar screenshot;
- stable block IDs;
- per-build binding review;
- không dùng count làm bằng chứng correctness.

### Visual renderer khác Microsoft Word

Biện pháp:

- tách renderer-level và document-level findings;
- dùng HTML/readback để kiểm tra CSS/effective properties;
- giữ visual status là `LIMITED` khi không có Word-native render.

### Template phức tạp vượt writer

Biện pháp:

- support matrix;
- upfront qualification;
- hard-refuse thay vì giao output gần đúng;
- mở rộng placement model theo fixture có bằng chứng.

### V2 làm hỏng V1

Biện pháp:

- branch riêng;
- schema/script riêng;
- dual-run regression;
- checkpoint `ddcdc3c`;
- milestone commits nhỏ.

## 17. Definition of Done

**Trạng thái tổng: `PARTIAL — CHƯA ĐƯỢC PHÉP THAY V1`.** Self-reconstruction `PASS` đã có.
Hai mục còn chặn DoD: accepted blind holdout, và một strict content-build `PASS` (hiện bị chặn
bởi việc không template nào trong corpus có equation trong khi cả ba content file đều có).

V2 chỉ được coi là sẵn sàng thay V1 khi:

- strict-fidelity spec đã được version hóa;
- OfficeCLI capability matrix được tạo bằng runtime probe;
- analyzer đo full base/direct/effective formatting;
- template profile và content binding đã tách riêng;
- writer dùng base style + measured direct formatting;
- mọi block được bind, zero fallback;
- font/size mismatch là hard failure;
- section/front-matter unsupported bị từ chối trước giao file;
- fidelity verifier chạy bằng readback độc lập;
- self-reconstruction pass trên supported fixtures;
- holdout blind test pass;
- fault injection chứng minh các lỗi đã biết đều bị bắt;
- screenshot thực sự được review;
- hai skill và agent đã được rút gọn để điều khiển V2;
- V1 vẫn tồn tại như rollback path cho tới khi migration hoàn tất.

## 18. Bước thực hiện đầu tiên sau khi duyệt plan

1. Tạo branch V2 từ checkpoint `ddcdc3c`.
2. Viết `STRICT_FIDELITY_SPEC.md`.
3. Xây capability probe nhỏ nhất cho paragraph/style/run.
4. Chứng minh một vertical slice duy nhất:
   - đo body exemplar;
   - bind một body paragraph;
   - tạo paragraph bằng OfficeCLI;
   - áp base style + direct formatting;
   - readback font/size/spacing;
   - render và so với exemplar.
5. Chỉ mở rộng sang title, heading, reference, list và table sau khi vertical slice body đạt hoàn toàn.

Vertical slice đầu tiên phải chứng minh được lỗi 12pt/13pt hiện tại đã bị loại bỏ bằng thiết kế mới, không chỉ bằng một exception dành riêng cho fixture.

## 19. Giới hạn toolchain

V2 chỉ sử dụng hai document engine chính:

1. **Pandoc** để parse `content.md` thành AST, stable content blocks và metadata nội dung.
2. **OfficeCLI** để đo, đọc, ghi, validate, readback và render DOCX.

Python standard library chỉ được dùng cho orchestration và verification, bao gồm `json`,
`hashlib`, `pathlib`, `subprocess`, `zipfile`, `xml.etree.ElementTree` và `unittest`. Các thư viện
này không được trở thành một document engine song song với OfficeCLI.

Không sử dụng trong pipeline V2:

- `python-docx` hoặc DOCX writer khác;
- LibreOffice conversion/automation;
- Microsoft Word COM/AppleScript automation;
- một renderer khác để tự động nâng kết quả lên `PASS`;
- chỉnh sửa DOCX thủ công ngoài operation plan.

Khi typed API của OfficeCLI không round-trip được một property hoặc Word field cần thiết, thứ tự
xử lý bắt buộc là:

1. xác nhận capability bằng `officecli help` và runtime probe;
2. dùng raw OOXML thông qua OfficeCLI nếu capability đó có thể replay và readback;
3. chỉ dùng `zipfile`/XML của Python để inspect, canonicalize hoặc thực hiện raw fallback đã được
   ghi rõ trong plan;
4. thêm validate, package diff và readback test cho fallback;
5. trả `UNSUPPORTED` nếu không thể chứng minh round-trip an toàn.

Raw OOXML fallback không được dùng để lách OfficeCLI, không được diễn ra sau verification và phải
được ghi đầy đủ trong `officecli-plan.json`.

## 20. Kế hoạch cải thiện sau benchmark đầu tiên

Mục tiêu gần nhất là đưa `style_format_template.docx` từ `LIMITED` lên qualification `PASS` trước
khi mở rộng support sang các template phức tạp hơn.

### P0 — Self-reconstruction đúng semantics

**Trạng thái: `COMPLETE`.** `extract_self_content.py` đi qua body của chính template thay vì
chạy selector của manuscript khác, nên `Mục lục` không còn bị nhận làm title. 102 khối markdown
round-trip qua Pandoc với 0 sai lệch text hoặc kind, và toàn bộ 102 binding đều `reviewed`.

- Tách TOC field khỏi heading thật để không nhận `Mục lục` làm title.
- Tạo binding riêng cho nội dung gốc của template; không tái sử dụng mù quáng selector của một
  manuscript khác.
- Xử lý khác biệt Unicode như `Từ khoá`/`Từ khóa` bằng candidate matching nhưng vẫn yêu cầu agent
  xác nhận semantic block.
- Account toàn bộ title, author, affiliation, abstract, keywords, heading, body, caption, table,
  equation, picture, reference, appendix và TOC/field.
- Required role thiếu, binding chưa xác nhận hoặc role-to-recipe mismatch phải làm compiler phát
  zero operations.

Exit criteria:

- 100% block ở một trong ba trạng thái `verified`, `ignored-with-reason` hoặc `unsupported`;
- không có required role bị bỏ sót;
- title, caption và reference được xác nhận theo nội dung, không theo claim count;
- self-reconstruction plan không có implicit fallback.

### P0 — Word field, TOC và package fidelity

**Trạng thái: `COMPLETE`.** Probe đo `toc`/`field`/`bookmark` là `typed-roundtrip`, và đo được
rằng replay raw một field region nhiều đoạn giữ nguyên field readback. TOC region của `style`
(ordinal 16–41) được replay nguyên văn kèm provenance; 26 field và 71 bookmark khớp hoàn toàn.
Package part được so bằng canonical XML, không phải byte hash.

- Probe khả năng đọc/ghi field của OfficeCLI.
- Nếu typed API không đủ, xây raw OOXML operation có provenance cho TOC field và field result.
- Preserve relationships, styles, numbering, theme, headers, footers, media và section properties.
- So canonical XML thay vì byte hash đối với part bị OfficeCLI reserialize nhưng không đổi nghĩa.
- Reject nếu field, relationship hoặc pagination-critical property không round-trip được.

Exit criteria:

- original và reconstruction có cùng field semantics;
- không mất hoặc nhân đôi media/relationship;
- không có blank-page hoặc section-placement regression;
- package validation và independent readback đều `PASS`.

### P0 — Qualification và content build

**Trạng thái: `PARTIAL`.** Bảy bước đầu đã xong: qualification `PASS`. Bước 8 — chạy lại
`style_noidung.md` bằng qualification vừa được chấp nhận — trả `UNSUPPORTED` với zero
operations vì content có 16 khối equation còn template không có equation nào để đo. Đó là giới
hạn thật của cặp content/template, và là kết quả fail-closed đúng, không phải lỗi engine.
Muốn có một strict content-build `PASS` cần template có equation hoặc content không có
equation.

1. Trích nội dung gốc của template.
2. Review semantic binding.
3. Compile với `--self-reconstruction`.
4. Execute đúng một atomic OfficeCLI batch.
5. Diff paragraph, run, table, cell, equation, picture, field, section và preserved package parts.
6. Render original và reconstruction, sau đó thực sự review cả hai.
7. Chỉ sinh qualification khi mọi gate đều `PASS`.
8. Chạy lại `style_noidung.md` bằng qualification vừa được chấp nhận.

Exit criteria:

- `template.qualification.json` có `qualified=true`;
- content build không cần `--allow-unqualified`;
- `fidelity-report.json` có verdict `PASS` và visual `accepted`;
- V1 regression vẫn khớp baseline.

### P1 — Holdout và performance

**Trạng thái: `PARTIAL`.** Cold-run benchmark đã có; chưa có cache/warm-run và chưa chọn holdout
đạt support boundary.

- Chọn ít nhất một template một-section chưa được dùng khi phát triển để làm blind holdout.
- Chạy cùng qualification, content build, readback và visual workflow.
- Cache profile theo template SHA, OfficeCLI version và capability-probe hash.
- Gom các query readback độc lập vào số lần mở tài liệu ít nhất có thể mà không làm yếu verifier.
- Ghi riêng cold-run và warm-run performance.

Mục tiêu performance ban đầu:

- cold run dưới 12 giây cho fixture cỡ `style`;
- warm run dưới 6 giây khi profile hợp lệ đã được cache;
- parse, bind và compile không vượt 10% tổng thời gian;
- mọi tối ưu phải giữ nguyên số lượng và kết quả critical gates.

### P2 — Mở rộng support boundary

**Trạng thái: `PENDING`.** Các refusal hiện tại đã được ghi nhận và đúng fail-closed policy; chưa
triển khai thêm writer/capability cho các case này.

Chỉ thực hiện sau khi `style` và holdout đạt `PASS`:

- `no_style`: thêm recipe/probe cho `BlockQuote`, `CodeBlock`, list, heading level 3 và các role bị
  thiếu; `\tag` vẫn phải bị từ chối cho tới khi OfficeCLI chứng minh được round-trip.
- `test`: xây insertion-slot model cho multi-section/front matter và probe `widowControl`.
- Thêm bookmark, content control hoặc marker paragraph theo từng fixture có bằng chứng, không
  hardcode vị trí.

## 21. Gói bằng chứng trước khi giao hoặc đánh giá

Không tuyên bố V2 hoàn tất chỉ dựa trên một file DOCX nhìn có vẻ đúng. Gói đánh giá tối thiểu gồm:

- strict-fidelity specification và capability matrix;
- accepted `template.qualification.json`;
- reviewed `content.binding.json`;
- deterministic `officecli-plan.json` và atomic execution receipt;
- `fidelity-report.json` có verdict `PASS`;
- contact sheet của original, reconstruction và content output đã được review;
- fault-injection report;
- V1 regression result;
- cold/warm performance report và command tái lập.

Nếu chưa có self-reconstruction và holdout `PASS`, trạng thái phải được mô tả là
`strict-fidelity prototype` hoặc `LIMITED`, không phải production-ready hay V1 replacement.

## 22. Handoff cho agent triển khai tiếp

Agent tiếp theo bắt đầu bằng cách đọc theo thứ tự:

1. mục 1.1–1.3 của tài liệu này;
2. `STRICT_FIDELITY_SPEC.md`;
3. `DOCX_FIDELITY_V2_SUPPORT_MATRIX.md`;
4. `docx_fidelity_v2/README.md`;
5. performance/fault reports và các artifact `style_self` đã liệt kê ở trên.

Thứ tự triển khai tiếp theo (mục 1–7 của vòng trước đã xong):

1. **Chọn holdout.** Một template một-section chưa dùng khi phát triển, qualify nó bằng đúng
   workflow self-reconstruction, rồi build content vào. Đây là việc còn lại lớn nhất của DoD.
2. **Tìm cặp content/template hỗ trợ equation** để có một strict content-build `PASS`. Hoặc lấy
   một template có equation, hoặc dựng content không có equation. Không được nới gate equation.
3. **Fault injection cho cơ chế mới**: hỏng preserved field region, mất bookmark target, đổi
   break kind, đổi một property trên một phần dòng, sửa raw fallback XML. Mỗi cái phải bị bắt.
4. **Cache và warm run**: cache profile theo template SHA + OfficeCLI version + capability hash.
   Verifier chiếm 53,5% thời gian; gom readback lại mà không làm yếu gate.
5. **`tblLook` flags**: hiện là non-critical divergence. Nếu một template phụ thuộc banded row
   thì phải tìm đường ghi thật hoặc tuyên bố `UNSUPPORTED`.
6. **Bookmark span nhiều đoạn**: V2 ghi point bookmark. Nếu cần span thật thì phải thêm
   `bookmarkEnd` operation hoặc raw fallback có readback.
7. Chỉ sau khi holdout đạt `PASS` mới mở rộng support boundary (P2).

Các command kiểm tra bắt buộc trước mỗi commit:

```bash
python3 -m unittest discover -s tests -v
python3 experiments/skill-eval/scripts/run_evals.py --stage units
python3 docx_fidelity_v2/validate_artifact.py <artifact...>
git diff --check
```

Tái lập self-reconstruction đã được qualify:

```bash
python3 docx_fidelity_v2/run_pipeline.py \
  --template experiments/templates/style_format_template.docx \
  --role-map experiments/templates/style_format_template.map.json \
  --role-overlay experiments/templates/style_format_template.roles.v2.json \
  --capabilities officecli-capabilities.json \
  --review experiments/templates/style_format_template.self-review.json \
  --workdir experiments/docx-fidelity-v2/runs/style_self \
  --self-reconstruction --render --visual-review accepted
```

Lưu ý: `--visual-review accepted` là một lời khẳng định rằng có người đã thực sự so sánh hai
bản render. Truyền nó mà không nhìn là làm hỏng đúng cái gate đã bắt được lỗi `caps` của title.

Khi thay đổi writer, verifier, skills hoặc support boundary, phải chạy lại V1 build regression
ngoài unit tests. Không được sửa/squash checkpoint `ddcdc3c`.

Lưu ý artifact benchmark dưới `experiments/docx-fidelity-v2/runs/` hiện tồn tại trong workspace
nhưng bị Git ignore; hai báo cáo Markdown và baseline manifest mới là evidence đã commit. Nếu agent
làm việc từ clone khác, cần tái tạo runs bằng command trong `docx_fidelity_v2/README.md`.

Sau mỗi milestone, agent phải cập nhật lại cả trạng thái tại heading tương ứng và bảng tiến độ
tổng ở mục 1.2; không chỉ ghi kết quả trong commit message.
