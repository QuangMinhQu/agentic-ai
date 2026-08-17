# Kiến trúc hai skill DOCX — sau khi áp dụng các thay đổi sắp tới

*Viết ngày 2026-08-09. Đọc sau `KIEN_TRUC_SKILLS_HIEN_TAI.md`, tài liệu này chỉ mô tả **phần
khác đi**. Nguồn của mọi thay đổi ở đây là `SKILLS_V2_PRIOR_ART.md` (khảo sát prior art cho ba
defect còn lại) cộng với phần việc chưa làm ở skill build.*

---

## 0. Tóm tắt một trang

| | Hiện tại | Sau thay đổi |
|---|---|---|
| Ô **0/0** của selector | `WARN — không kiểm chứng được` | `example` / `counter_example` bắt buộc khi 0/0 → **REJECT** nếu vắng |
| Đóng thế giới key | chỉ `styles[]` | **mọi object** trong bản đồ: `roles[]`, `match{}` |
| Đầy đủ của contract | kiểm *tồn tại* file | kiểm **bằng số đếm** (reconciliation) |
| Chống sửa tay | `body_sha` ở gate 10 | thêm **regenerate-and-diff** ở repo; digest **từng input riêng** |
| Bằng chứng check còn generic | ma trận injection làm tay | **bộ sinh mutant** + một **điểm số** |
| Skill build | chưa cold-start test lần nào | **gần như không đổi** — xem §4, nó nhận đúng 3 sửa đổi nhỏ và **không** nhận bất kỳ phương pháp nào trong ba phương pháp trên |
| File skill mới | — | **không thêm file nào**; tất cả nằm trong khối đã có, cộng hai test asset ngoài skill |

Điều quan trọng nhất về danh sách này: **không thay đổi nào yêu cầu một framework, một script
mới trong skill, hay quyền điều khiển bộ giải mã của model.** Tất cả đều là dòng thêm vào khối
đã tồn tại, hoặc file test nằm ngoài skill. Đó là điều kiện triển khai đã rút ra từ dữ liệu:
thứ gì diễn đạt được thành khối lệnh phải dán và phải báo cáo output thì tuân thủ gần 100%; thứ
gì cần framework thì nằm ngoài tầm của một file markdown.

---

## 1. Thay đổi 1 — ô 0/0 trở thành có thể bác bỏ

### Vấn đề đang tồn tại

Selector không khớp gì ở cả template lẫn content thì hoặc **đã chết**, hoặc là một **hình dạng
hợp lệ** mà hai kho ngữ liệu tình cờ không mang. Đo được: một literal chết (`^Trưởng`) và một
selector hình dạng hợp lệ (`^Chương %d`) cho ra **cùng một chữ ký 0/0**. Không có phép đo nào
ở thời điểm analysis tách được chúng.

### Prior art

Đây là lỗi được nghiên cứu nhiều nhất của ngành SIEM. Một Sigma rule gõ sai tên field là YAML
hợp lệ, convert sạch, qua mọi static check, và **không bao giờ nổ** — CardinalOps đo **13% rule
đã deploy là hỏng** theo kiểu đó. Lời giải đã được áp dụng rộng: mỗi rule ship kèm **hai
fixture tổng hợp** — một positive phải khớp, một benign phải không khớp — và **exit code của
lượt chạy fixture là gate**.

Luật không hiển nhiên đi kèm, và nó chuyển sang đây gần như nguyên vẹn: **fixture phải được
viết độc lập với rule**; fixture suy ra từ chính rule sẽ chép lại luôn cái sai của rule và tạo
niềm tin giả.

Mức cưỡng chế thì lấy từ ESLint: `RuleTester` đang tiến tới chỗ *rule khai `fixable` mà không
test nào sinh ra fixer → **error***. Năng lực đã khai mà không gì chạm tới là một defect, không
phải một ẩn số.

Còn lối thoát cho ca thật sự không kiểm chứng được thì đã có tên là **safelist** (PurgeCSS /
Tailwind): static analysis không nhìn thấy class sinh lúc runtime, nên phải khai báo tường
minh. Đó đúng là vai trò `skipped` và `"required": false` đang giữ.

