# Kiến trúc hai skill DOCX — trạng thái hiện tại

*Viết ngày 2026-08-09. Mô tả đúng những gì đang nằm trên đĩa tại `.opencode/skills/`, không
phải kế hoạch. Tài liệu song sinh — `KIEN_TRUC_SKILLS_SAU_THAY_DOI.md` — mô tả kiến trúc sau
khi áp dụng các thay đổi sắp tới.*

> Hai tài liệu này viết bằng tiếng Việt theo yêu cầu; mọi file bên trong skill vẫn là tiếng
> Anh, vì chúng do model khác đọc và thực thi.

---

## 1. Tổng quan: hai skill, một đường ống

```
        template.docx                     content.md   +   template.docx
              │                                  │              │
              ▼                                  ▼              ▼
   ┌──────────────────────┐            ┌──────────────────────────────┐
   │ analyzing-docx-      │  map.json  │ building-docx-from-template  │
   │ template             ├───────────►│                              │
   │  ĐO  →  ĐẶT TÊN      │  contract  │  CHUẨN BỊ → VIẾT → SỬA → GATE│
   └──────────────────────┘            └──────────────────────────────┘
              │                                        │
       evidence ledger                              out.docx
       TEMPLATE_CONTRACT.md                      (10 gate + contact sheet)
```

**Skill 1 — `analyzing-docx-template`**: *bóc tách*. Nhận một template `.docx`, đo nó, và
sinh ra hai hiện vật: một bản hợp đồng cho người đọc, và một **bản đồ vai trò** cho máy chạy.

**Skill 2 — `building-docx-from-template`**: *lắp ráp*. Nhận `content.md` + template (+ bản
đồ nếu có), tạo ra `out.docx` mang nội dung trong hình thức của template, rồi chạy 10 gate.

Hai skill được nối bởi **ba hợp đồng**, sẽ nói ở §3.

### Ba nguyên tắc chi phối toàn bộ

Ba câu này quyết định *vì sao* mọi thứ được viết như đang thấy. Chúng nằm trong
`invariants.md` và mọi khối lệnh đều là một ứng dụng của chúng.

1. **pandoc viết tài liệu; officecli chuẩn bị và sửa chữa.** Không bao giờ ngược lại. Đo được:
   sáu công thức toán thật đưa qua `officecli add --type equation` cho ra literal LaTeX ở
   **6/6** file; pandoc cho ra 0.
2. **Script đo, agent đặt tên, gate kiểm.** Không bước nào được vừa sản xuất vừa tự phán mình
   đúng.
3. **Template sở hữu typography.** Skill không bao giờ *sáng tác* một giá trị hình thức; nó
   chỉ chuyển giá trị đã đo từ template sang output.

---

## 2. Cây file và vai trò từng file

```
.opencode/
├── opencode.json                 cấu hình agent + permission (thứ tự wildcard-trước)
├── agent/
│   └── docx.md            106 d  agent định nghĩa: must-rules, bảng chọn skill, allowlist
└── skills/
    ├── analyzing-docx-template/
    │   ├── SKILL.md       314 d  ★ 7 bước, tường thuật; mọi khối dài đã tách ra references
    │   └── references/
    │       ├── map-compiler.md      275 d  ★ khối step 6: compile→đóng dấu→dry-run→validate
    │       ├── role-map.md          239 d  schema bản đồ + ngữ nghĩa selector + ví dụ
    │       ├── evidence.md          122 d  bố cục sổ bằng chứng + khối sinh contract (step 7)
    │       └── style-vocabulary.md  110 d  vocabulary pandoc + audit nhiễm font (step 1b)
    └── building-docx-from-template/
        ├── SKILL.md       302 d  ★ 4 phase: PREP(×2) → BUILD → REPAIR → GATE
        ├── references/
        │   ├── gates.md            249 d  ★ 10 gate + WARN typography + contact sheet
        │   ├── invariants.md       167 d  ★ 11 luật, mỗi luật kèm sự cố sinh ra nó
        │   └── pandoc-officecli-gotchas.md  152 d  catalogue bug đã đo (tra cứu, không đọc trước)
        └── scripts/
            ├── apply_roles.lua     137 d  áp bản đồ vai trò lúc build; in `ROLE … : N block(s)`
            ├── ast_probe.lua        75 d  dò style pandoc *inject* lúc ghi
            └── sup_sub.lua          42 d  chuẩn hoá `<sup>`/`<sub>` trước khi ghi docx
```

