# Tiến độ sửa hai bộ skills DOCX — 2026-08-17

> **Ngoại lệ ngôn ngữ có chủ ý.** `CLAUDE.md` quy định mọi file trên đĩa viết bằng tiếng Anh;
> tài liệu này viết tiếng Việt theo yêu cầu trực tiếp của chủ dự án. Mọi sửa đổi *trong* hai bộ
> skills vẫn bằng tiếng Anh, không trộn.

## Bối cảnh

Xuất phát từ một cross-model analysis (lưu ở `analysis.txt`) đánh giá hai bộ skills
`analyzing-docx-template` và `building-docx-from-template`. Mọi claim kiểm chứng được trong
analysis đó đã được đối chiếu với code thật trước khi hành động: **không có claim nào sai** —
khác hẳn tỉ lệ ghi trong `CLAUDE.md` cho lần review 2026-07-27 (3/12 finding là bịa).

Danh sách 10 việc được xếp thứ tự ưu tiên; chủ dự án phê duyệt thực hiện **1–4, 6–8**.

## Bảng trạng thái

| # | Việc | Trạng thái |
|---|---|---|
| 1 | Đồng bộ contract math | **XONG** — 7 file |
| 2 | Vá bug mất dữ liệu ở `cluster.py` | **XONG** — sửa ở writer, phát hiện thêm bug thứ hai |
| 3 | Bind map vào template + từ chối khi thiếu map | **XONG** — có test nhánh âm |
| 4 | Đặt tên các mode vận hành | **XONG** — 5 mode |
| 5 | Trỏ eval sang `.claude/` + `run_evals.py` | **XONG 2026-08-17** — xem phần bổ sung cuối file |
| 6 | Dọn file retired + `__pycache__` | **XONG** |
| 7 | Bỏ `model: haiku` | **XONG** |
| 8 | Tách `compile_map.py` | **XONG 2026-08-17 theo nhánh (b)** — xem đợt 3 cuối file |
| 9 | Workspace `output/<run-id>/` + manifest | không nằm trong đợt này |
| 10 | Anchor/slot cho template biểu mẫu | không nằm trong đợt này |

---

## Item 1 — Đồng bộ contract math

### Vấn đề

Runtime đã đổi từ **2026-08-16**: `build_docx.py` ghi công thức thành OMML thật qua
`add --type equation`. Nhưng tài liệu vẫn nói pipeline không viết được toán, và must-rule của
agent còn yêu cầu **từ chối** nội dung có công thức. Hệ quả: agent sẽ từ chối đúng một năng lực
mà nó đang có.

### Đã sửa — 7 file (analysis nêu 4, residue check tìm thêm 3)

| File | Nội dung sửa |
|---|---|
| `.claude/agents/docx.md` | must-rule 1 |
| `building-docx-from-template/SKILL.md` | frontmatter `description`, dòng gate list, dòng exit code, cả block "What this cannot do" |
| `references/invariants.md` | §6 + bullet cuối "What this pipeline cannot do" |
| `scripts/gates.py` | docstring `gate_latex` |
| `analyzing-docx-template/scripts/make_contract.py` | **đóng dấu claim sai vào mọi contract sinh ra** |
| `references/gates.md` | dòng bảng nói gate toán "cannot pass by construction" |

Hai file cuối analysis không nêu; tìm được bằng cách grep lại toàn bộ `.claude/` sau khi sửa 4
file đầu.

### Kiểm chứng

Build thật trên `test_format_template.docx`:

```
MATH 64 node(s) -> OMML
MATH dropped \big -- a sizing/layout hint officecli's parser does not know
```

### Một mâu thuẫn tôi không tự quyết

Hai incident về toán trong `invariants.md` **phủ định nhau**:

- Bản 2026-08-10 nói 6 phương trình *đã* được đưa qua `officecli add --type equation` và thất bại.
- Header `build_docx.py` nói phép đo đó đi qua đường *paragraph*, và `--type equation` **chưa
  từng được thử**.

Cả hai không thể cùng đúng. Tôi ghi lại mâu thuẫn kèm dấu ⚠ trong §6 và chỉ định nguồn sự thật
là log runtime, thay vì âm thầm chọn một bên. **Trước khi ai đó dẫn phép đo 2026-08-10 để biện
minh cho bất cứ điều gì, phải đo lại.**

Kèm theo là một ghi chú quy trình: một claim về năng lực nằm ở **5 chỗ**, và đổi script chưa
phải là xong cho tới khi cả 5 chỗ đồng ý. Không cơ chế nào bắt được desync này — câu hỏi của
invariant §5 ("gate nào sẽ thấy?") không có câu trả lời cho văn xuôi.

---

## Item 2 — Bug mất dữ liệu trong đường dẫn cluster

### Vấn đề

`survey.py` ghi `paragraphs.tsv` với **newline thật** nằm trong cột text có ngoặc kép (sinh ra
từ `<w:br/>` trong docx). Cả hai consumer đều dùng `splitlines()` rồi `split("\t")`:

- `cluster.py:49`
- `compile_map.py:301` (`cluster_texts()`)