### Kiến trúc sau thay đổi

`pick.json` nhận thêm hai trường tuỳ chọn cho mỗi vai trò:

```json
{ "id": "reference", "style": "Tpl Ref Entry",
  "match": { "block": "Para", "section": "^(References|Tài liệu tham khảo)" },
  "example":         "[1] Kidney Disease: Improving Global Outcomes, 2024.",
  "counter_example": "The reference implementation is described in Section 3." }
```

Bước 6 vốn đã chạy matcher của build; nay nó chạy thêm một lượt trên **một tài liệu tổng hợp
một khối** cho mỗi vai trò. `example` **phải** khớp; `counter_example` **phải không** khớp.

Quy tắc verdict mới ở bước 6:

| Chữ ký | Hiện tại | Sau thay đổi |
|---|---|---|
| template >0, content 0 | REJECT (bám sample text) | *không đổi* |
| template >0, content >0 | ok | *không đổi* |
| template 0, content >0 | ok | *không đổi* |
| **template 0, content 0/n.a — có `example`** | WARN | **ok nếu example khớp, REJECT nếu không** |
| **template 0, content 0/n.a — không `example`** | WARN | **REJECT** |

Ô 0/0 thôi bất khả chứng, vì tác giả bị buộc phải phát biểu **cái gì sẽ bác bỏ vai trò này**.

Kèm theo một dòng trong `role-map.md`: `example` phải viết như *nội dung tương lai sẽ trông thế
nào*, **không được** chép từ text cụm của template — đó là luật độc lập của fixture, và cũng
chính là cách selector bám-sample-text ra đời lần trước.

### Chi phí và giới hạn

Một dòng mỗi vai trò, nằm trong khối đã có. Giới hạn trung thực — Sigma cũng có đúng phần dư
này: **fixture tự viết chứng minh selector không chết, không bao giờ chứng minh nó chọn đúng
thứ cần chọn.** `counter_example` thu hẹp khoảng đó, và vẫn không phải là chứng minh.

---

## 2. Thay đổi 2 — đóng thế giới ở mọi chiều, và đo xem check còn generic không

### Vấn đề đang tồn tại

Mọi check đều xoay quanh `styles[]`, `roles[].match` và coverage — vì đó là thứ hai run trên
**một** template sinh ra. `roles[]` và `match{}` hiện **nhận key gì cũng được**: một
`"requred": false` gõ sai được chấp nhận im lặng, và `required` âm thầm về mặc định `true`.
Đóng thế giới chỉ bảo vệ chiều mình đã đóng.

### Prior art

Hai câu trả lời, một rẻ một đắt.

**Rẻ:** `additionalProperties: false` của JSON Schema và `#[serde(deny_unknown_fields)]` của
Rust tồn tại đúng vì một lý do — *key lạ là typo hoặc field cũ, và bỏ qua im lặng là cách
config bug sống sót*. Đóng **toàn bộ** chiều một lúc thay vì liệt kê từng chiều.

**Đắt hơn nhưng cho ra một con số:** ma trận fault-injection đang làm tay chính là **mutation
testing**. Bản chín sinh mutant **từ chính ngữ pháp của hiện vật** — nên nó phủ những chiều
không ai nghĩ tới — và báo cáo **mutation score** = mutant bị giết / tổng số. Stryker (JS) và
PIT (Java) làm việc đó tự động; một mutant sống sót là một lỗ trong bộ check, phát biểu bằng
số chứ không bằng cảm giác.

### Kiến trúc sau thay đổi

**(a) Whitelist mọi object trong bản đồ** — khoảng 6 dòng trong validator đã có:

```
roles[]  ⊆ {id, style, match, as, required, why, example, counter_example}
match{}  ⊆ {block, level, index, pattern, section, after}
```

Tập thứ hai **không phải do ai chọn**: nó được ghi sẵn trong header của `apply_roles.lua`, tức
là đo từ chính bộ khớp sẽ chạy. Key lạ ở bất kỳ tầng nào → `MAP REJECT`.