**Vì sao chỉ còn ba script.** Tháng 8/2026 toàn bộ 1.206 dòng Python/Bash đã bị rút khỏi
skill (nay nằm ở `experiments/retired-scripts/`, không gì chạy chúng). Ba file Lua ở lại vì
chúng chạy **bên trong tiến trình pandoc**, nơi không một tool call nào thay thế được. Tất cả
phần còn lại là khối lệnh trong file markdown mà agent dán nguyên văn.

---

## 3. Ba hợp đồng nối hai skill

| Hợp đồng | Dạng | Ai đọc | Vai trò |
|---|---|---|---|
| `<template>.map.json` | JSON, có **đóng dấu** | máy (`apply_roles.lua`, PREP 2, gate 10) | phần **thực thi được**: selector + hình học của từng vai trò |
| `TEMPLATE_CONTRACT.md` | Markdown, **được sinh ra** | người | phần **đọc được**: đã đo gì, tin được gì, cái gì chưa kiểm |
| `<template>.evidence/` | thư mục file thô | các bước sau của chính skill 1 | **sổ bằng chứng**: mọi khối đo ghi ra file, bước sau đọc file chứ không đọc trí nhớ |

Điểm mấu chốt của thiết kế: **văn xuôi không mang nổi một selector.** Một vai trò khớp 0 khối
phải bị một gate bắt được, nên quyết định đặt tên phải hạ cánh xuống JSON, không phải xuống
một câu văn. Ngược lại, con người không đọc nổi JSON để biết template có đáng tin không — nên
có hai hiện vật chứ không phải một.

Quy ước tìm đường: bản đồ nằm **cạnh template**, cùng tên, đuôi `.map.json`. Skill build tự
tìm thấy, không cần cấu hình. Không có bản đồ thì build vẫn chạy — và đó chính là cái bẫy đã
đo được năm 2026-07-31: nó *làm phẳng* toàn bộ hình thức trực tiếp của template trong khi
**mọi gate cấu trúc vẫn xanh**.

---

## 4. Skill 1 — `analyzing-docx-template`, từng bước

Bảy bước. Không bắt đầu bước N+1 khi bước N chưa in ra gì. Mọi khối dán nguyên văn; **file duy
nhất do người viết là `pick.json` ở bước 5**.

### Bước 1 — SURVEY: template chứa gì, dùng gì

```
officecli view outline / stats     → stats.txt
officecli query style --compact    → styles.tsv        (styleId + w:name, cả hai)
Style Distribution                 → used-styles.txt   (style thân bài thực sự dùng)
officecli get /styles/<id>         → declared/<tên>.txt  (một file nguyên văn mỗi style)
```

Hai con số sẽ lệch dữ dội — một template Word thật **định nghĩa 681 style và dùng 11**. Chỉ
những style *đang dùng* mới được đo vào `declared/`, vì cột `declared` của contract là một lát
cắt của chính các file đó — nên một property bịa ra **không có chỗ nào để tồn tại**.

Bẫy đã đo: `styleId` ≠ `w:name`. `"Bảng biểu - title"` → `Bngbiu-title`. pandoc khớp style
đoạn/ký tự bằng **`w:name`** nhưng style bảng bằng **`styleId`**. Luôn mang cả hai.

### Bước 1b — VOCAB: template đã đầu độc style nào của pandoc

Khối nằm ở `references/style-vocabulary.md`. Ba phép đo, không phép nào gõ tay:

1. Vocabulary pandoc sẽ sinh: lấy từ `pandoc --print-default-data-file reference.docx` (50 style).
2. Tập font hợp lệ: lấy từ chính `view stats` của template.
3. **Giải quyết tham chiếu theme**: `font.asciiTheme=majorHAnsi` không phải tên font — phải
   tra qua `officecli raw /theme` mới ra font thật.

In ra một dòng cho **mỗi** style, với verdict `clean` / `POISONED`. Không luật nào nhắc tên
style nào cả — nên bẫy Calibri chỉ là một dòng trong bảng, không phải một luật riêng.

Chạy trên template mẫu, khối này tìm ra **3 style nhiễm** trong khi cả đợt đánh giá hai model
báo 0: `Body Text` (`ea=Calibri`), `Body Text Char` (cùng lỗi, chính là đường Calibri lan tới
`VerbatimChar`), và `TOC Heading` (rò **Cambria** qua theme, không lộ ở bất kỳ ô `font.*` nào).