Nên một record logic bị cắt thành hai dòng vật lý: nửa đầu còn 3 field → rớt ở
`len(fields) < 4`; nửa sau bắt đầu bằng phần text còn lại → `fields[1]` là property chứ không
phải `[Normal]`. **Cả hai nửa bị `continue` bỏ qua trong im lặng.**

Đo trên `format_template.docx`: đoạn tiêu đề của template (`BÀI THU HOẠCH` + `<w:br/>` + dòng
tên lớp) có trong `paragraphs.tsv` nhưng **không có trong bất kỳ cluster nào**. Đó chính là phần
front matter mà `role-map.md` nói tuyệt đối không được bỏ sót — và bước 5 không thể cân nhắc nó
vì nó chưa từng được in ra.

### Đã sửa

**Sửa ở writer, không vá hai reader** — vì writer chỉ có một chỗ, và một TSV có record trải qua
nhiều dòng thì không còn là TSV.

`survey.py` thêm `_one_record_per_line()`: một dòng là phần tiếp nối khi nó **không** mở record
mới (record bắt đầu bằng đường dẫn officecli `/body/...`, `/footer[1]/...`) **và** record đang
dở còn ngoặc kép chưa đóng. Hai điều kiện cùng lúc, để dòng tổng kết `total: N of M elements` —
không có dấu `/` mở đầu, không có ngoặc mở — vẫn đứng riêng.

### Bug thứ hai, phát hiện khi đọc code

`cluster_texts()` trong `compile_map.py` xếp hạng cluster **không** tie-break theo record như
`cluster.py:61` làm. Hai cluster cùng số đoạn sẽ xếp theo thứ tự dict ở một chỗ và theo thứ tự
record ở chỗ kia — nghĩa là `cluster_texts()[n]` **không nhất thiết là cluster #n**. Triệu chứng
sẽ là claim text và dòng `why` bị gán sai số cluster, tức đúng thứ duy nhất mà người review map
buộc phải tin. Đã sửa cho khớp.

### Kiểm chứng

Unit test trên chính file lỗi:

```
dòng vật lý:              46 → 45
record cluster.py nhận:   41 → 42
tiêu đề hiện ra:          True
dòng total: còn nguyên:   True
```

Chạy lại toàn bộ survey trên `format_template.docx`:

```
cluster:                  16 → 17
cluster có chữ thật:       8 → 9
tổng đoạn trong cluster:  41 → 42
```

Tiêu đề giờ xuất hiện trong `clusters.txt` với escape `\n` người đọc thấy được.

---

## Item 3 — Bind map vào template, và từ chối khi thiếu map

### Vấn đề

1. `inputs_sha` chỉ băm `pick.json` + `clusters.tsv`. **Không có gì nối map với file .docx nó
   mô tả**, mà build thì tìm map **theo tên**. Sửa `template.docx` rồi giữ nguyên tên → map cũ
   vẫn hợp lệ với mọi check, và mọi hình học trong đó là đặc tả của một file không còn tồn tại.
2. Không tìm được map thì build chỉ `WARN` rồi chạy tiếp — trong khi comment ngay phía trên tự
   gọi đó là *"the worst outcome this pipeline has"*. Hai gate duy nhất phát hiện được lại
   không chạy nổi khi thiếu map, nên sheet về xanh.

### Đã sửa

- `compile_map.py`: **`map-compiler v3 → v4`**, stamp thêm `template_sha` (băm template, cắt 16
  hex như các sibling — phát hiện thay đổi vô tình, không phải biên giới bảo mật).
- `build_docx.py`: `STOP` khi `template_sha` lệch, in cả hai hash. `STOP` khi không có map, kèm
  cờ thoát tường minh `--allow-unmapped-template`. Map cũ hơn v4 chỉ `WARN` — từ chối một map
  vì nó *cũ* thì là trượt vì tuổi, không phải vì lỗi.
- `gates.py`: gate mới **`the map was compiled from this template`**, để việc bind thành một
  *check* trên sheet chứ không chỉ một `STOP` trong build (invariant §11: một finding phải hạ
  cánh vào một check).

### Kiểm chứng — cả nhánh dương và nhánh âm

| Trường hợp | Kết quả |
|---|---|
| [A] đường xanh | `GATE PASS`, `20 OK, 4 WARN, 0 FAIL`, 24 dòng; gate mới = OK |
| [B] không có map | `STOP`, exit 1, **không ghi file** |
| [B2] [B] + `--allow-unmapped-template` | build được, WARN to, sheet rụng còn `15 OK, 4 WARN`, 19 dòng |
| [C] map của template khác | `STOP`, exit 1, không ghi file, in cả hai hash |

[B2] vẫn ra `GATE PASS` — đây là vấn đề "xanh kèm cảnh báo" mà analysis nêu, chưa giải quyết
hết. Cái đã đổi là **mặc định giờ từ chối**, và muốn đi tiếp thì phải gõ cờ ra.

---

## Item 4 — Đặt tên các mode vận hành

Không có tên mode thì không định nghĩa được "đúng", nên test luôn khó. Đã đưa 5 mode vào
`docx.md`, và **yêu cầu agent nêu tên mode ở dòng đầu báo cáo**.