**(b) Bộ sinh mutant, đặt ngoài skill** (`experiments/mutants/`, khoảng 40 dòng, chạy offline,
không cần model). Nó đi qua một `map.json` đúng và phát ra một mutant cho mỗi (trường × toán
tử):

* bỏ một key bắt buộc
* thêm một key lạ ở **mỗi** tầng (`styles[]`, `roles[]`, `match{}`, gốc)
* lật một boolean
* đổi tên style để một tham chiếu treo
* bẻ một mắt xích `basedOn`
* đổi `%d` thành `\d`
* biến một selector hình dạng thành literal thuần

rồi khẳng định **mọi mutant đều bị từ chối**. Output là một mutation score cho bộ check.

**Đây là thứ trả lời câu hỏi "ta còn đang chắp vá không" bằng một con số** thay vì bằng một
lập luận — và nó là bản tự động hoá của đúng kỷ luật đã tìm ra bốn defect trong hai ngày qua.

### Chi phí

~6 dòng trong skill; ~40 dòng test asset ngoài skill. Không file skill mới (invariant §11 —
skill phải gọn đi, không phình ra).

---

## 3. Thay đổi 3 — đầy đủ bằng số đếm, và chống trôi của hiện vật sinh ra

### Vấn đề đang tồn tại

Tier-1 dời failure mode chứ không xoá nó. Contract sinh ra không chứa nổi một số bịa, nhưng nó
**có thể thiếu một dòng trong im lặng** mà vẫn đọc như thể có thẩm quyền. Assertion hiện tại
chỉ kiểm *tồn tại*: file `declared/X.txt` có không, `vocab-audit.txt` có không.

### Prior art

**(a) Đầy đủ = reconciliation.** Ngành dữ liệu giải bài "output sinh ra có mất dòng không" từ
lâu bằng **đối chiếu số dòng** nguồn ↔ đích: `dbt_utils.equal_rowcount` khẳng định hai model có
**đúng cùng số dòng**, dùng chính xác để bắt bản ghi bị transformation làm rơi; `dbt-expectations`
và Great Expectations có cùng assertion.

**(b) "File sinh ra có bị sửa tay không" — câu trả lời chuẩn không phải hash mà là
`regenerate && git diff --exit-code`**: sinh lại vào cây sạch, diff khác rỗng thì fail build.
`cruft diff --exit-code` ship sẵn đúng thứ này cho project sinh từ template.

**(c) Dấu `compiled` của ta chính là một in-toto predicate chưa ký.** SLSA provenance là "một
tuyên bố ký được, máy kiểm được, rằng một hiện vật cụ thể được sinh ra từ một nguồn cụ thể bởi
một tiến trình build cụ thể", mang theo **subject**, **builder** và **các input đã giải kèm
digest**. Cấu trúc trùng khớp; ta chỉ đang làm bản thủ công, không ký.

### Kiến trúc sau thay đổi

**(a) Assertion đầy đủ chuyển từ *tồn tại* sang *bằng nhau*:**

```
số dòng used-styles.txt        ==  số dòng style trong contract
số role trong map              ==  số dòng role trong contract  ==  số dòng ROLE trong dry-run
số cụm có text thật            ==  số role có cluster  +  số mục skipped
```

Tồn tại bắt được một bước chưa chạy; **bằng nhau còn bắt được một bộ sinh đã chạy và làm rơi
mất thứ gì đó** — đúng loại lỗi mà tier-1 vừa dời chỗ đến.

**(b) Hai trạm kiểm chống sửa tay, không phải một:**

| Trạm | Cơ chế | Bắt được gì | Vì sao phải là trạm đó |
|---|---|---|---|
| gate 10 (lúc build) | `body_sha` trong dấu | map viết tay; map sửa sau khi compile | máy build **chỉ thấy map**, không có `pick.json` |
| repo / CI | sinh lại rồi `git diff --exit-code` | thêm: **trôi của chính bộ sinh** | ở đây có đủ sổ bằng chứng để sinh lại |

**(c) Dấu `compiled` chỉnh hai chỗ nhỏ, theo từ vựng provenance:**