### Bước 2 — VERDICT: tính, không hỏi

Trước đây đây là một enum ba lựa chọn. Ba model — kể cả model frontier viết bản gold — cho ba
đáp án khác nhau trên cùng một template, một trong số đó tự chế ra giá trị ngoài từ vựng. Nay
nó là phép **đếm**:

* `definitions_truthful` = có bao nhiêu style bị chính các đoạn của nó phủ định (đoạn tự
  override một property mà style khai, với giá trị khác)?
* `map_required` = có bao nhiêu đoạn nằm trên `Normal` mà mang text thật?
* `font_silent` = có style nào khai font không?

Kết quả là **2×2 cộng một cờ**, không phải một danh sách để chọn:

| | `map_required = false` | `map_required = true` |
|---|---|---|
| **truthful = true** | `STYLE-TRUTHFUL` | **`TRUTHFUL+ROLES`** |
| **truthful = false** | `DEFINITIONS-LIE` | `DIRECT-FORMATTED` |

Ô in đậm là trạng thái **trước đây không có tên** và đã bẫy mọi model gặp nó: định nghĩa
trung thực **và** template vẫn giữ một vai trò trong hình thức trực tiếp — nghĩa là bản đồ
không phải tuỳ chọn. Template mẫu rơi đúng vào ô đó.

Ghi ra `verdict.json`, được cả bản đồ lẫn contract đọc lại.

### Bước 3 — LENS B + cổng miễn phí

```
pandoc -t native  | đếm custom-style   → cái gì pandoc *nhìn thấy*, tức tái tạo được
pandoc → roundtrip.md → rt.docx        → cổng known-answer miễn phí
diff Style Distribution                → census.diff
```

Template vốn đã chứa nội dung hợp lệ, nên vòng round-trip qua chính đường ống là một bài test
đáp-án-biết-trước, chi phí bằng không. `roundtrip.md` đồng thời là **kho ngữ liệu** mà dry-run
ở bước 6 chạy lên.

Có một danh sách "khác biệt dự kiến, không phải lỗi" (Normal → Body Text, đoạn rỗng biến mất,
font trôi về Calibri nếu reference-doc thiếu tên style pandoc). Nhưng **lệch số đếm custom
style IS lỗi**, và một lời giải thích không phải là một sự miễn trừ — cả hai run cold-start đều
cho qua một tụt `2 → 1` bằng một câu chuyện hợp lý mà không ai kiểm.

### Bước 4 — ROLES: hình thức mà không tên style nào giữ được

Đây là gốc rễ của cả dự án. `--reference-doc` chuyển **style**; nó không chuyển gì nằm trong
direct run formatting. Một template có thể để 170/179 đoạn trên `Normal` và giữ toàn bộ bản
sắc chữ nghĩa trong override từng run — và build sẽ làm phẳng tất cả **trong khi mọi gate cấu
trúc vẫn xanh**, vì không có gì hỏng, chỉ có phẳng.

Định nghĩa không có gì để chọn:

> **vai trò** = tập tối đại các đoạn có bản ghi property **trực tiếp** (không kế thừa) giống hệt nhau.

officecli làm điều đó thành chính xác: nó báo `effective.<prop>` cho giá trị kế thừa và
property **trần** cho giá trị đặt tại chỗ. Nên tập đặc trưng là *chính những gì template đã
chọn để override* — dữ liệu, không phải một quyết định. (Bản cũ gom cụm theo bộ ba tự chọn
`(size, bold, italic)`; trên ba template nó bóp 39/27/11 định dạng riêng biệt xuống còn
6/7/4, gộp mất đúng những trục mang ý nghĩa.)

Ghi ra `paragraphs.tsv`, `clusters.tsv` (máy đọc) và `clusters.txt` (người đọc, kèm **3 dòng
text thật** mỗi cụm — bản ghi property chứng minh cụm tồn tại, chỉ text mới nói nó *là* cái gì).

**Luật hiển thị**: mọi cụm mang text thật đều được in, dù xếp hạng thấp đến đâu; chỉ cụm không
có text thật mới bị cắt ở 12. Đo được: template mẫu có 14 cụm, bản cũ in 12, và **cụm #13 mang
text thật** — cụm không ai được nhìn thấy thì không thể thành vai trò.