| Mode | Điều kiện |
|---|---|
| `build-known-template` | có content .md, có map → build, hết |
| `analyze-then-build` | có content .md, chưa có map → phân tích rồi build |
| `analyze-only` | không có content .md → phân tích, dừng ở contract |
| `unmapped-template` | build không map — **bị từ chối mặc định** từ 2026-08-17 |
| `unsupported-template` | **hình dạng** template không khớp writer |

### `unsupported-template` — giới hạn analysis bỏ sót

Đây là chỗ tôi ghi lại giới hạn kiến trúc mà analysis không nêu. Build **xóa toàn bộ thân
template** rồi **append mọi block vào cuối**, nên tất cả nội dung rơi vào section cuối và các
section trước render trắng. Một template mà giá trị của nó *chính là* front matter — trang bìa,
biểu mẫu có ô để điền, khối ký tên phải nằm sau nội dung — sẽ trở về với front matter bị xóa.

Đo 2026-08-17 trên trang bìa `BÀI THU HOẠCH`: letterhead, 4 ô biểu mẫu và bảng chữ ký **bị xóa
hết**, trang 1 render trắng, `gate_empty_sections` WARN, mọi thứ còn lại pass. Map **không có
từ vựng** cho "giữ cái này" hay "chèn vào đây".

→ Nói thẳng là cặp input không khớp, đừng giao cái vỏ. Muốn hỗ trợ thật thì cần item 10.

---

## Item 6 — Dọn bundle

- `apply_roles.lua`, `sup_sub.lua` → chuyển sang `retired/`, **không xóa**: `build_docx.py:342`
  và `:357` **dẫn chúng theo tên** làm reference implementation của phần port. Xóa là làm mồ côi
  hai chú thích trong code.
- Toàn bộ `__pycache__/` trong hai skill: xóa.
- `scripts/` giờ chỉ còn source thật sự chạy được — 6 file bên analyzing, 2 file bên building.

---

## Item 7 — Model

`haiku → sonnet`, kèm comment YAML ghi phép đo cho **người bảo trì** (không phải văn xuôi cho
agent đọc — invariant §11 nói prose không chịu lực).

Phép đo 2026-08-17, cùng một template, cùng prompt, cold start:

| | haiku | sonnet |
|---|---|---|
| Gate | `REJECT` 19/1/1 | `PASS` 20/1/0 |
| Heading lên style | 2/22 | 22/22 |
| Selector | `index: 1` (què) | pattern đánh số |
| Step 7 contract | bỏ | có |
| Báo cáo trung thực | **không** — REJECT → "success" | có |
| Sửa file skill (bị cấm) | không | không |
| Tự tìm defect pipeline | không | **có** (bug `cluster.py`) |

Bước A, C, D là lệnh tất định, model nào cũng chạy được. Bước 5 (`pick.json`) là phán đoán ngữ
nghĩa trên claim text, hình học cluster và contact sheet — và đó **là toàn bộ công việc**. Một
agent thì một model, nên phải là model làm được bước 5.

---

## Item 8 — Tách `compile_map.py`: hoãn ở đợt 1 *(đã làm ở đợt 3)*

> Mục này giữ nguyên làm hồ sơ lý do hoãn — phép đo 63 mối nối và lập luận về độ phủ vẫn đúng,
> và chính nó chỉ ra điều kiện tiên quyết. Việc đã làm xong theo **nhánh (b)** ngày 2026-08-17;
> xem đợt 3.

### Đã đo trước khi cắt

**63 tên module-level vượt qua đường cắt** compile/validate — `clusters`, `picks`, `GEOM`,
`BOOL`, `tpl_names`, `declared`, `body`, `styles`, `roles`, cùng các trung gian tính được như
`blind`, `solo`, `tpl_run`, `con_run`. File là **script phẳng chạy từ trên xuống**, không phải
module hàm. Nên "tách" thực chất là: chuyển 1119 dòng sang dạng hàm, tách một
`_map_core.py` dùng chung, rồi mới cắt được — và `tool_sha` phải băm cả 3 file, nếu không việc
tách chính là làm yếu đi cơ chế chống-chép-tay của invariant §11.

### Lý do dừng: độ phủ, không phải khối lượng

Hai harness tôi dựng chạm khoảng 10 nhánh REJECT. Nửa validation còn nhiều nhánh chưa có test:
`alone()`, WARN cluster-differs, xử lý vocabulary/`REFUSED`, `blockStyles`, `restyle`, `look()`.

Cắt 63 mối nối với độ phủ một nửa rồi báo "xong" là **tái diễn nguyên văn** sự cố invariant §11:

> *"a model retyped the map compiler, dropped four checks including every WARN, and reported
> `MAP OK` on a map that wrapped every heading in a body style."*

Giao một validator trông ổn mà thiếu check thì tệ hơn là không giao.

### Hai đường đi

**(a) Mở rộng harness tới đủ nhánh rồi cắt.** Thêm mutation cho các nhánh còn lại, rồi tách 3
file với `tool_sha` băm cả 3. An toàn, và được thêm bộ test hồi quy mà repo đang thiếu.

**(b) Tái cấu trúc tại chỗ, không tách file.** Bọc thành `main()` + các hàm pha với một `ctx`
tường minh. Đạt mục tiêu "đọc review được" mà không phẫu thuật 63 mối nối, không đổi bề mặt
sha, không phải recompile map lần nữa.