* **digest từng input riêng** thay vì một `inputs_sha` gộp — khi lệch, thông báo nói được
  *input nào* đã đổi, thay vì chỉ nói "có gì đó đã đổi";
* **ghi version của tool** cạnh tên — map compile bởi compiler cũ là một tuyên bố provenance
  khác, và gate 10 hiện không phân biệt được.

Không ký. Không có hạ tầng khoá, một máy, và mô hình đe doạ ở đây là **một model ứng biến**,
không phải một kẻ tấn công.

---

## 4. Skill build: **sau tất cả những thay đổi trên, nó vẫn chưa ổn**

Đây là mục quan trọng nhất của tài liệu, và nó là một lời cảnh báo chứ không phải một tính
năng. Ba phương pháp ở §1–§3 hạ cánh **hoàn toàn** xuống nửa bóc tách. Nửa build nhận đúng ba
sửa đổi nhỏ và không nhận gì thêm.

### 4.1 Skill build thực sự đã nhận được gì

| Đã nhận | Loại | Đã kiểm chứng chưa |
|---|---|---|
| Gate 10 xác minh **dấu** của bản đồ (`compiled`, `body_sha`) | cưỡng chế thật | **rồi** — 3 injection: control OK, sửa tay → REJECT, không dấu → REJECT |
| Gate 10 đọc tập key từ `compiled.geom/bool` thay vì giữ bản copy | chống trôi lệch | chưa injection riêng |
| Gate 9 nói rõ **quay lại bước nào** | thông điệp | chưa |
| `invariants.md` §10, §11 | giáo lý | không áp dụng được cho build (xem 4.3) |

### 4.2 Bằng chứng đang có cho skill build — và nó mỏng đến đâu

| Đã chạy | Chưa bao giờ chạy |
|---|---|
| 2 build control end-to-end, đều xanh (cặp Springer + `test_format_template`) | **bất kỳ model nào không phải Claude** — 0 lần cold-start |
| 5 injection ngày 2026-08-03, **tất cả nhắm vào PREP bước 2 / gate 9 / gate 10** | **PREP bước 1** — alias, audit font, viền bảng: khối cơ học lớn nhất của skill, chưa injection lần nào |
| Gate 9 lộ ra một lỗ (ROLELOG rỗng) và đã vá; gate 10 ra đời từ đợt đó | **gate 1–8** — chưa injection lần nào |
| Gate 9 chặn map hỏng của MiMo: 5/6 vai trò khớp 0 (đo 2026-08-08) | **REPAIR** — chưa injection lần nào |

Nói thẳng con số: **8 trong 11 gate hiện vẫn ở trạng thái "được tin là chặn", chưa phải "đã đo
là chặn"**. Đó chính xác là hình dạng của bài học đắt nhất dự án này từng học, và nó đã tái
diễn hai lần rồi.

### 4.3 Một lỗi cụ thể, tìm ra hôm nay: mục Report của build vi phạm chính invariant §11

`building-docx-from-template/SKILL.md` kết thúc bằng một mục **Report** thuần văn xuôi khuyến
nghị: *"đưa đường dẫn output, các dòng gate nguyên văn, rồi nói giới hạn — một cách trung
thực"*, cộng ba nhãn tự khai `visual_verification: screenshot | html | none`.

Ba điều làm nó thành lỗi chứ không phải phong cách:

1. Invariant §11 (vừa thêm) nói: **một phát hiện hạ cánh vào một check, hoặc không vào skill.**
   Mục này là advisory prose thuần.
2. Nó đã **hỏng khi đo**: run 2 ship ra một dòng `visual_verification: none` kèm lời tự quy
   kết sai về model — một chuỗi không hề phát sinh từ session của chính nó. Đúng lớp lỗi bịa
   provenance.
3. Nửa bóc tách vừa **xoá hẳn** lớp lỗi này bằng cách sinh contract từ sổ bằng chứng. Nửa build
   **không có sổ bằng chứng nào cả** — mọi phép đo của nó là chữ trên terminal, và bản báo cáo
   do agent gõ lại. Nghĩa là đúng khâu chép tay mà bên kia vừa loại bỏ thì bên này còn nguyên
   vẹn 100%.