Ba cảnh báo in kèm, mỗi cái từng tạo ra một vai trò sai trên template thật: `ALL IN TABLE
CELLS` (dữ liệu của ai đó, không phải typography), khác biệt chỉ ở **màu** (nhiễu export
Google Docs), và cụm **đoạn rỗng** (giãn cách thuộc về `spaceBefore/After`).

### Bước 5 — PICK: file duy nhất do người viết

`pick.json` chứa đúng ba loại quyết định: cụm số mấy là vai trò gì, gọi nó là gì, và selector
bám vào **hình dạng** nào. Cộng với danh sách `skipped` — cụm nào không thành vai trò thì phải
có một dòng lý do.

Luật quan trọng nhất ở đây: **bản đồ phục vụ template, không phục vụ tài liệu đang mở.** Run 1
viết 1/7 vai trò đúng vì lý do này, và trace của nó ghi lại khoảnh khắc đó: *"vậy content .md
thật sự không cần role nào từ template!"*. `"required": false` là để đánh dấu vai trò mà một
*loại* nội dung có thể thiếu — không phải để im lặng bỏ qua.

### Bước 6 — COMPILE: một khối duy nhất

Trước đây là **hai** khối (một compiler, rồi một integrity check) — và đó chính là lý do
compiler thành tuỳ chọn: chạy cái sau mà bỏ cái trước là được, và **2/2 model đã làm đúng
thế**. Nay là một chương trình:

```
compile   pick.json + clusters.tsv → hình học chép từ cụm, không gõ lại số nào
stamp     compiled{tool, at, inputs_sha, body_sha, geom[], bool[]}
dry-run   chạy apply_roles.lua lên roundtrip.md  (và content.md nếu có)
validate  ~10 nhóm kiểm tra
promote   chỉ khi OK mới đổi tên candidate → <template>.map.json
```

**Dấu `compiled` mua ba thứ**, không cần luật nào nhắc tên property:

* map viết tay **không có dấu** → bị từ chối trước mọi kiểm tra khác;
* map bị sửa sau khi compile có `body_sha` lệch → bị từ chối;
* **từ vựng key hợp lệ đi bên trong hiện vật** — validator này và gate 10 của build đều đọc
  `compiled.geom`/`compiled.bool` thay vì mỗi bên giữ một bản copy. Mở rộng compiler thì mọi
  check hạ nguồn tự mở rộng theo.

Validator từ chối: key ngoài từ vựng; style trùng tên với style template đã có; `basedOn`
không giải được hoặc có chu trình; trùng id/name; role trỏ vào style không tồn tại; style khai
mà không role nào chạm tới; **backslash trong `pattern`** (Lua không có escape backslash — nó
im lặng không khớp gì); **selector literal thuần mà chính template trả lời** (bám sample text);
và **kế toán coverage** (cụm có text thật mà không thành role cũng không có lý do).

Mọi thông điệp từ chối đều **chỉ ngược lên bước cần quay lại**. Lý do: một model từng đọc
"style X được khai mà không role nào chạm tới" thành mệnh lệnh *xoá style đó*.

**Dry-run hai cột và bảng chữ ký** — phần này là thứ duy nhất chạm tới được tầng ngữ nghĩa:

| template | content | nghĩa |
|---|---|---|
| >0 | 0 | **bám sample text** — selector chép ra từ template → REJECT |
| >0 | >0 | mốc cấu trúc. Ổn |
| 0 | >0 | cấu trúc, chỉ nội dung thật trả lời. Ổn |
| 0 | 0 hoặc n/a | **WARN — không kiểm chứng được** |

Đo được: dry-run chỉ trên template **không** lộ được selector bám sample text (bốn selector
hỏng của run 2 khớp 1, 1, 2, 1 — không cái nào ra 0), vì chúng khớp template theo cấu tạo. Ô
0/0 thì không có đáp án ở thời điểm analysis — đó là giới hạn thật, không phải thiếu sót.

### Bước 7 — REPORT: contract được sinh ra

Khối ở `references/evidence.md` đọc sổ bằng chứng và ghi `TEMPLATE_CONTRACT.md`. Nó **từ chối
sinh** nếu sổ có lỗ — thiếu một phép đo `declared/`, thiếu một vai trò trong dry-run, hoặc
bước 1b chưa chạy. Lý do: một contract thiếu dòng **tệ hơn** không có contract, vì nó đọc như
thể dòng đó đã được kiểm và sạch.