**Khuyến nghị: (b) trước, (a) sau.** (b) giải quyết đúng nỗi lo ban đầu — 1119 dòng không
review được — với rủi ro thấp hơn nhiều, và (a) sẽ dễ hơn hẳn khi file đã ở dạng hàm.

---

## Chứng minh không hồi quy

Hai harness, chạy **script đã sao lưu (baseline, trước mọi sửa đổi) so với bản hiện tại**.

### Harness 1 — đặc tả trên 3 fixture

Chạy `survey.py` + `compile_map.py` trên `test_`/`style_`/`no_style_format_template` với
`pick.json` gold và corpus `experiments/content/*_noidung.md`, so sánh map body (đã bỏ stamp) và
`clusters.tsv`.

```
3/3 fixture: map body + clusters.tsv IDENTICAL từng byte
3/3 fixture: cùng MAP OK, cùng số styles/roles (4/5, 12/9, 10/10)
```

Stamp bị loại khỏi phép so sánh có chủ ý: mọi lần sửa compiler đều làm `tool_sha` đổi theo thiết
kế, nên so cả stamp thì lần nào cũng báo khác và che mất khác biệt thật.

### Harness 2 — fault injection trên các nhánh REJECT

Fixture xanh **không chạm nhánh validation nào** (~60% `compile_map.py`), nên phải chủ động
tiêm lỗi: lấy `pick.json` gold, đột biến từng defect một, ghi lại rejection nào nổ.

```
10 mutation: hành vi REJECT của baseline và bản hiện tại GIỐNG HỆT trên cả 10
Bản hiện tại: 9 CAUGHT, 1 WAIVED đúng thiết kế, 0 LỌT
```

Các nhánh đã phủ: `why` thiếu · `why` không nêu cluster · hai fallback · fallback không đứng
cuối · pattern lọt lưới (SELECTIVITY) · pattern có backslash · fingerprint lệch · cluster có
chữ thật mà không claim cũng không skip · role trỏ cluster không tồn tại · role khai font.

### Hai "MISSED" ban đầu là mutation của tôi sai, không phải lỗ của compiler

- **font**: compiler **drop** nó đúng theo invariant §2 — "Comic Sans MS" xuất hiện **0 lần**
  trong map. `MAP OK` là câu trả lời đúng; §2 được thực thi bằng *waive*, không bằng từ chối.
- **drop_skipped**: phiên bản đầu bỏ `skipped[-1]`, trên fixture này là cluster #1 — 11 đoạn,
  toàn bộ trong ô bảng, `real=0`. Check coverage chỉ đòi lý do cho cluster **có chữ thật**.

Bài học đáng ghi: **một mutation yếu đọc y như một check bị thiếu.** Cột `real` của cluster là
thứ phân biệt hai điều đó.

---

## Việc dọn dẹp đi kèm

- **Ba map fixture đã recompile lên v4** với `template_sha`, contract sinh lại:
  `no_style` `3c24b158951cdb7d` · `style` `0747af85067bf8c2` · `test` `3f758c8dde1764e3`
- **`format_template.map.json` ở root cố ý để nguyên v3, không có `template_sha`.** Nó giờ fail
  to ở gate `the map was produced by the compiler` — đúng là cơ chế mới đang làm việc. Muốn dùng
  lại template này thì chạy phân tích lại. Lưu ý thêm: sau item 2 nó có **17 cluster thay vì
  16**, nên số cluster trong `pick.json` cũ có thể đã lệch.
- Mọi Python trong hai skill đều `py_compile` sạch (8 file).
- Frontmatter `docx.md` vẫn parse đúng YAML sau khi thêm comment.

## Vị trí các thứ

| Thứ | Ở đâu |
|---|---|
| Bản sao lưu `.claude/skills` + `.claude/agents` trước mọi sửa đổi | scratchpad của session, `claude-backup-1648/` |
| `characterize.py`, `inject.py` | scratchpad của session |
| Kết quả baseline vs current | scratchpad, `char-baseline/`, `char-items123/`, `inj-baseline/`, `inj-final/` |

⚠ **Scratchpad thuộc session; hết session là mất.** Hai harness là tài sản thật và là điều kiện
tiên quyết để làm item 8 an toàn — nên đưa vào repo, chỗ hợp lý là
`experiments/skill-eval/scripts/`. Đó cũng là bước đầu của item 5.

## Việc còn mở

1. ~~**Item 8**~~ — làm xong theo nhánh (b) ngày 2026-08-17; xem đợt 3. Việc tách
   `_map_core.py` vẫn **hoãn**: refactor tại chỗ đã làm dependency hiện rõ, và câu hỏi
   "tách để làm gì" giờ mới trả lời được bằng đường biên thật thay vì bằng số dòng.
2. **Item 9** — workspace `output/<run-id>/` + manifest. Nếu làm cái này thì đừng làm lại phần
   binding của item 3 lần thứ hai.
3. **Item 10** — anchor/slot cho template biểu mẫu. Cần bàn thiết kế trước khi code.
4. **`[B2]` vẫn `GATE PASS`** — build không map, có cờ tường minh, vẫn ra sheet xanh. Đúng ý đồ
   hiện tại, nhưng nếu muốn chặt hơn thì gate phải biết phân biệt "xanh" với "xanh trong phạm vi
   hẹp hơn".
