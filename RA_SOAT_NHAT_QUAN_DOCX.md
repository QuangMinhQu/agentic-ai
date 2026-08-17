# Rà soát nhất quán ba thành phần DOCX — sau khi chuyển sang officecli-làm-writer

*Viết ngày 2026-08-10, giữa chừng cuộc di trú. Mô tả đúng những gì đang nằm trên đĩa lúc
này, không phải kế hoạch. Mọi con số đều đo được; chỗ nào chưa đo tôi ghi rõ là chưa đo.*

> Tài liệu này tiếng Việt theo yêu cầu, cùng loại với `KIEN_TRUC_SKILLS_*.md`. Mọi file bên
> trong skill vẫn là tiếng Anh vì chúng do model khác đọc và thi hành.

---

## 0. Phán quyết ngắn

**Chưa nhất quán, và đang không nhất quán ở ba chỗ khác nhau về bản chất:**

| Thành phần | Trạng thái | Mức nghiêm trọng |
|---|---|---|
| `agent/docx.md` | **mâu thuẫn trực tiếp** với đường ống mới ở 4 điểm | cao — agent sẽ từ chối đúng việc cần làm |
| `analyzing-docx-template` | **chưa đụng tới**; hợp đồng `map.json` vẫn khớp, nhưng khâu dry-run kiểm bằng động cơ cũ | trung bình — âm thầm sai |
| `building-docx-from-template` | **tự mâu thuẫn bên trong**: Setup đã viết lại cho đường mới, thân bài vẫn mô tả đường cũ | cao — nhưng là dự kiến, đang làm dở |

Bảng công việc còn lại nằm ở §7. Không hạng mục nào là "dọn dẹp cho đẹp"; mỗi cái đều làm
một hành vi sai đi.

---

## 1. `agent/docx.md` — người điều phối

### Nó là gì

114 dòng, `mode: primary`, chạy trên `sglang/Qwen3.6-27B-GGUF`, `temperature 0.1`. Gồm ba
phần: **frontmatter permission** (cái nào được chạy), **must-rules** (luật bất di dịch, cố ý
lặp hai lần ở đầu và cuối file), và **bảng chọn skill**.

Điểm thiết kế đáng giữ, không được đụng vào:

- `permission.skill` xếp **wildcard trước, cụ thể sau**. Đảo lại thì opencode giải mọi skill
  thành deny và **xoá luôn tool `skill`** — đo được 2026-08-03.
- `officecli load_skill*: deny` — nó nạp registry riêng của officecli, không phải skill của
  dự án, và dạy một "sàn chất lượng" sai cho bản thảo khoa học (H1 ≥ 18pt, bìa lấp ≥ 60%).
- Must-rule 5 nói thẳng model này **không có thị giác**, nên câu trả lời trung thực luôn là
  `visual_verification: none`.

### Cái gì đã thành sai

| Dòng | Nội dung hiện tại | Vì sao sai bây giờ |
|---|---|---|
| 58–60 | *"pandoc writes the document; officecli prepares and repairs it"* | **Đảo ngược rồi.** Giờ là pandoc *đọc*, officecli *ghi*. Đây là must-rule số 1 — agent sẽ dùng nó để từ chối chính đường ống mới. |
| 63–69 | *"Cả hai bước PREP … và khối gate chạy nguyên khối"*, *"PREP step 2 nay được biên dịch từ map"* | Đường mới **không còn PREP bước 2**. Việc biên dịch map nay nằm trong `build_docx.py`. |
| 70–72 | *"Mười assertion cộng contact sheet"* | Bộ gate đang được làm lại: bỏ 4 cái đã hết lý do tồn tại, thêm 5 cái đo thiếu. |
| 18–20 | Bình luận: *"Python của đường ống đã nghỉ hưu từng nằm trong `scripts/`; đây là văn bản đọc chính tả trong SKILL.md"* | Python **đã quay lại `scripts/`** — `compile_map.py` 449 dòng và `build_docx.py` 539 dòng. Quyền `python3 *: allow` vẫn đúng, nhưng lý do ghi kèm thì sai. |
| 111–114 | Must-rules lặp ở cuối, chép lại các câu trên | Sai theo, và **sai hai lần** vì cố ý lặp. |

Ngoài ra, dòng 27 `edit: "**/*.docx": deny` vẫn đúng và vẫn cần: agent không được sửa tay
docx; `build_docx.py` ghi qua officecli chứ không qua tool `edit`.