Người đóng góp đúng hai thứ vào trang này: tên các vai trò (vốn đã nằm trong `pick.json`) và
một câu `note`.

---

## 5. Skill 2 — `building-docx-from-template`, bốn phase

```
PREP    officecli   template.docx ─copy→ ref.docx, được cấp mọi style pandoc có thể sinh
BUILD   pandoc      content.md + ref.docx + 2 lua filter → out.docx
REPAIR  officecli   hai hình dạng OMML sai schema mà pandoc 3.8 ghi ra
GATE    cả hai      10 assertion + contact sheet; bất kỳ FAIL nào = không giao hàng
```

Một REJECT luôn trỏ về một trong bốn phase đó. Xác định phase trước khi sửa bất cứ thứ gì.

Thiết lập luôn tạo `ref.docx` là **bản sao** — không bao giờ chạm vào template gốc.

### PREP bước 1/2 — alias, audit font, viền bảng

Cơ học hoàn toàn, không có quyết định nào. Ba việc:

**(a) Alias, không copy** (invariant §2). Vocabulary style được **đo** ba nguồn: reference-doc
pandoc ship kèm, style pandoc *inject* lúc ghi (tìm bằng cách lùa một constructor AST mỗi loại
qua `ast_probe.lua`), và style pandoc chỉ *tham chiếu* mà không định nghĩa (`FigureTable` là ca
đã đo — một tham chiếu mà Word giải ra rỗng). Mỗi style thiếu được tạo với **đúng
`{name, basedOn}`**, không copy hình thức. `Heading 3-9` vắng mặt ở hầu hết template, nên được
nối vào heading sâu nhất mà template *có* — để kế thừa vẻ ngoài thật thay vì vẻ ngoài của pandoc.

**(b) Audit font**, chỉ trên style template vốn đã mang, cả style đoạn lẫn **ký tự**. Style ký
tự không kế thừa từ `Normal` (nó treo vào `DefaultParagraphFont`) — đó chính là đường một
`BodyTextChar` nhiễm `eastAsia="Calibri"` chạm tới `VerbatimChar` và biến mọi run code thành
Calibri. Style có font ascii là một font template thật sự dùng ở chỗ khác (Arial cho heading
trên thân Times) là **lựa chọn có chủ ý** — để yên, chỉ chuẩn hoá ô `ea`/`cs`.

**(c) Viền bảng.** pandoc hard-code tên style `Table` cho mọi bảng nó ghi, và Word không ship
built-in nào tên đó — nên không có bước này thì **mọi viền biến mất**. Ba chỗ template có thể
giữ vẻ ngoài của bảng, theo thứ tự ưu tiên: `tblBorders` trên style bảng; `tcBorders` trên
**instance** bảng đầu tiên (ca phổ biến, và là ca đã tạo ra output không viền); không có gì cả
— khi đó `Table` của pandoc sống sót từ lượt alias và **bịa ra viền là sai**.

Tất cả gom vào **một** `officecli batch` — nguyên tử, và nhanh hơn ~25× so với gọi vòng lặp.

### PREP bước 2/2 — style vai trò (chỉ khi có bản đồ)

Khối này **biên dịch** `$MAP` thành batch; không ai gõ gì. Quyết định đặt tên đã xảy ra ở skill
phân tích và được ghi trong bản đồ — bước này chỉ *thi hành* nó.

Vì sao biên dịch chứ không chép tay: ngày 2026-08-03 bản chép tay bị bắn lỗi năm kiểu. Bỏ sót
một mục, hoặc viết `10pt` nơi bản đồ nói `8.5pt`, cho ra một tài liệu mà **mọi gate đều xanh**
trong khi 8 run âm thầm render ở cỡ thân bài. `sed`/`grep` cũng không dùng được — trên dạng
mục hai dòng mà `role-map.md` mô tả, nó rơi mất `size` và `basedOn` mà không báo lỗi. Nên phải
là một JSON parser thật.

Compiler **không có nhánh nào** có thể phát ra một font: invariant §2 là cấu trúc, không phải
quy ước. Một bản đồ khai font sẽ dừng build ở đây.

Kèm một PREFLIGHT chẩn đoán, cố ý **yếu hơn** gate: mọi style bản đồ khai phải tồn tại trong
ref.docx. Gate 10 mới là cái so **giá trị**, trên file thực sự giao.

### BUILD