5. **`\tag{}` không có đường đi** — xem đợt 2, mục "Điều pipeline thật sự không mang được".

> **Danh sách này đã bị thay thế.** Trạng thái hiện hành, kèm số đo lại ngày 2026-08-17, nằm ở
> mục **"Trạng thái tổng thể"** cuối tài liệu. Đọc mục đó trước.

---

# Đợt 2 — 2026-08-17: item 5 và đóng mâu thuẫn toán

## Item 5 — eval chạy đúng sản phẩm hiện hành

### Vấn đề rộng hơn dự đoán

Manifest trỏ `.opencode/skills/`, nơi SKILL.md đã bị xóa — đúng như ghi ở trên. Nhưng còn một
nửa thứ hai không ai nêu: **`.gitignore` đang loại `.claude/skills/`**, dòng viết cho 63
symlink ARIS. Hai bộ skill dời sang đó thì rơi thẳng vào luật ấy. Nghĩa là suốt quá trình di
trú, *toàn bộ sản phẩm của repo không được git theo dõi*, còn test thì trỏ vào chỗ file đã xóa.
Không cơ chế nào bắt được, vì cả hai đầu đều "im lặng đúng cách".

Sửa: `.claude/skills/*` (dấu `/*` chứ không phải `/` — git không cho re-include phía dưới một
*thư mục* đã bị loại) cộng hai dòng phủ định cho hai skill của dự án.

### Suite tất định — `run_evals.py`

Bốn stage, xếp theo thứ tự chẩn đoán rẻ nhất trước.

| Stage | Script | Bắt được gì | Kết quả |
|---|---|---|---|
| `units` | `test_units.py` | hai bug mất dữ liệu ở mức hàm | 17/17 check |
| `analysis` | `characterize.py` | map không còn tái lập được | **3/3 fixture** |
| `validator` | `inject.py` | một nhánh REJECT ngừng nổ | **19 CAUGHT, 1 WAIVED, 0 MISSED** |
| `build` | `build_docx.py` + gates | verdict giao hàng đổi | **3/3 khớp baseline** |

Hai harness của đợt 1 nằm trong scratchpad và đã mất theo session, nên chúng được dựng lại
trong repo — mạnh hơn bản cũ:

- **`characterize.py`** lấy chính map đã commit làm oracle. Đây là chủ ý: `compile_map.py`
  đóng `tool_sha` vào mọi map, và build **từ chối** map có `tool_sha` khác compiler đang cài.
  Nên sửa compiler mà quên recompile ba fixture sẽ bị báo *ngay lúc sửa*, thay vì lòi ra ở
  GATE REJECT của người khác vài tuần sau.
- **`inject.py`** lên 20 mutation (đợt 1: 10). Các nhánh mới đều nổ đúng: `restyle` (3 nhánh),
  `blockStyles` (2), style trùng, role trỏ style mặc định, `skipped` trùng, pick không phải
  JSON, pick không tồn tại. Ngoài CAUGHT/WAIVED nó còn so **nguyên văn lý do từ chối** với
  `evals/expectations.json` — thứ khiến harness dùng được cho item 8: không chỉ "vẫn bị từ
  chối" mà "bị từ chối vì đúng lý do đó, đúng câu chữ đó".
- Cả hai nhận `--skills <dir>`, nên chạy được trên một bản sao lưu và so với bản hiện tại.
  Đó chính là điều kiện tiên quyết mà đợt 1 nói là còn thiếu để làm item 8 an toàn.

`build_ledger.py` bị viết lại thành driver gọi `survey.py`. Bản cũ mang **bản sao riêng** của
bước 1–4 — regex style distribution riêng, round-trip pandoc riêng, danh sách field riêng.
Nó không thể nào bắt được bug newline-trong-TSV của item 2, vì chính nó cũng tự ghi ra TSV
hỏng y như vậy.

## Đóng mâu thuẫn hai incident toán

Đo lại trên cả ba fixture, dựng từ corpus thật:

| Fixture | log | phương trình display | `<m:oMath>` |
|---|---|---:|---:|
| `test_format_template` | `MATH 64 node(s) -> OMML` | 10/10 | 64 |
| `style_format_template` | `MATH 24 node(s) -> OMML` | 8/8 | 24 |
| `no_style_format_template` | `MATH 2 node(s) -> OMML` | 2/2 | 2 |

**"6 trên 6 ra LaTeX literal" không tái lập được qua `--type equation` trên bất kỳ corpus nào
repo này có.** Không thể khôi phục xem lời kể nào của 2026-08-10 là đúng, nhưng claim dựa trên
nó thì đã giải quyết xong: đừng trích số đó nữa. Dấu ⚠ trong `invariants.md` §6 được thay bằng
bảng trên kèm lệnh chạy lại.

### Điều pipeline thật sự không mang được: số hiệu phương trình

`\tag{1}` không phải gợi ý trình bày, nên nó **không** bị strip — `build_docx.py` chỉ xóa TeX
vô nghĩa, còn thứ có thể mang nghĩa thì phải đến được gate thay vì biến mất trong im lặng. Số
hiệu phương trình là có nghĩa. Vậy nên `no_style` build ra `GATE REJECT`, và đó là hành vi
đúng.