### 4.4 Vậy skill build cần gì để "ổn" ngang nửa bóc tách

Khối lượng xấp xỉ đúng bằng những gì nửa bóc tách vừa nhận:

1. **Sổ bằng chứng + báo cáo được sinh ra** cho build (`<out>.evidence/`): output của PREP,
   `roles.log`, output gate, đường dẫn contact sheet. Báo cáo do một khối sinh ra, từ chối sinh
   khi sổ có lỗ. Việc này giết lớp lỗi ở 4.3 và cũng khiến `visual_verification` thành **dẫn
   xuất** (có file PNG và có ai đọc không) thay vì tự khai.
2. **Injection cho gate 1–8 và PREP bước 1**, mỗi gate một instance chưa từng quan sát — cùng
   kỷ luật đã dùng cho nửa bóc tách, và là thứ duy nhất biến "được tin là chặn" thành "đã đo".
3. **Cold-start test với chính hai model đó**, dùng bản đồ hỏng của MiMo làm input.
4. **Xử lý gate 11**: model local không có thị giác, nên tầng duy nhất nhìn được layout đang vô
   hiệu. Lựa chọn trung thực là để nó phát ra trạng thái `BLOCKED` tường minh thay vì một dòng
   tự khai — một gate không chạy được phải nói là nó không chạy được.

Cho tới khi làm xong 1–3, mọi câu về skill build trong tài liệu này là **thiết kế, không phải
kết quả**.

---

## 5. Cây file: khác gì so với hiện tại

```
.opencode/skills/
├── analyzing-docx-template/
│   ├── SKILL.md                          SỬA NHỎ  — bước 5 nói về example/counter_example
│   └── references/
│       ├── map-compiler.md               SỬA      — fixture check, whitelist mọi object,
│       │                                            digest từng input, version tool
│       ├── role-map.md                   SỬA      — schema thêm 2 trường + luật độc lập fixture
│       ├── evidence.md                   SỬA      — assertion chuyển sang so số đếm
│       └── style-vocabulary.md           GIỮ NGUYÊN
└── building-docx-from-template/
    ├── SKILL.md                          GIỮ NGUYÊN (trừ những gì cold-start test lộ ra)
    ├── references/
    │   ├── gates.md                      SỬA NHỎ  — thông điệp dấu nói rõ input nào lệch
    │   ├── invariants.md                 GIỮ NGUYÊN
    │   └── pandoc-officecli-gotchas.md   GIỮ NGUYÊN
    └── scripts/                          GIỮ NGUYÊN cả ba file Lua

experiments/                              (ngoài skill — test asset, không ship)
├── mutants/                              MỚI  bộ sinh mutant + mutation score
└── coldstart/                            MỚI  canary, map hỏng của MiMo, kết quả kỳ vọng

.github/ hoặc script repo                 MỚI  sinh lại + git diff --exit-code
```

**Không có file skill mới nào.** Đây là một ràng buộc tự đặt, không phải một sự trùng hợp:
`SKILL.md` càng dài thì càng ít được đọc — đã đo — nên mỗi phát hiện phải hạ cánh vào một check
đã tồn tại, hoặc không vào skill (invariant §11).

---

## 6. Luồng dữ liệu: khác ở đâu

Chỉ **bước 6 và bước 7** đổi. Bước 1–5 giữ nguyên hoàn toàn.

```
      … bước 1–5 không đổi …
              │
              ▼
   ┌──── bước 6: map-compiler (một khối) ────────────────────────┐
   │  compile     pick.json + clusters.tsv                       │
   │  stamp       compiled{ tool+version, digest TỪNG input,     │
   │                        body_sha, geom[], bool[] }           │  ← đổi
   │  dry-run 1   lên roundtrip.md          (kho ngữ liệu template)
   │  dry-run 2   lên content.md nếu có     (kho ngữ liệu nội dung)
   │  dry-run 3   lên example / counter_example từng vai trò      │  ← MỚI
   │  validate    + whitelist mọi object                         │  ← đổi
   │              + 0/0 mà không example  →  REJECT               │  ← MỚI
   │  promote     candidate → <template>.map.json                 │
   └─────────────────────────────────────────────────────────────┘
              │
              ▼
   ┌──── bước 7: contract generator ─────────────────────────────┐
   │  assertion đầy đủ:  tồn tại  →  BẰNG SỐ ĐẾM                 │  ← đổi
   │  sinh TEMPLATE_CONTRACT.md                                  │
   └─────────────────────────────────────────────────────────────┘

   ngoài đường ống:
     repo/CI     sinh lại + git diff --exit-code                    ← MỚI
     experiments bộ sinh mutant → mutation score                    ← MỚI
```