```bash
ROLE_MAP="$MAP" pandoc --lua-filter=sup_sub.lua --lua-filter=apply_roles.lua \
  --reference-doc="$REF" "$MD" -o "$OUT" 2>roles.log
```

Thứ tự filter có ý nghĩa: `sup_sub` chuẩn hoá markup inline trước (docx writer của pandoc bỏ
im lặng raw-HTML `<sup>`, làm phẳng ký hiệu affiliation), rồi `apply_roles` khớp trên plain
text kết quả. Cả hai chạy **bên trong** pandoc — đó là lý do chúng vẫn là script.

`apply_roles.lua` in ra stderr `ROLE <id> -> <style> : N block(s)` cho từng vai trò. Đọc ngay,
đừng để lát nữa: gate 9 sẽ reject khi có số 0, nhưng ta muốn biết *selector nào* đã cũ trong
lúc bản đồ còn đang trước mặt.

### REPAIR

pandoc 3.8 phát ra hai hình dạng OMML sai schema. Cả hai đều cơ học và **vô điều kiện**:
`m:rPr` mang cả `m:nor` lẫn `m:sty` (schema cho chọn một, không phải cả hai), và con của
`m:mcPr` sai thứ tự (`count` phải trước `mcJc`).

`XPath matched no elements` ở đây là **bình thường** — nghĩa là tài liệu này không có hình
dạng đó. Cả hai sửa chữa vô điều kiện chính là để không ai phải quyết định xem có áp dụng hay
không.

### GATE — 10 assertion + WARN + contact sheet

Mở `references/gates.md`, đặt 5 biến, dán nguyên khối, rồi **đọc từng dòng**.

| # | Gate | Bắt được gì mà gate khác không thấy |
|---|---|---|
| 1 | schema `validate` | cần thiết, còn xa mới đủ |
| 2 | rò literal LaTeX | công thức parse hỏng vẫn cho file hợp schema — gate 1 mù |
| 3 | **xuất xứ font** | không phải whitelist: mọi font phải có trong vocabulary template **và** phải đến qua style template định nghĩa. Bản chỉ-whitelist bỏ lọt ca đã đo: Calibri rò qua `eastAsia` trong khi `ascii` sạch |
| 4 | rò placeholder / token | |
| 5 | công thức display sống sót | đếm `$$` trong md vs `m:oMathPara` trong docx |
| 6 | có phân cấp heading | một bức tường `Normal` = style map hỏng |
| 7 | không có tham chiếu style treo | pandoc inject style kế thừa từ tên mà reference-doc mặc định của nó định nghĩa; PREP sót thì Word giải chuỗi ra rỗng |
| 8 | style bảng giải được | thiếu `Table` → bảng không viền mà gate 1-7 đều xanh |
| 9 | **mọi vai trò bắt buộc khớp ≥1 khối** | vai trò khớp 0 = bản đồ cũ; log **không có** dòng ROLE nào cũng là fail (đã đo: log rỗng từng lọt qua gate này) |
| 10 | **style vai trò khớp bản đồ** | đọc ngược style từ file **đã giao** và so với bản đồ. Đã đo: thiếu một style vai trò, hoặc 10pt thay vì 8.5pt, gate 1-9 **đều xanh**. Cũng là nơi duy nhất cưỡng chế invariant §2 |
| — | WARN typography | độ phủ; không bao giờ reject |
| 11 | contact sheet | mọi trang trong một PNG. Gate 1-10 đều cấu trúc, **không nhìn được layout** |

Hai điều cần nhớ: gate 9 và 10 **tự bỏ qua chính mình khi `MAP` rỗng** — truyền sai `MAP` là
âm thầm mua một bộ gate yếu hơn. Và gate 11 cần **nhìn được ảnh**; model local không có thị
giác, nên tầng duy nhất thấy được layout bị vô hiệu trong môi trường triển khai thật.

Gate 10 nay còn xác minh **dấu** của bản đồ: không dấu → dừng; `body_sha` lệch → dừng. Đây là
nơi duy nhất kiểm được điều đó, vì bản đồ bypass compiler sẽ đến thẳng build.

### Report

Bắt buộc khai báo mức xác minh thị giác một cách trung thực: `screenshot` / `html` / **`none`
— bạn đã không nhìn gì cả, hãy nói thẳng**. Và nói mỗi lần: số trang TOC/PAGE còn treo cho đến
khi người dùng mở bằng Word, và `validate` xanh không có nghĩa tài liệu trông đúng.

---