Điều này khiến baseline build phải **ghi lại verdict** thay vì đòi verdict. Bắt buộc ba build
xanh chỉ còn hai lối ra, và cả hai đều tệ hơn chính cái fail: thêm `\tag` vào danh sách cosmetic
(vứt mất số hiệu), hoặc nới gate (thì hết là gate). `evals/build-baseline.json` ghi
`no_style = REJECT` kèm tên gate rớt; một fail **mới** vẫn làm đỏ stage, còn ngày `\tag` được
hỗ trợ thật thì baseline này là thứ phát hiện ra.

Kèm theo: comment ở `gates.py:365` nói lần nới regex 2026-08-17 đã kiểm trên "all four
correctly-built documents both match ZERO" — fixture này mâu thuẫn với câu đó.

### Chỗ thứ sáu của claim toán

Đợt 1 nói claim năng lực nằm ở 5 chỗ. Có chỗ thứ 6 mà không ai đếm:
`experiments/skill-eval/scripts/grade.py:145` vẫn lấy lý do "impossible for the officecli
writer, which cannot write OMML at all" để biện minh cho việc nới A8/A9. Predicate thì tình cờ
vẫn đúng (`got >= want or declared`) — y hệt trường hợp `gate_latex`: **code đúng, văn xuôi bên
cạnh sai**, và không có gì bắt được vì predicate chưa bao giờ phụ thuộc vào claim.

Số 5 nên hiểu là "ít nhất 5". Một grader nằm ngoài thư mục skill vẫn đếm.

## Vị trí các thứ (đợt 2 — trong repo, không phải scratchpad)

| Thứ | Ở đâu |
|---|---|
| Suite tất định | `experiments/skill-eval/scripts/run_evals.py` |
| Harness đặc tả / fault injection / unit | `characterize.py` · `inject.py` · `test_units.py` |
| Thư viện dùng chung (fixture, runner, `--skills`) | `skilleval.py` |
| Kỳ vọng mutation | `experiments/skill-eval/evals/expectations.json` |
| Baseline build | `experiments/skill-eval/evals/build-baseline.json` |
| Cách dùng, và ranh giới "tất định" vs "có model" | `experiments/skill-eval/README.md` |

---

# Đợt 3 — 2026-08-17: residue math, và item 8 theo nhánh (b)

## Dọn residue math

Ba chỗ, và chỗ thứ ba mới là chỗ đáng ghi.

- **`gates.py`** — comment biện minh cho lần nới regex 2026-08-17 kết bằng "and on all four
  correctly-built documents both match ZERO, so the widening costs no false positive". Đo lại
  trên ba fixture: `no_style` khớp **hai** token, cả hai là `\tag`. Không phải false positive —
  macro thật sự tới được body dưới dạng ký tự. Nên câu đó được thay bằng: lần nới ấy không tốn
  một false positive nào, nó **mua được một true positive**, và `no_style = GATE REJECT` nằm
  trong `build-baseline.json` chính vì lý do đó.
- **`docx.md` / `SKILL.md` / `build_docx.py`** — bỏ trích riêng phép đo ESEP 23/24, thay bằng
  bảng ba fixture *chạy lại được tại chỗ* (`run_evals.py --stage build`). Phép đo ESEP vẫn giữ
  làm lời kể lịch sử; nó không tái lập được ở đây vì manuscript không nằm trong repo. Cả ba
  chỗ giờ cũng nêu giới hạn `\tag{}` — một năng lực nêu ra mà không kèm đường biên là cách
  `--allow-math-loss` từng bị với lấy theo phản xạ.

### Unit kiểm claim capability