---

## 2. `analyzing-docx-template` — skill bóc tách

### Nó là gì

319 dòng SKILL.md + 4 reference + 1 script. Bảy bước, mỗi bước ghi kết quả ra file; **file
duy nhất do người viết là `pick.json` ở bước 5**.

```
1  SURVEY    template chứa gì / dùng gì          → styles.tsv, used-styles.txt, declared/
1b VOCAB     style nào của pandoc đã bị nhiễm    → bảng verdict clean/POISONED
2  VERDICT   tính, không hỏi                     → verdict.json (2×2 + cờ font)
3  LENS B    round-trip miễn phí                 → roundtrip.md, census.diff
4  ROLES     gom cụm direct formatting           → clusters.tsv, clusters.txt
5  PICK      đặt tên cụm ← quyết định duy nhất   → pick.json
6  COMPILE   compile → đóng dấu → dry-run → validate → <template>.map.json
7  REPORT    sinh contract từ sổ bằng chứng      → TEMPLATE_CONTRACT.md
```

`compile_map.py` v3 (449 dòng) là phần mạnh nhất: **hơn 20 luật từ chối**, gồm style trùng
tên với style template đã có, `basedOn` có chu trình, backslash trong Lua pattern, selector
literal mà chính template trả lời, và kế toán phủ cụm.

### Cái gì vẫn đúng sau khi đổi

Hợp đồng **`<template>.map.json` không đổi**. `build_docx.py` đọc đúng `styles[]`, `roles[]`,
`match{block,level,index,pattern}` và dấu `compiled`. Đây là lý do cuộc di trú không phá skill
này: bản đồ là hợp đồng dữ liệu, không phải hợp đồng công cụ.

### Cái gì đã thành sai hoặc âm thầm lệch

1. **Dry-run bước 6 kiểm bằng động cơ khác động cơ sẽ chạy.** `map-compiler.md` chạy selector
   qua `apply_roles.lua`; bản build mới áp selector bằng Python trong `build_docx.py`. Hai bộ
   khớp Lua-pattern khác nhau về chi tiết → **một selector qua được dry-run vẫn có thể khớp
   khác lúc build**. Đây là loại lệch tệ nhất: nó im lặng.
2. **`as: div|para` trong `role-map.md` là khái niệm của pandoc** (fenced Div mang
   `custom-style`). Đường officecli không có Div; trường này nay vô nghĩa và phải bỏ hoặc
   diễn giải lại.
3. **Ngữ nghĩa `index` chưa từng được ghi.** Nó đếm block thứ N *trong số chưa bị role trước
   giành*, không phải thứ N trong tài liệu. Một run cold-start 2026-08-10 giành nhầm đoạn vì
   chuyện này, chỉ phát hiện được nhờ đọc dòng `CLAIM`.
4. **Bẫy Unicode chưa được ghi.** Text của officecli là NFC; markdown pandoc round-trip thì
   không nhất quán. Pattern tiếng Việt gõ tay có thể **khớp 0 block mà không có triệu chứng
   nào** ngoài một dòng `ROLE … : 0`. `build_docx.py` đã chuẩn hoá NFC cả hai vế; `role-map.md`
   thì chưa nhắc.
5. **Contract không có quy tắc định vị.** `evidence.md:38` ghi `OUT=TEMPLATE_CONTRACT.md` —
   tên cố định trong cwd, trong khi map là `${TPL%.docx}.map.json` và evidence là
   `${TPL%.docx}.evidence/`. Ba template chung thư mục thì đè nhau. Một run đã mở nhầm
   contract của template khác và chỉ thoát nhờ đọc dòng H1 bên trong.