## 6. Mười một invariant — bộ hiến pháp chung

Mỗi luật mang theo sự cố đã sinh ra nó; không luật nào ở đó vì "nghe có vẻ thận trọng".

| # | Luật | Hạt nhân |
|---|---|---|
| 1 | Template sở hữu typography | không bao giờ sáng tác giá trị hình thức |
| 2 | Alias, đừng copy | style tạo mới mang `{name, basedOn}`; **style vai trò không bao giờ khai font** |
| 3 | Script đo, agent đặt tên, gate kiểm | phân vai ba bên |
| 4 | Gate không bao giờ sửa chữa, và không bao giờ bị làm yếu để pass | gate bị làm yếu = gate bị xoá |
| 5 | Im lặng là kẻ thù | hỏng phải nổ to; hỏng im lặng là loại lỗi đắt nhất ở đây |
| 6 | pandoc viết, officecli chuẩn bị/sửa | 6/6 công thức hỏng nếu ngược lại |
| 7 | Không sửa tay output; build lại từ đầu | |
| 8 | Không có tuyên bố thị giác nếu chưa đọc ảnh | |
| 9 | Hỏi tool, đừng nhớ tool | `officecli help` **thắng** file skill khi hai bên mâu thuẫn |
| 10 | **Tính, đừng hỏi** | enum nào dẫn xuất được từ số đã đo thì phải tính. Ba model, ba đáp án, một chỗ |
| 11 | **Không advisory prose** | prose khuyến nghị tuân thủ ~0% mà vẫn tốn context → âm thuần. Phát hiện mới hạ cánh vào check đã có, hoặc không vào skill |

---

## 7. Mức cưỡng chế: cái gì bắt buộc, cái gì tuỳ tâm

Đây là trục quan trọng nhất để hiểu vì sao skill được viết như đang thấy. Đo được trên hai run
cold-start với hai model rất khác nhau:

* mọi bước **được cưỡng chế** — khối dán nguyên văn, integrity check, lệnh gate — chạy gần như
  hoàn hảo trên **cả hai** model;
* mọi bước **khuyến nghị** — văn xuôi mô tả nên làm gì — suy giảm gần hết ở model yếu, và ba
  trong bốn trường hợp cũng trượt ở model mạnh.

Kết luận đã thành invariant §11: **mức cưỡng chế, chứ không phải độ rõ của câu chữ, là ràng
buộc quyết định.** Toàn bộ kiến trúc hiện tại là một phép biến đổi lặp lại: kéo từng bước từ
*lõi phán đoán* (agent tự lo) sang *đường ray đo đạc* (compile / tính / gate).

Sau phép biến đổi đó, **phần do người viết còn đúng hai thứ**:

1. `pick.json` — cụm nào là vai trò gì, gọi tên gì, selector bám hình dạng nào;
2. một câu `note` trong contract.

Mọi thứ khác đều được biên dịch, tính ra, hoặc sinh ra.

---

## 8. Giới hạn đã biết của kiến trúc hiện tại

Nói thẳng, vì chúng là input của tài liệu song sinh:

1. **Ô 0/0.** Selector không khớp gì ở template lẫn content thì hoặc đã chết, hoặc là một hình
   dạng hợp lệ mà cả hai kho ngữ liệu tình cờ không mang. Không phân biệt được ở thời điểm
   analysis. Hiện là WARN.
2. **Đóng thế giới chỉ phủ chiều đã nhìn.** Whitelist key hiện chỉ áp cho `styles[]`;
   `roles[]` và `match{}` nhận key gì cũng được — một `"requred": false` gõ sai được chấp nhận
   im lặng và `required` về mặc định `true`.
3. **Tier-1 dời failure mode chứ không xoá.** Contract sinh ra không chứa nổi số bịa, nhưng
   assertion hiện chỉ kiểm *tồn tại* file, chưa kiểm *bằng số đếm*.
4. **`building-docx-from-template` chưa từng được cold-start test.** Toàn bộ đợt đánh giá chỉ
   chạy nửa phân tích. Đây là mảng thiếu bằng chứng lớn nhất còn lại.
5. **Gate 11 cần thị giác.** Model local không có → tầng duy nhất nhìn được layout là vô hiệu.
6. **Phần dư không rút gọn được.** Cụm #5 là byline hay tiêu đề phụ, và gọi nó là gì. Không
   phương pháp nào chạm tới; chỉ dry-run và checkpoint người.