---

## 7. Cái gì **không** đổi

Nói rõ phần này vì nó lớn hơn phần đổi, và vì mọi thay đổi ở trên đều được thiết kế để không
chạm vào chúng:

* **Ba nguyên tắc gốc** và cả 11 invariant.
* **Phân vai hai skill** và ba hợp đồng nối chúng.
* **Bốn phase của build**, 10 gate, WARN typography, contact sheet.
* **Ba script Lua** — không file nào bị sửa. Dry-run vẫn là *chính bộ khớp của build*, nên
  không có khả năng trôi lệch giữa cái analysis kiểm và cái build chạy.
* **Phần do người viết vẫn là `pick.json` + một câu `note`.** Các thay đổi trên *thêm hai
  trường* vào file đó — chúng làm bề mặt phán đoán **rõ hơn**, không làm nó rộng ra: `example`
  không phải một quyết định mới, nó là phát biểu tường minh của quyết định vốn đã ngầm nằm
  trong selector.
* **Không có framework, không grammar-constrained decoding, không DSPy.** Đã loại có lý do:
  cái đầu cần quyền điều khiển bộ giải mã mà một file markdown không xin được; cái sau đã bị gỡ
  API từ DSPy 2.6.

---

## 8. Sau khi làm hết, cái gì vẫn còn hở

1. **Phần dư không rút gọn được.** Cụm #5 là byline hay tiêu đề phụ, gọi nó là gì, selector nên
   bám hình dạng nào. Sigma có đúng phần dư đó: fixture chứng minh rule nổ, **không bao giờ**
   chứng minh nó phát hiện đúng thứ cần phát hiện. Chỉ dry-run hai cột và checkpoint người chạm
   tới được.
2. **`example` là tự viết.** Nó nâng sàn cho *chết / không rõ / bị sửa*, không nâng sàn cho
   *đúng*.
3. **Gate 11 vẫn cần thị giác**, và model local vẫn không có. Tầng duy nhất nhìn được layout
   vẫn vô hiệu trong môi trường triển khai thật — không thay đổi nào ở trên chạm tới việc này.
4. **Phạm vi tài liệu chưa đo**: ánh xạ caption ảnh, placeholder → hình thật, footnote,
   cross-reference, section landscape, giãn cách bằng đoạn rỗng. Số trang TOC là giới hạn cứng
   (cần Word + Windows).
5. **Mọi phép đo đến giờ đứng trên một template và hai model.** Mutation score sẽ nói được bộ
   check có generic không; nó **không** nói được tập template có đại diện không.

---

## 9. Thứ tự đề xuất

Xếp theo tỉ lệ giá trị trên công sức, và mỗi bước để lại đường ống chạy được:

1. **Whitelist mọi object** (~6 dòng) — rẻ nhất, đóng nguyên một chiều chưa ai nhìn.
2. **`example` / `counter_example`** — biến ô 0/0 từ WARN thành có thể bác bỏ.
3. **Assertion so số đếm** — nâng cấp tại chỗ, cùng file.
4. **Digest từng input + version tool** — vài dòng, làm thông điệp lỗi chỉ đúng chỗ.
5. **Bộ sinh mutant** — cho ra con số để biết ta đang hội tụ hay đang vá.
6. **Sinh lại + `git diff --exit-code`** ở repo.
7. **Cold-start test skill build** — việc quyết định bài toán có được giải hay không, và là
   việc duy nhất trong danh sách có thể lật ngược kết luận của những việc trên.