6. **Ba lỗi hiển thị/tài liệu đã xác nhận**: generator cắt cụt tên font nhiều chữ ("Times New
   Roman" → "Times"); step 7 bảo cung cấp `note` mà script không đọc trường đó; `evidence.md`
   nhắc `MANIFEST.txt` mà không khối nào ghi ra.

---

## 3. `building-docx-from-template` — skill build

### Nó đang là gì, ngay lúc này

**Đây là chỗ đang dở nhất.** SKILL.md 319 dòng: khối Setup (dòng 41–66) **đã** viết lại cho
đường mới, toàn bộ phần còn lại **vẫn** mô tả đường cũ.

| Phần | Mô tả gì | Khớp thực tế? |
|---|---|---|
| Setup | `$W` dẫn xuất từ `$OUT`, `$SK` có fallback, `SETUP STOP` | ✅ mới |
| PREP bước 1 | alias ~50 style, audit font, clone viền bảng | ❌ đường mới không cần bước nào trong đây |
| PREP bước 2 | biên dịch map thành `officecli batch` | ❌ đã chuyển vào `build_docx.py` |
| BUILD | `pandoc --reference-doc` + 2 lua filter | ❌ pandoc nay chỉ `-t json` |
| REPAIR | 2 lệnh `raw-set` sửa OMML | ❌ không còn OMML để sửa |
| GATE | 10 assertion trong `gates.md` | ⚠️ 4 cái mất lý do tồn tại, 5 cái còn thiếu |
| `scripts/build_docx.py` | đường ống mới, 539 dòng | ✅ tồn tại, **nhưng không file nào nhắc tới nó** |

Nói cách khác: một agent đọc SKILL.md lúc này sẽ chạy đúng đường ống cũ và không bao giờ biết
`build_docx.py` tồn tại.

### Đường ống mới, đã đo

```
PARSE     pandoc -f markdown -t json        → AST
PLAN      Python: AST + map.json            → ops officecli, log ROLE/CLAIM
PREP      officecli merge tpl out           → giữ nguyên gói mẫu
STRIP     officecli batch remove            → bóc thân, CHỪA paragraph mang sectPr
WRITE     officecli batch                   → dựng lại bằng style của chính mẫu
SANITISE  phẫu thuật byte-level             → xoá metadata tác giả, part ẩn, bật updateFields
```

Đo trên `test_format_template.docx` + `test_noidung.md`:

| | pandoc-writer | officecli-writer |
|---|:--:|:--:|
| Điểm assertion | 13/16 | **14/16** |
| `sectPr` | 2 → 1 (mất) | **2 → 2** |
| `styles.xml` | thêm ~50 alias | **canonically y hệt** |
| `numbering.xml` | bị ghi lại | **canonically y hệt** |
| metadata tác giả | sạch (pandoc ghi mới) | **rò, phải SANITISE** |
| công thức toán | 5/5 giữ | **0/5 — đánh đổi đã chấp nhận** |

Hai FAIL còn lại đều là toán. 445/445 thao tác officecli thành công.

### Bốn gate mất lý do tồn tại

Không phải bị làm yếu — **lớp lỗi chúng canh không còn tồn tại**:

| Gate | Vì sao hết cần |
|---|---|
| 7 dangling style references | không còn style alias nào được tạo |
| 8 table styles resolve | bảng nhận thẳng style bảng của mẫu |
| 3(b) xuất xứ font | không style nào do pipeline tạo, nên không có nguồn font lạ |
| REPAIR + gate 5 công thức | không còn OMML do pandoc ghi |

Xoá một gate là việc nghiêm trọng theo invariant §4. Điều kiện để được xoá: **phải chứng minh
lớp lỗi biến mất, không phải chứng minh nó chưa xảy ra.** Bốn cái trên đạt điều kiện đó; tôi
sẽ ghi lý do ngay tại chỗ xoá.

---

## 4. Ba hợp đồng nối ba thành phần — cái nào sống sót

| Hợp đồng | Dạng | Sau khi đổi |
|---|---|---|
| `<template>.map.json` | JSON có đóng dấu | ✅ **sống nguyên vẹn** — `build_docx.py` đọc đúng schema cũ |
| `TEMPLATE_CONTRACT.md` | Markdown sinh ra | ⚠️ sống, nhưng đường dẫn vẫn đè nhau (§2.5) |
| `<template>.evidence/` | thư mục đo | ✅ sống, chỉ dùng trong nội bộ skill 1 |

Đây là kết quả thiết kế chứ không may mắn: bản đồ mô tả **vai trò và hình học**, không mô tả
**cách thi hành**. Đổi động cơ thi hành thì bản đồ không việc gì. Nếu hồi đó bản đồ ghi
"chèn fenced Div `custom-style`" thì hôm nay đã phải vứt đi.

---

## 5. Câu hỏi 1 — nên nhúng `build_docx.py` vào skill hay để ngoài thành script?

**Nó đã ở trong skill rồi.** `scripts/` là một phần chính thức của một skill, ngang với
`references/`. Câu hỏi thật là: **để thành file, hay dán thành khối lệnh trong SKILL.md?**

Trả lời: **để thành file.** Bằng chứng đo được trong chính buổi này:

| Sự cố | Hậu quả |
|---|---|
| Agent tách khối PREP bước 1 làm nhiều tool call → hàm shell `emit` không sống qua ranh giới | **34 thao tác chuẩn hoá font rơi lặng lẽ**; chỉ lộ nhờ tiếng ồn `emit: command not found` |
| Agent chép khối gate 10 → escaping backtick hỏng | phải trích lại byte-exact bằng `awk` |
| (2026-08-10, đã ghi trong `gates.md`) một model chép tay compiler | **rơi 4 check, gồm mọi WARN**, rồi báo MAP OK |

Ba lần, ba model, cùng một lớp lỗi. Câu `"paste the block whole"` là **advisory prose**, và
invariant §11 đã đo được rằng advisory prose không hạ cánh.

Nhưng đây **không phải** lật ngược quyết định tháng 8/2026 (rút 1.206 dòng Python ra khỏi
skill). Ranh giới đúng là:

> **Khối nào phải sống sót qua việc chép nguyên văn thì thuộc về một file.
> Khối nào agent phải suy nghĩ và điều chỉnh thì thuộc về văn xuôi.**

`compile_map.py` là tiền lệ: script có sha, không ai chép tay, và nó hoạt động. `build_docx.py`
cùng loại — nó là bộ dịch tất định AST→ops, không có chỗ nào cần agent phán đoán.

**Điều kiện kèm theo (chưa làm):** `build_docx.py` phải có cơ chế **dấu sha như
`compile_map.py`**, để một bản chép tay bị phát hiện. Hiện chưa có. Đây là hạng mục trong §7.

---

## 6. Câu hỏi 2 — chỗ nào trong script là hardcode?

Câu hỏi đúng. `if/else` và regex **không tự động là hardcode**; điều quyết định là: *khi input
đổi thì cái này sai hay vẫn đúng?* Tôi soi từng chỗ và chia bốn loại.

### Loại A — hằng số định dạng. **Không phải hardcode.**

`inline_runs()` và `plan_blocks()` rẽ nhánh theo tên node của pandoc AST: `Str`, `Space`,
`Strong`, `Emph`, `Header`, `Para`, `Table`, `BulletList`… Đây là **cấu trúc dữ liệu của
pandoc**, không phải giả định về tài liệu người dùng. Một `if/else` trên đó là *bộ phân tích*,
không phải *chính sách*. Nếu pandoc đổi format thì AST version đổi và ta biết ngay.

Cùng loại: namespace OOXML (`w:`, `m:`), tên part (`word/settings.xml`, `docProps/core.xml`),
`<w:sectPr>`, `<w:updateFields>`. Đây là ECMA-376.

### Loại B — bảng dịch có kiểm chứng. **Không phải hardcode.**

`LUA_CLASS` dịch lớp ký tự Lua (`%d`, `%a`, `%u`…) sang regex Python. Đó là dịch giữa hai cú
pháp có tài liệu. Quan trọng: nó **từ chối to tiếng** thứ không dịch được —

```python
if nxt not in LUA_CLASS:
    raise ValueError("unsupported Lua class %%%s" % nxt)
```

— thay vì đoán bừa rồi khớp sai. `SCRUB` (creator, lastModifiedBy, title…) cũng loại này: tập
đóng các trường core-properties mang danh tính, lấy từ spec.

### Loại C — hằng số spec gõ tay, **có gate đỡ**. Chấp nhận được, nhưng phải nói rõ.

```python
after = ("<w:hdrShapeDefaults", "<w:footnotePr", "<w:endnotePr", "<w:compat",
         "<w:docVars", "<w:rsids", "<m:mathPr", ...)
```

`CT_Settings` là một sequence có thứ tự bắt buộc; đây là danh sách phần tử đứng **sau**
`updateFields`. Tôi gõ tay một tập con. Nếu một template có phần tử ngoài danh sách này, chỗ
chèn sẽ sai. **Đã tự tiêm lỗi đó một lần trong buổi** (chèn cuối file) và `officecli validate`
bắt được ngay — nên rủi ro có gate đỡ, không im lặng. Vẫn nên ghi chú giới hạn.

### Loại D — **hardcode thật, tier 3 theo thang của chính dự án. Cần nâng cấp.**

Ba chỗ, tôi không bào chữa:

```python
if kind == "CodeBlock":
    return next((s for s in ("SourceCode", "HTMLPreformatted", "Code") if s in have), None)
if kind == "BlockQuote":
    return next((s for s in ("Quote", "IntenseQuote", "BlockText") if s in have), None)
if kind == "ListItem":
    return next((s for s in ("ListParagraph", "List Paragraph") if s in have), None)
...
spec.get("tableStyle") or next((s for s in ("TableGrid", "Table Grid") if s in have), None)
```

**Đây là tôi đoán tên style.** Nó bắt được đúng những cái tên tôi nghĩ ra; một template dùng
`Trích dẫn` cho blockquote hoặc `Bảng chuẩn` cho bảng thì rơi về `None` và mất định dạng —
im lặng. Theo tiêu chí ở `SKILLS_IMPROVEMENT_BACKLOG.md`, *"nếu bạn không thể viết dòng này mà
không biết lỗi cụ thể thì đó là patch"* — đúng loại này.

**Dạng tier 1 đúng phải là:** bản đồ khai, hoặc **đo từ template** (style nào template dùng
nhiều nhất cho khối loại đó), và **báo to tiếng khi không tìm ra** thay vì trả `None`.

```python
plan.paragraph(..., [{"text": lead, "props": {}}] + flat)   # lead = "• " hoặc "1. "
```

**Đánh dấu danh sách bằng chữ literal.** Word có numbering thật; tôi gõ ký tự bullet vào text.
Hệ quả: danh sách không dùng được `numbering.xml` của mẫu, không tự đánh số lại, không thụt lề
theo cấp. Đây là giới hạn thật, hiện chưa được ghi ở đâu.

```python
for candidate in ("Heading%d" % level, "heading %d" % level):
```

Nửa hardcode: `Heading1`/`heading 1` là quy ước Word gần như phổ quát, và nếu không có thì
officecli sẽ báo lỗi khi add — **nhưng batch rollback nguyên khối**, nên một tên heading lạ sẽ
làm hỏng toàn bộ build chứ không chỉ một đoạn. Cần kiểm trước, không để batch tự vấp.

### Tổng kết loại

| Loại | Chỗ | Xử lý |
|---|---|---|
| A — hằng số định dạng | AST pandoc, namespace OOXML | giữ nguyên, không phải nợ |
| B — bảng dịch có từ chối | `LUA_CLASS`, `SCRUB` | giữ nguyên |
| C — spec gõ tay có gate đỡ | thứ tự `CT_Settings` | giữ, thêm ghi chú giới hạn |
| **D — hardcode thật** | **tên style đoán, bullet literal, tên heading** | **phải nâng lên tier 1/2** |

---

## 7. Cần làm gì nữa để ba thành phần nhất quán

Xếp theo mức nghiêm trọng, không theo độ dễ.

### Nhóm 1 — mâu thuẫn đang khiến agent làm sai

| # | Việc | File |
|---|---|---|
| 1 | Viết lại must-rule 1: pandoc **đọc**, officecli **ghi**; giữ nguyên bằng chứng 6/6 công thức làm lý do vì sao toán bị loại | `agent/docx.md` (2 chỗ: đầu + cuối) |
| 2 | Bỏ mọi nhắc tới "PREP bước 2", sửa "mười assertion" thành số mới | `agent/docx.md` |
| 3 | Sửa bình luận sai về `python3` trong permission | `agent/docx.md:18-20` |
| 4 | Viết lại thân SKILL.md quanh 6 pha mới; xoá PREP 1/2, BUILD, REPAIR cũ | `building/SKILL.md` |
| 5 | Trỏ SKILL.md tới `scripts/build_docx.py` — hiện **không file nào nhắc nó tồn tại** | `building/SKILL.md` |

### Nhóm 2 — lệch âm thầm

| # | Việc | File |
|---|---|---|
| 6 | Dry-run bước 6 phải chạy **cùng động cơ** với build (gọi `build_docx.py --plan-only` thay vì `apply_roles.lua`) | `analyzing/references/map-compiler.md` |
| 7 | Ghi ngữ nghĩa `index` (đếm trong số **chưa bị giành**) | `analyzing/references/role-map.md` |
| 8 | Ghi bẫy NFC/NFD và việc build đã chuẩn hoá cả hai vế | `analyzing/references/role-map.md` |
| 9 | Bỏ hoặc diễn giải lại trường `as: div\|para` (khái niệm pandoc) | `analyzing/references/role-map.md` |
| 10 | Contract đổi sang `${TPL%.docx}.contract.md` cho khớp map/evidence | `analyzing/references/evidence.md:38` |

### Nhóm 3 — bộ gate

| # | Việc |
|---|---|
| 11 | Xoá gate 7, 8, 3(b), 5 **kèm lý do lớp lỗi đã biến mất** ngay tại chỗ xoá |
| 12 | Thêm gate chữ ký section (đã bắt được lỗi thật ngay lần đầu dùng) |
| 13 | Thêm gate vệ sinh OPC — `officecli validate` bắt **0/3** lỗi tiêm vào, đã đo |
| 14 | Thêm gate metadata tác giả + part ẩn (đường mới **rò thật**, không phải phòng xa) |
| 15 | Thêm gate `updateFields` |
| 16 | Thêm gate đếm caption bảng/hình |
| 17 | Gate role: đọc `ROLE`/`CLAIM` từ `build_docx.py` thay vì từ stderr pandoc |

### Nhóm 4 — nợ trong chính script mới

| # | Việc |
|---|---|
| 18 | Nâng loại D: tên style phải do map khai hoặc **đo từ template**, và **báo to tiếng** khi không có |
| 19 | Danh sách dùng numbering thật của Word, không gõ `"• "` vào text |
| 20 | Kiểm tên style **trước** khi gửi batch — hiện một tên sai làm rollback toàn bộ |
| 21 | Thêm dấu sha cho `build_docx.py` như `compile_map.py`, để bản chép tay bị phát hiện |
| 22 | Ghi chú giới hạn danh sách thứ tự `CT_Settings` |

### Nhóm 5 — sửa luật đã phát biểu quá rộng

| # | Việc |
|---|---|
| 23 | Invariant §2: *"role style không bao giờ mang font"* chỉ áp cho style **pipeline tạo ra**. Style template tự định nghĩa (ví dụ `ListParagraph`) có font của tác giả template, và map chỉ trỏ vào. Cả hai đường ống đều bị đánh trượt vì lý do sai. |
| 24 | Invariant §6: đổi thành *"pandoc đọc, officecli ghi"*, giữ nguyên sự cố 6/6 làm bằng chứng cho việc **không** để officecli viết công thức |
| 25 | Invariant §11: ghi điều kiện — bằng chứng "advisory prose ≈ 0% tuân thủ" đến từ hai model local yếu; skill nhắm model mạnh có thể khác |
| 26 | Ghi giới hạn mới: **không hỗ trợ công thức toán**; nội dung có math bị REJECT trừ khi `--allow-math-loss` |

### Nhóm 6 — hạ tầng đo

| # | Việc |
|---|---|
| 27 | Recompile 3 gold map tiền-v3 (không dấu, khai style template đã có, pattern chứa `\d`) |
| 28 | Sửa 3 assertion của chính grader: B9 quét backslash cả trường `why`, B9/B10 PASS rỗng trên input trống |
| 29 | Chạy iteration-2 A/B trên đường mới để xác nhận điểm lên thật |

---

## 8. Điều tài liệu này chưa trả lời được

1. **Chưa chạy `build_docx.py` trên template Springer** (`no_style_format_template.docx`, ca
   direct-formatting 170/179 đoạn trên `Normal`). Đó là ca mà bản đồ vai trò quan trọng nhất,
   và đường mới chưa được đo trên nó lần nào.
2. **Chưa ai nhìn trang thật.** Mọi kết luận là cấu trúc; contact sheet của đường mới chưa
   được sinh, và model triển khai thật không có thị giác.
3. **Chưa đo danh sách và hình ảnh.** Nội dung thử không có ảnh; nhánh `picture` trong script
   chưa từng chạy.
4. **Chưa biết đường mới tốn bao nhiêu.** Đường cũ đo được 175k–199k token mỗi build; đường
   mới chạy bằng một lệnh script nên nhiều khả năng rẻ hơn hẳn, nhưng đó là suy đoán cho tới
   khi iteration-2 chạy.
