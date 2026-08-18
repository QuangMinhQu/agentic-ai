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