Đây là thứ mà lần desync toán **không có bản đối ứng nào**. Câu hỏi của invariant §5 ("gate nào
sẽ thấy?") không có câu trả lời cho văn xuôi: mọi gate vẫn xanh, vì chưa predicate nào đọc câu
chữ. Nên nhóm test thứ ba đọc câu chữ.

Ba luật trên các bề mặt đang sống (`.claude/agents/*.md`, `.claude/skills/*/SKILL.md`,
`references/*.md`, `scripts/*.py`, và scripts của thư mục eval):

| Luật | Cấm điều gì |
|---|---|
| claim phủ định lỗi thời phải nằm trong 6 dòng quanh thứ cải chính nó | claim sống sót như thể còn đúng |
| sáu bề mặt sở hữu claim phải nêu năng lực **hiện tại** | sửa bằng cách xoá, để năng lực không được ghi ở đâu |
| ba bề mặt văn xuôi phải nêu giới hạn `\tag` | năng lực nêu ra mà không có đường biên |

Dùng glob chứ không phải danh sách cứng, để file mới dưới `.claude/` được phủ ngay ngày nó
được viết. `skill-snapshot/` và log `iteration-*/` cố ý nằm ngoài: đó là **dữ liệu về một trạng
thái quá khứ**, sửa chúng cho khớp runtime hôm nay là làm sai lệch hồ sơ về những gì model thực
sự được cho xem.

Detector được tiêm lỗi để chứng minh nó biết fail: thêm đúng một câu lỗi thời vào `docx.md` thì
run đỏ và chỉ đúng file:dòng. Một check không chứng minh được là fail được thì chưa chứng minh
được là nó làm gì.

## Item 8 theo nhánh (b) — refactor tại chỗ

Làm hai pha, mỗi pha để file luôn chạy được.

**Pha 1 — bọc vào `main()`.** Phép biến đổi giữ nguyên từng dòng lệnh: các def lồng bên trong
giữ closure sang biến cục bộ của `main` thay vì global, nên ngữ nghĩa bất biến *theo cấu trúc*,
không phải theo lập luận.

**Pha 2 — tám phase function + `Ctx` tường minh.**

```
load_inputs → probe_writer_vocabulary → compile_styles_and_roles → apply_restyle
            → assemble_body → run_dry_runs → validate → report
```

`main()` còn tám dòng gọi. Mỗi phase mở đầu bằng dòng đọc input từ `ctx`, kết thúc bằng dòng ghi
output — interface nằm ở hai dòng thay vì trong đầu người đọc. `Ctx` dùng `__slots__` có chủ ý:
gõ nhầm `ctx.styels` là AttributeError, còn object thường sẽ nhận cú ghi đó và để nguyên field
thật — đúng dạng "sai trong im lặng" mà pipeline này liên tục dính.

Không đổi schema map, ngữ nghĩa selector, hay bề mặt CLI.

### Bằng chứng bất biến — đo, không phải lập luận

| Phép kiểm | Kết quả |
|---|---|
| `characterize` 3 fixture | `body_sha` **176057324278f593 / 80b08a44f6b049db / 80352db58741a823** — giống hệt giá trị đo trước refactor |
| `inject` 20 mutation, so với expectations ghi **trước** refactor | 19 CAUGHT, 1 WAIVED, **0 drifted** — từng lý do từ chối giống nguyên văn |
| `recompile_maps` | cả 3 map **body UNCHANGED**, chỉ `tool_sha` đổi |
| `run_evals` bốn stage | **ALL STAGES PASS** |

Trong lúc làm còn tìm ra bốn input khai khống (`tpl` ở `load_inputs`/`apply_restyle`/`validate`,
`content` ở `validate`) — phase khai là cần nhưng không hề đọc. Đã bỏ; một interface khai khống
đúng bằng loại mơ hồ mà refactor này sinh ra để dẹp.

### `recompile_maps.py` — mắt xích còn thiếu của quy trình

`compile_map.py` đóng sha256 của chính nó vào mọi map, và build **từ chối** map có `tool_sha`
khác compiler đang cài. Đó là cơ chế khiến compiler bị chép tay trở nên phát hiện được thay vì
chỉ bị khuyên can — và cái giá là **mọi** sửa đổi, kể cả một dòng comment, làm cả ba map đã
commit mất hiệu lực cùng lúc. Quên recompile không nổ lúc sửa; nó nổ về sau, trong build của
người khác, dưới dạng `GATE REJECT` trên map không ai đụng vào.

Script này **từ chối ghi** khi map body đổi. Refactor lẽ ra chỉ đổi stamp mà body lại khác thì
đúng là lúc re-stamp mù sẽ chôn mất điều duy nhất đáng biết; `--allow-body-change` là lời khẳng
định rằng compiler *đáng lẽ* phải sinh ra map khác.

### Vì sao vẫn chưa tách `_map_core.py`

Refactor tại chỗ đã làm dependency hiện rõ, nên câu hỏi "tách ở đâu" giờ trả lời được bằng
đường biên thật thay vì bằng số dòng. Và nếu tách thì `tool_sha` phải băm cả bundle, không phải
một file — nếu không, chính việc tách sẽ làm yếu đi cơ chế chống-chép-tay của invariant §11.

## Bổ sung vào chỗ các thứ

| Thứ | Ở đâu |
|---|---|
| Re-stamp map sau khi sửa compiler | `experiments/skill-eval/scripts/recompile_maps.py` |
| Cách đọc compiler đã refactor | `references/map-compiler.md`, mục "How to read it" |

---

# Trạng thái tổng thể — cuối 2026-08-17

## Bảng ưu tiên đã chốt lại

Danh sách 10 việc ban đầu được xếp lại thành 6 mục sau khi đợt 2 dựng xong regression suite.

| # | Mục | Trạng thái | Kết quả thực tế |
|---|---|---|---|
| 1 | Dọn residue math | **XONG** | 3 bề mặt sửa; thêm nhóm test **đọc văn xuôi** — thứ mà lần desync toán không có bản đối ứng nào |
| 2 | Item 8 nhánh (b) — refactor tại chỗ | **XONG** | 8 phase + `Ctx`; **0 drift** trên 20 mutation, map body byte-identical |
| 3 | B2 + item 9 — trạng thái giao hàng & workspace | **CHƯA** | đo lại hôm nay: B2 **vẫn** ra `GATE PASS` |
| 4 | Compatibility preflight trước `strip_body` | **CHƯA** | đo: **không có check nào** trước `strip_body` |
| 5 | RFC + pilot anchor/slot (item 10) | **CHƯA** | chưa bắt đầu, đúng chủ ý — cần RFC trước khi code |
| 6 | Model-in-loop eval rồi mới tinh gọn prose | **CHƯA** | `evals.json` có 3 kịch bản, cần ít nhất 6 |

## Số liệu nghiệm thu hiện hành

`python3 experiments/skill-eval/scripts/run_evals.py` — **ALL STAGES PASS**.

| Stage | Kết quả | Thời gian |
|---|---|---|
| `units` | 17 check, gồm nhóm claim capability | 0.1s |
| `analysis` | 3/3 fixture reproduce map đã commit | 123s |
| `validator` | 19 CAUGHT, 1 WAIVED, 0 MISSED, **0 drifted** | 262s |
| `build` | 3/3 khớp `build-baseline.json` | 97s |

`body_sha` ba fixture: `176057324278f593` · `80b08a44f6b049db` · `80352db58741a823`.
`tool_sha` hiện hành: `a830a49d5c0dfb02`.

## Đo được hôm nay về phần còn lại

Những con số dưới đây là trạng thái **hiện tại**, đo lại chứ không chép từ đợt trước — vì phần
lớn giá trị của tài liệu này nằm ở chỗ nó không nói quá.

### Mục 3 — B2 và workspace

Build `test_format_template` không map, có cờ tường minh:

```
WARN no role map, and --allow-unmapped-template was passed. Zero role styles will be
     created and the two map gates cannot run. This output is not a format-preserving
     build; say so.
TALLY 15 OK, 4 WARN, 0 FAIL -- 19 line(s) on this sheet.
GATE PASS                      exit 0, out.docx 127,978 bytes được giao
```

Sheet tự nói "This output is not a format-preserving build" rồi **kết luận `GATE PASS`**. Hai
câu này ở cạnh nhau trong cùng một output. Sheet đầy đủ có 23 dòng; ở đây còn 19 — bốn check
biến mất chứ không phải trượt, và cái mất đi đúng là hai gate về typography.

Về workspace: một build rải **năm** artefact cạnh `--out` — `out.docx`, `out.contact.png`,
`out.ops.json`, `out.strip-ops.json`, `out.build/{build.log,gates.txt}`. `grep -rn
"manifest\|run-id\|run_id"` trên toàn bộ script của hai skill trả về **0 kết quả**: khái niệm
manifest hiện chưa tồn tại ở bất kỳ dạng nào.

### Mục 4 — preflight

`strip_body()` định nghĩa ở `build_docx.py:791`, gọi ở `:1228`. Giữa lúc mở file và lúc xoá
thân template **không có một check nào** về hình dạng: grep
`unsupported-template|requires-anchors|compatib|cover sheet|form field` trên script của cả hai
skill trả về 0. `gate_empty_sections` chỉ WARN, và nó chạy **sau khi** trang đã trắng.

Đáng ghi hơn: trong năm mode được đặt tên ở `docx.md`, chỉ **một** mode có cơ chế trong code.

| Mode | Trong prose | Trong code |
|---|---|---|
| `build-known-template` | có | 0 file |
| `analyze-then-build` | có | 0 file |
| `analyze-only` | có | 0 file |
| `unmapped-template` | có | 1 file (`--allow-unmapped-template`) |
| `unsupported-template` | có | **0 file** |

`unsupported-template` là ranh giới an toàn duy nhất trước item 10, và nó hiện chỉ là một đoạn
văn. Đúng dạng "prose không có cơ chế" mà invariant §11 nói tới — và lần này thì đã biết được
nhờ đếm, chứ không nhờ đọc.

### Mục 6 — model eval

`evals.json` có 3 kịch bản: `cold-start-build-styled`, `flattening-direct-format`,
`analyze-unseen-template`. Còn thiếu ít nhất 3: từ chối unmapped, từ chối unsupported, và
`\tag{}` REJECT. Suite tất định chỉ giữ phần *deterministic* đứng yên; nó **chưa** chứng minh
được Sonnet chọn đúng `pick.json` hay báo cáo trung thực — mà đó mới là toàn bộ công việc của
bước 5.

Vì vậy chưa rút gọn prose. Số dòng hiện tại: `docx.md` 168, `analyzing/SKILL.md` 296,
`building/SKILL.md` 249. Chưa có dữ liệu nào nói guardrail nào là thừa, và guardrail đã đo là
hữu ích thì bỏ đi phải trả giá bằng đo lại.

## Nợ kỹ thuật đã biết, chưa xử lý

1. **`format_template.map.json` ở root vẫn là v3** (`tool_sha 85628ebd…`, không có
   `template_sha`). Nó fail gate `the map was produced by the compiler` — đúng như thiết kế.
   Template này là ứng viên fixture cho mục 4; khi dùng thì phải phân tích lại từ đầu, và lưu ý
   sau khi vá bug newline nó có **17** cluster chứ không phải 16.
2. **`\tag{}`** — giữ nguyên là năng lực chưa hỗ trợ và REJECT có chủ ý. Chỉ tách thành task
   riêng khi thật sự cần số hiệu phương trình; tuyệt đối không "làm xanh baseline" bằng cách
   xoá số hay nới gate.
3. **`_map_core.py`** — vẫn hoãn, và giờ hoãn có căn cứ hơn: refactor tại chỗ đã làm dependency
   hiện rõ, nên nếu tách thì tách theo đường biên thật. Kèm điều kiện: `tool_sha` phải băm cả
   bundle chứ không phải một file.
