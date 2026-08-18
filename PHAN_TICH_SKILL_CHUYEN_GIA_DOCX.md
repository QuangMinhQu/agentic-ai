# `proposal-specialist-docx-writer` — phân tích và đối chiếu với hai skill DOCX của dự án

*Viết ngày 2026-08-10. Nguồn: đọc toàn bộ 19 tệp trong
`experts/proposal-specialist-docx-writer/` (SKILL.md, 5 references, 9 templates, 3 script
Python, 1 fixture) và toàn bộ `.opencode/skills/` hiện tại. **Chưa chạy thử skill của chuyên
gia** — mọi con số dưới đây là kết quả đọc mã và đếm, không phải kết quả thực nghiệm. Giới
hạn này được nói rõ ở Phần D.*

> Tài liệu này viết bằng tiếng Việt theo yêu cầu, giống hai tài liệu `KIEN_TRUC_SKILLS_*.md`.
> Mọi tệp bên trong skill vẫn giữ tiếng Anh.

---

## 0. Kết luận trước, lập luận sau

1. **Hai bên không giải cùng một bài toán.** Skill của chuyên gia là một *nhà máy sản xuất
   nội dung*: nó nhận thuyết minh đề tài + template, rồi nghiên cứu, điều phối subagent, viết
   nội dung khoa học, và cuối cùng mới dựng DOCX. Hai skill của mình là một *đường ống giữ
   hình thức*: nội dung đã có sẵn trong `content.md`, việc duy nhất là đưa nó vào template mà
   không đánh mất typography. Bài toán của họ **bao trùm** bài toán của mình ở tầng trên, và
   **nông hơn** hẳn ở tầng dưới.

2. **Điểm hội tụ đáng chú ý nhất: cả hai bên đều đã độc lập bỏ Python để chuyển sang
   officecli.** Pha 7 của họ ghi thẳng *"Không chạy `scripts/render_docx.py` và không dùng
   Python để sinh DOCX"* — nghĩa là 850 dòng renderer Python của họ đã bị khai tử đúng như
   1.206 dòng Python/Bash của mình hồi tháng 8. Hai đội, hai bài toán, cùng một kết luận về
   công cụ. Đây là bằng chứng ngoại vi mạnh nhất cho quyết định kiến trúc của mình.

3. **Nhưng họ chọn officecli làm *writer*, mình chọn pandoc.** Đây là xung đột thiết kế thật
   duy nhất giữa hai bên, và nó có điều kiện phân định rõ (§B7) chứ không phải chuyện sở
   thích.

4. **Bảy thứ nên nhập từ họ** (§B5), trong đó ba thứ vá đúng những lỗ mình đang có: kiểm tra
   part ẩn/metadata rò từ template, đối chiếu ngược section/header/footer với template, và
   tách trạng thái *"kỹ thuật PASS"* khỏi *"nội dung sẵn sàng"*.

5. **Sáu thứ mình có mà họ không** (§B6), tất cả đều thuộc cùng một họ: **cơ chế chống chính
   agent**. Skill của họ giả định agent trung thực và cẩn thận; skill của mình được viết sau
   khi đo được rằng nó không phải vậy.

---

# Phần A — Skill của chuyên gia

## A1. Hợp đồng: hai đầu vào bắt buộc, mười lăm hiện vật đầu ra

Skill từ chối chạy nếu thiếu **một trong hai** đầu vào:

| Đầu vào | Là nguồn chuẩn cho |
|---|---|
| Thuyết minh đề tài (DOCX) | tên đề tài, sản phẩm, mục tiêu, nội dung/công việc, yêu cầu chất lượng, tiến độ |
| Template chuyên đề (DOCX) | cấu trúc trình bày, styles, đánh số, header/footer, khổ giấy, lề, mục lục |

Luật số một: **không sao chép nội dung chuyên môn của template**, chỉ kế thừa hình thức. Kèm
một thang ưu tiên xung đột bốn bậc (yêu cầu người dùng > thuyết minh > template > thông lệ
học thuật) và một quy tắc đáng chú ý: khi thuyết minh có nhiều chuyên đề, chỉ được hỏi **một
câu** để chốt.

Đầu ra không phải một file mà là một **thư mục dự án 15 hiện vật**: `project-spec.md`,
`proposal.txt` + `proposal-structure.json`, `template.txt` + `template-structure.json` +
`template-format.md`, `requirement-matrix.md`, `outline.md`, `evidence.md`, `work-plan.md`,
`work/`, `manuscript.md`, `<slug>.docx`, `automated-validation.md`, `quality-report.md`,
cộng ba hồ sơ điều kiện (`selection-evidence.md`, `source-evidence.md`,
`source-module-map.md`).

Điều này giống hệt triết lý *sổ bằng chứng* (`<template>.evidence/`) của mình: **mọi bước ghi
ra file, bước sau đọc file chứ không đọc trí nhớ**. Hai bên đến từ hai hướng khác nhau nhưng
cùng một chỗ.

## A2. Tám pha

```
Pha 1  KIỂM KÊ      chạy docx_extract.py trên CẢ HAI file → txt + json + report
Pha 2  KHÓA SẢN PHẨM tìm đúng hàng chuyên đề trong bảng sản phẩm KH&CN, lập ma trận yêu cầu
Pha 3  PHÂN TÍCH MẪU đọc cấu trúc/định dạng, KHÔNG chép nội dung
Pha 4  ĐẶC TẢ       project-spec + requirement-matrix + work-plan, rồi outline tới H3
Pha 5  BẰNG CHỨNG   subagent nghiên cứu song song → evidence.md do agent chính hợp nhất
Pha 6  VIẾT         subagent viết từng phần vào work/drafts/ → agent chính hợp nhất manuscript.md
Pha 7  DỰNG DOCX    officecli MCP: merge template → xoá thân → batch dựng lại
Pha 8  KIỂM ĐỊNH    validate_docx.py + trích ngược + 6 cổng thủ công
```

Mỗi pha có **cổng thoát** viết thành câu kiểm được. Cấu trúc này song song với 7 bước của
`analyzing-docx-template` và 4 phase của `building-docx-from-template`, nhưng đặt trọng tâm
vào pha 2–6 (nội dung) thay vì pha 3 và 7 (hình thức).

## A3. Bốn cơ chế đáng học

### A3.1 Phân lớp phạm vi yêu cầu `G / S / X / A` — cơ chế tôi đánh giá cao nhất

Mỗi yêu cầu trong `requirement-matrix.md` **phải** thuộc đúng một lớp:

| Lớp | Nghĩa | Truyền cho subagent thế nào |
|---|---|---|
| `G` toàn cục | tiếng Việt, không bịa nguồn, bảo vệ thông tin, đúng phạm vi sản phẩm | mọi gói |
| `S` cục bộ | chỉ một chương/mục/bảng/câu hỏi | chỉ gói sở hữu phần đó |
| `X` liên phần có giới hạn | nhất quán ở một số phần xác định | liệt kê chính xác các phần |
| `A` sản phẩm/pha | định dạng, DOCX, validator, hồ sơ hành chính | chỉ gói kỹ thuật tương ứng |

Kèm luật cấm rõ ràng: *"Không được nâng một yêu cầu cục bộ thành yêu cầu toàn cục chỉ vì nó
quan trọng"*, và cấm lời nhắc kiểu *"hãy tuân thủ toàn bộ requirement-matrix.md"*.

Đây là một lời giải cho **context bleed** — bệnh mà bất kỳ hệ nhiều subagent nào cũng mắc:
nhồi toàn bộ yêu cầu vào mọi prompt, khiến gói viết chương 1 bị đánh trượt vì không chứng
minh được một yêu cầu thuộc chương 4. Hai tầng kiểm tra (cục bộ theo hợp đồng gói, rồi tích
hợp chỉ rà `G`/`X`) là hệ quả trực tiếp. **Dự án mình không có bất kỳ thứ gì tương đương**,
vì agent docx của mình là agent đơn.

### A3.2 Cổng bằng chứng — tách "kỹ thuật PASS" khỏi "nội dung sẵn sàng"

Câu quan trọng nhất trong toàn bộ skill nằm ở cuối `knowledge-architecture-profile.md`:

> *Validator DOCX `PASS` chỉ xác nhận kỹ thuật tệp, không thay các cổng nội dung trên.*

Cụ thể hoá: nếu công việc đòi *"lựa chọn mô hình phù hợp với đặc thù đơn vị"* mà chưa có Báo
cáo khảo sát, skill **không được** kết luận "lựa chọn". Nó chỉ được ra bản *dự thảo đề xuất*,
ghi rõ chưa hoàn thành, và bị cấm *"dùng validator kỹ thuật để che thiếu hụt nội dung"*. Bảy
nhóm bằng chứng thực tiễn bắt buộc được liệt kê thành checklist trong `selection-evidence.md`
với trạng thái `ĐỦ`/`THIẾU`.

Đây chính xác là bài học `invariants.md` §4 của mình (*"mọi gate cấu trúc đều xanh trong khi
toàn bộ hình thức đã bị làm phẳng"*) — nhưng chiếu lên trục nội dung thay vì trục hình thức.
Hai bên gặp nhau ở cùng một nỗi sợ: **một hệ đo sai thứ vẫn báo xanh.**

### A3.3 Cổng giọng văn công bố — và nó *có* răng

Có cả một mục *"Cổng chống tài liệu dạng checklist"* và *"Giọng văn tài liệu công bố"*, cấm
đưa ngôn ngữ điều phối (`Trạng thái bằng chứng`, `sẵn sàng nghiệm thu`, `Nội dung 2`,
`Công việc 2.1`, `T0+1`) vào thân tài liệu.

Điểm mấu chốt: **phần lớn luật này không dừng ở văn xuôi.** `validate_docx.py` mang một bảng
`META_COMMENTARY` gồm 10 mẫu regex chạy trên chính văn bản đã trích ngược từ DOCX đã giao, và
`(?:Nội dung|Công việc)\s+\d+(?:\.\d+)?` là một trong số đó. Theo thang tier của
`SKILLS_IMPROVEMENT_BACKLOG.md` thì đây là **tier 3** (cấm đúng giá trị đã thấy), nhưng nó
vẫn là *cưỡng chế*, không phải khuyến nghị — nên nó sẽ sống sót trên model yếu.

### A3.4 Profile kích hoạt có điều kiện

Hai hồ sơ chỉ bật khi gặp điều kiện, thay vì luôn nằm trong context:

- `knowledge-architecture-profile.md` — bật khi sản phẩm nhắc "mô hình tri thức", "kiến trúc
  hệ thống"…; thêm 5 cổng nội dung và 8 gói subagent bắt buộc.
- `source-evidence-profile.md` — bật khi có `src/`, với **hai chế độ**: `context-only` (mặc
  định — mã nguồn chỉ là bối cảnh nội bộ, cấm đưa công nghệ/locator/URL vào DOCX) và
  `implementation-audit` (chỉ khi người dùng yêu cầu rõ). Kèm năm trạng thái bằng chứng
  (`giao diện đã có` / `đã thấy điểm tích hợp` / `chỉ khai báo` / `không tìm thấy` / `không
  thể xác minh`) và luật cấm suy ra máy chủ từ một lời gọi HTTP.

Cơ chế "mặc định an toàn, nâng cấp phải có yêu cầu rõ" này là một mẫu thiết kế tốt và **mình
không có** — mọi reference của mình đều là loại nạp-khi-cần thủ công, không có điều kiện kích
hoạt viết thành luật.

## A4. Tầng công cụ: ba script Python

| Script | Dòng | Vai trò | Còn dùng? |
|---|---:|---|---|
| `docx_extract.py` | 366 | trích text + heading + bảng + section + thống kê định dạng → txt/json/md | **có**, Pha 1 và Pha 8 |
| `render_docx.py` | 850 | dựng DOCX từ Markdown trên chính gói OOXML của mẫu | **KHÔNG** — Pha 7 cấm |
| `validate_docx.py` | 676 | kiểm định DOCX đầu ra | **có**, Pha 8 |

`validate_docx.py` là phần mạnh nhất của bộ này: **33 điểm phát lỗi trực tiếp + 3 điểm gộp
danh sách + 3 cảnh báo + 16 mục PASS**, chia làm bốn nhóm:

1. **Tầng gói OPC** (9 lớp lỗi): XML sai cú pháp; `mc:Ignorable` tham chiếu prefix chưa khai;
   relationship part mồ côi; Id trùng; relationship trỏ part thiếu; tham chiếu `r:` không có
   relationship; `[Content_Types].xml` thiếu khai báo part; **media mồ côi**.
2. **Tầng vệ sinh mẫu**: còn part ẩn (comments, footnotes, customXml, embeddings, glossary,
   thumbnail, mailMerge…); **core properties còn metadata tác giả của template**;
   `updateFields` chưa bật.
3. **Tầng cấu trúc**: có field TOC; đủ 3 heading bắt buộc; heading đặc biệt đã tắt đánh số;
   ≥2 chương; chương kế thừa numbering; chương bắt đầu ở trang/section mới; heading không
   nhảy cấp; placeholder; **số từ trong ±15% mục tiêu**; đoạn dài lặp nguyên văn.
4. **Tầng bám mẫu và hình ảnh**: `styles.xml` và `numbering.xml` **giống hệt** template (so
   sánh sau khi canonicalize XML); **chữ ký section khớp tuyệt đối**; số hình = số field
   `SEQ Hình` và mỗi caption phải có `STYLEREF 1 \s`; tương tự cho bảng; hình vượt chiều rộng
   vùng in; hình dùng vùng cắt `a:srcRect`.

Cộng thêm hai bộ kiểm **nội dung** mà đường ống của mình hoàn toàn không có: 38 mẫu
`ENGLISH_TERMS` (lẫn tiếng Anh) và một bộ đếm liên từ tiếng Anh (`≥3` liên từ và `≥8` từ
ASCII trong một đoạn ⇒ câu tiếng Anh chưa Việt hoá), cộng 10 mẫu `META_COMMENTARY`.

## A5. Điểm hội tụ: officecli MCP

Pha 7 viết rất dứt khoát, và đáng đọc nguyên văn vì nó gần như là bản dịch của
`invariants.md` §6 và §7 của mình sang một chiến lược khác:

- Cấm `render_docx.py`, cấm Python sinh DOCX, cấm gọi binary qua shell.
- Nếu MCP `officecli` chưa khả dụng thì **dừng**, không tự quay về renderer Python.
- `load_skill word` trước thao tác ghi đầu tiên; `help docx <element>` khi chưa chắc schema —
  *"không đoán schema"* (chính là §9 *"Ask the tool, don't remember the tool"* của mình).
- Tạo file đầu ra bằng `merge template output --data '{}'` để **giữ gói mẫu làm nền thay vì
  tạo DOCX trắng**.
- Xoá thân mẫu theo thứ tự **ngược từ cuối lên**, giữ styles/numbering/theme/header/footer/
  sectPr và các paragraph mang section break.
- Từ ba thao tác trở lên thì gom thành `batch` JSON (mình cũng gom một `officecli batch` ở
  PREP, vì lý do nguyên tử + nhanh ~25×).

Đây là bằng chứng độc lập cho ba quyết định kiến trúc của dự án. Nhưng nó cũng lộ ra vấn đề
lớn nhất của bộ skill này, ở mục sau.

## A6. Sáu điểm yếu, đọc bằng đúng tiêu chuẩn dự án này đang dùng

**A6.1 — Pha 7 đã chuyển sang officecli, nhưng validator vẫn thừa hưởng giả định của
renderer đã chết.** Ba assertion cứng của `validate_docx.py` vốn do `render_docx.py` tự động
thoả mãn:

| Assertion | Renderer Python cũ | Đường officecli mới |
|---|---|---|
| `updateFields=true` | `enable_field_updates()` luôn set | Pha 7 chỉ nói *"bật … **nếu** schema OfficeCLI hỗ trợ"* |
| caption có `STYLEREF 1 \s` + `SEQ Hình` | `caption_paragraph()` sinh tự động | agent phải tự dựng field, không có gì bảo đảm |
| số hình = số caption | do renderer sinh cặp | phụ thuộc kỷ luật của agent |

Một luật khuyến nghị ("nếu hỗ trợ") đối mặt với một gate cứng (ERROR) là công thức cho một
vòng lặp sửa mò. Đây đúng là loại lệch mà `invariants.md` §11 của mình nói tới: **phần được
cưỡng chế và phần được khuyến nghị đã trôi ra xa nhau.**

Công bằng mà nói: validator **đã** được cập nhật một phần cho officecli — nó có ba ngoại lệ
riêng cho OfficeCLI (kho bibliography rỗng, note part chỉ có separator, `docProps/custom.xml`
toàn khoá `OfficeCLI.*`). Nên khoảng lệch hẹp hơn vẻ ngoài, nhưng vẫn có thật.

**A6.2 — Renderer đã chết vẫn nằm trong gói, kèm `__pycache__` biên dịch bằng CPython 3.9.**
850 dòng mã bị cấm gọi vẫn ngồi cạnh hai script được gọi, và `references/manuscript-format.md`
vẫn mô tả nó bằng thì hiện tại (*"Renderer tự chèn nhãn Hình…"*, *"Renderer giữ nguyên tỷ
lệ…"*). Một agent đọc reference đó sẽ tin renderer vẫn chạy. Dự án mình đã xử lý đúng ca này
bằng cách **dời** 1.206 dòng ra `experiments/retired-scripts/` chứ không để lại tại chỗ.

**A6.3 — Ràng buộc template hẹp hơn nhiều so với lời hứa.** `validate_supported_template_layout()`
đòi: đoạn không rỗng **đầu tiên** phải đúng chữ `MỤC LỤC`; tối đa 3 section; ranh giới thứ
nhất ngay trước `MỞ ĐẦU`, thứ hai ngay trước chương đầu. Template có trang bìa tĩnh, danh mục
chữ viết tắt, hay front matter khác đều bị từ chối. SKILL.md có nói điều này (*"phải điều
chỉnh renderer cho mẫu đó hoặc lắp ráp thủ công"*) — nhưng đó là một lời thú nhận, không phải
một lời giải. Đường ống của mình không có ràng buộc này, đổi lại phải trả giá bằng bản đồ vai
trò.

**A6.4 — Không có tầng phát hiện direct formatting.** Chiến lược "giữ nguyên gói OOXML" khiến
họ *miễn nhiễm* với lỗi làm phẳng của mình khi template dùng style thật. Nhưng họ cũng **mù**
với câu hỏi ngược lại: nội dung mới phải mang direct formatting nào để trông giống mẫu? Không
có bước phân cụm, không có khái niệm vai trò, và `styles.xml` bị khoá bằng so sánh
byte-identical — nên **mọi style mới đều là ERROR**. Với template kiểu "170/179 đoạn nằm trên
`Normal`", họ chỉ có một đường: dựng thủ công từng đoạn bằng direct formatting, không có hiện
vật nào ghi lại quyết định đó.

**A6.5 — Không có cơ chế nào chống chính agent.** Toàn bộ 15 hiện vật là Markdown do agent tự
khai và tự đọc lại. Không đóng dấu, không sha, không compile, không đối chiếu chéo bằng số.
Một `requirement-matrix.md` bịa ra vẫn trôi qua mọi cổng, vì cổng duy nhất đọc được bằng máy
là validator DOCX, mà validator không biết ma trận tồn tại. Mình đã đo được (2026-08-03,
2026-08-10) rằng đúng loại hồ sơ này **bị model viết tay thay vì compile ở 2/2 run**.

**A6.6 — Tỷ trọng văn xuôi khuyến nghị rất cao.** 470 dòng SKILL.md, cộng 5 reference, phần
lớn là mệnh lệnh dạng văn xuôi. Có bao nhiêu trong số đó hạ cánh xuống một check? Bảng đối
chiếu nhanh:

| Nhóm luật | Có check máy? |
|---|---|
| Tiếng Việt, giọng văn công bố, placeholder | **có** — regex trong validator |
| Bám mẫu: styles/numbering/section/caption/hình | **có** — validator |
| Phân lớp `G/S/X/A`, hợp đồng gói, quyền sở hữu tệp | không — chỉ văn xuôi + template rỗng |
| Cổng bằng chứng lựa chọn, 7 nhóm bằng chứng | không — checklist tự khai |
| 5 cổng của profile mô hình tri thức | không — tự khai trong `quality-report.md` |
| Hai chế độ mã nguồn, 5 trạng thái bằng chứng | không — tự khai |
| Chống tài liệu-checklist, tỷ trọng bảng/văn xuôi | không — "reviewer phải xác nhận" |

Nghĩa là: **tầng hình thức được cưỡng chế tốt, tầng nội dung — vốn là giá trị chính của bộ
skill này — gần như hoàn toàn dựa vào thiện chí của agent.** Đo lường của chính dự án mình
(hai run cold-start: bước cưỡng chế gần như hoàn hảo trên cả hai model, bước khuyến nghị suy
giảm gần hết) dự đoán phần dưới bảng này sẽ hỏng trước trên model yếu.

---

# Phần B — So sánh với hai skill của dự án

## B1. Trước hết: đây không phải hai lời giải cho cùng một bài toán

```
    CHUYÊN GIA                              DỰ ÁN NÀY
    ──────────                              ─────────
    thuyết minh.docx ─┐                     (nội dung đã có sẵn)
                      ├─► nghiên cứu            content.md ─┐
    template.docx ────┘    viết nội dung                    ├─► giữ typography ─► out.docx
                           dựng DOCX          template.docx ┘
                           kiểm định
```

Trục của họ là **truy vết yêu cầu → nội dung khoa học**. Trục của mình là **template →
typography**. Chỗ hai trục cắt nhau là bước dựng DOCX; đó là chỗ duy nhất so sánh trực tiếp
được, và cũng là chỗ duy nhất hai bên thật sự bất đồng.

Hệ quả thực tế: **có thể ghép hai bên chứ không phải chọn một.** Pha 1–6 của họ sinh ra
`manuscript.md`; đó chính là `content.md` mà `building-docx-from-template` cần. Pha 7–8 của
họ có thể thay bằng hai skill của mình. Đây là lựa chọn tôi khuyến nghị ở §C.

## B2. Bảng đối chiếu kỹ thuật

| Trục | Chuyên gia | Dự án này |
|---|---|---|
| Đầu vào | thuyết minh + template (bắt buộc cả hai) | content.md + template (+ map.json) |
| Nội dung | **skill tự nghiên cứu và viết** | do người dùng cung cấp |
| Số skill | 1 skill nguyên khối | 2 skill nối bằng 3 hợp đồng |
| Writer DOCX | **officecli** (merge → xoá thân → batch) | **pandoc** (reference-doc + 2 lua filter) |
| Cách giữ format | giữ nguyên gói OOXML của mẫu | copy mẫu thành ref.docx, alias style, áp bản đồ vai trò |
| Style mới | cấm (styles.xml phải giống hệt) | bắt buộc (pandoc cần ~50 tên style) |
| Direct formatting | không xử lý | **bản đồ vai trò** — lý do tồn tại của skill 1 |
| Kiểm định | 1 script 676 dòng + 6 cổng thủ công | 10 gate shell + 2 WARN + contact sheet |
| Kiểm nội dung | **có** (tiếng Việt, giọng văn, số từ, lặp đoạn) | **không có gì** |
| Kiểm thị giác | không có | contact sheet PNG + khai báo `visual_verification` |
| Điều phối subagent | **có, chi tiết** (G/S/X/A, hợp đồng gói, 2 tầng review) | không có |
| Hiện vật máy đọc | `*-structure.json` (chỉ để đọc) | `map.json` **có đóng dấu + được thực thi** |
| Chống agent gian/ẩu | không | stamp sha, compile thay gõ tay, compute-don't-ask |
| Bằng chứng thực nghiệm | 1 fixture markdown | 2 run cold-start, 5 lượt fault-injection |
| Kích thước | SKILL.md 470 dòng; toàn bộ ~172 KB | 2× SKILL.md (319+302 dòng); toàn bộ ~141 KB |
| Ngôn ngữ skill | tiếng Việt | tiếng Anh |

## B3. Đối chiếu từng cổng kiểm tra

Cột giữa là gate tương ứng của mình trong `references/gates.md`.

| Kiểm tra | Họ | Mình | Ghi chú |
|---|:--:|:--:|---|
| Schema/XML hợp lệ | ✅ tự cài | ✅ gate 1 | họ tự parse OPC; mình gọi `officecli validate` |
| Relationship mồ côi / Id trùng / part thiếu | ✅ | ❌ | **lỗ của mình** — `validate` có bắt hay không thì chưa đo |
| Media mồ côi | ✅ | ❌ | |
| Part ẩn rò từ template (comments, footnotes, customXml) | ✅ | ❌ | **lỗ thật** — ref.docx của mình là bản sao template, rủi ro y hệt |
| Core properties còn tên tác giả của mẫu | ✅ | ❌ | **lỗ thật**, và là vấn đề riêng tư chứ không chỉ kỹ thuật |
| `updateFields` | ✅ | ❌ | mình chỉ *nói* với người dùng là phải F9 |
| Có field TOC | ✅ | ❌ | |
| Heading bắt buộc / không nhảy cấp / ≥2 chương | ✅ | 🟡 gate 6 | gate 6 của mình chỉ hỏi "có heading nào không" |
| Chương bắt đầu ở trang mới | ✅ | ❌ | |
| Placeholder | ✅ | ✅ gate 4 | |
| Số từ trong ±15% mục tiêu | ✅ | ❌ | **lỗ** — mình không có khái niệm ngân sách độ dài |
| Đoạn dài lặp nguyên văn | ✅ (WARN) | ❌ | |
| `styles.xml` / `numbering.xml` khớp mẫu | ✅ byte-identical | ❌ *không thể* | pandoc buộc phải thêm style; mình dùng gate 3 thay thế |
| Chữ ký section khớp mẫu | ✅ | ❌ | **lỗ thật và nhập được ngay** |
| Xuất xứ font | ❌ | ✅ gate 3 | mình mạnh hơn hẳn: font phải *đến qua* style template định nghĩa |
| Rò literal LaTeX | ❌ | ✅ gate 2 | họ không có công thức trong phạm vi |
| Công thức display sống sót | ❌ | ✅ gate 5 | |
| Tham chiếu style treo | ❌ | ✅ gate 7 | đặc thù pandoc |
| Style bảng giải được | ❌ | ✅ gate 8 | đặc thù pandoc |
| Caption: số hình = số field SEQ, có STYLEREF | ✅ | ❌ | **lỗ** — mình chỉ WARN placeholder `[Hình 1]` |
| Hình vượt vùng in / bị cắt `srcRect` | ✅ | ❌ | **lỗ**, rẻ để nhập |
| Vai trò khớp ≥1 khối | ❌ | ✅ gate 9 | họ không có khái niệm vai trò |
| Style vai trò khớp bản đồ + dấu sha | ❌ | ✅ gate 10 | |
| Lẫn tiếng Anh trong nội dung | ✅ | ❌ | ngoài phạm vi của mình, nhưng cơ chế thì nhập được |
| Giọng văn / meta-commentary | ✅ | ❌ | |
| Thị giác | ❌ | ✅ gate 11 | |

Đếm thô: **họ có 12 kiểm tra mình không có; mình có 7 kiểm tra họ không có.** Nhưng phần lớn
12 cái kia thuộc tầng *vệ sinh gói và cấu trúc tài liệu* — rẻ, cơ học, và **nhập được gần như
nguyên văn**. 7 cái của mình thuộc tầng *xuất xứ và cưỡng chế*, đắt hơn để xây.

## B4. Ba chỗ hai bên tự đi tới cùng một kết luận

Hội tụ độc lập là bằng chứng mạnh hơn bất kỳ lập luận nào, nên ghi lại rõ:

1. **officecli thay Python để thao tác DOCX.** Họ: Pha 7 cấm renderer 850 dòng của chính mình.
   Mình: rút 1.206 dòng ra `experiments/retired-scripts/`. Cả hai đều giữ lại *đúng* phần
   Python nào chạy ở chỗ tool call không thay được (họ: extract/validate; mình:
   `compile_map.py` + 3 lua chạy trong tiến trình pandoc).
2. **"Hỏi tool, đừng đoán schema."** Họ: *"Dùng `help docx <element>` … không đoán schema"*.
   Mình: `invariants.md` §9, và thêm một bậc — khi help và file skill mâu thuẫn thì **help
   thắng**.
3. **Validator xanh ≠ tài liệu đúng.** Họ nói ở tầng nội dung, mình nói ở tầng hình thức, câu
   chữ gần như trùng nhau.

Một hội tụ nhỏ hơn nhưng thú vị: **quyền sở hữu tệp**. Bảng "Quyền sở hữu tệp" trong
`work-plan.md` của họ (mỗi tệp đúng một chủ, subagent không được chỉnh `manuscript.md`) là
cùng một ý tưởng với luật *"file duy nhất do người viết là `pick.json`"* của mình — giảm số
điểm mà một tác nhân được phép ghi.

## B5. Bảy thứ họ có mà mình không — xếp theo tỷ lệ giá trị/chi phí

| # | Hạng mục | Tier | Chi phí | Rủi ro nếu bỏ qua |
|---|---|:--:|---|---|
| 1 | **Part ẩn + core properties rò từ template** | 2 | thấp — một khối liệt kê namelist | Giao tài liệu mang comment, footnote và **tên tác giả của template**. Rò rỉ thật, không chỉ xấu. |
| 2 | **Chữ ký section khớp mẫu** | 2 | thấp — so sánh `sectPr` sau khi bỏ rsid | Lề, khổ giấy, header/footer trôi mà 10 gate hiện tại đều xanh |
| 3 | **Kế toán caption**: số hình = số caption, số bảng = số caption | 2 | thấp | Hình mất chú thích, danh mục hình rỗng |
| 4 | **Hình vượt vùng in / bị cắt `srcRect`** | 2 | rất thấp | Hình tràn lề — đúng loại lỗi mà gate cấu trúc mù và gate 11 chỉ thấy nếu có mắt |
| 5 | **Ngân sách độ dài từ chính template** (`content_word_count` ±15%) | 2 | thấp | Không có khái niệm "đủ dài"; hiện mình không đo gì về lượng |
| 6 | **Tách trạng thái kỹ thuật khỏi trạng thái nội dung** | 1 | trung bình — thêm một trường vào report | `GATE PASS` bị đọc thành "xong việc" |
| 7 | **Phân lớp phạm vi `G/S/X/A` + hợp đồng gói** | 1 | cao — cần thiết kế lại agent | Chỉ có nghĩa khi mình chuyển sang nhiều subagent |

Ghi chú về #1–#5: cả năm đều là *closed accounting* (đếm và đối chiếu), không phải danh sách
cấm — nên theo tiêu chí của `SKILLS_IMPROVEMENT_BACKLOG.md`, chúng là **tier 2 hợp lệ**, bắt
được cả những ca chưa ai gặp. Cả năm đều đọc được từ file đã giao bằng `officecli`, không cần
thêm phụ thuộc.

Ghi chú về #6: hiện `building-docx-from-template` chỉ có hai trạng thái `GATE PASS` /
`GATE REJECT`, đều nói về *hình thức*. Nhập ý tưởng của họ nghĩa là report phải nói thêm một
câu độc lập: nội dung đã đủ điều kiện giao hay chưa — và **không được suy ra từ gate**.

## B6. Sáu thứ mình có mà họ không — tất cả cùng một họ

1. **Đo thay vì nhớ.** Vocabulary style của pandoc được đo tại chỗ mỗi lần build (reference-doc
   + `ast_probe.lua`), không gõ tay thành danh sách. Bảng `ENGLISH_TERMS` 38 mục của họ là ví
   dụ ngược: một danh sách đóng viết tay, chỉ bắt được đúng những gì đã thấy.
2. **Compile thay vì chép tay, có đóng dấu.** `map.json` mang `body_sha` + `tool_sha`; gate 10
   từ chối bản đồ viết tay, bản đồ sửa sau khi compile, và bản đồ đóng dấu bởi compiler không
   phải bản đã cài. Không hiện vật nào của họ có tính chất này.
3. **Compute, don't ask** (§10). Verdict là phép đếm chứ không phải enum để model chọn — vì
   ba model cho ba đáp án khác nhau ở cùng một chỗ. Skill của họ có nhiều enum để agent tự
   chọn hơn (`ĐỦ`/`THIẾU`, năm trạng thái bằng chứng, `context-only`/`implementation-audit`),
   không cái nào được tính ra từ dữ liệu.
4. **Bản đồ vai trò và việc phát hiện làm phẳng.** Khái niệm trung tâm của skill 1 hoàn toàn
   không có bên họ.
5. **Tầng thị giác + khai báo trung thực.** Contact sheet mỗi lần build, và bắt buộc khai
   `visual_verification: screenshot | html | none` — *"bạn đã không nhìn gì cả, hãy nói
   thẳng"*. Họ không có ảnh nào.
6. **Bằng chứng thực nghiệm về chính skill.** Hai run cold-start hai model, năm lượt
   fault-injection, và invariant §11 rút ra từ đó (*prose khuyến nghị ≈ 0% tuân thủ mà vẫn tốn
   context*). Bộ của họ có đúng một fixture markdown 40 dòng.

## B7. Một xung đột thiết kế thật: ai viết tài liệu?

Đây là chỗ hai bên **không thể cùng đúng**, nên cần điều kiện phân định chứ không phải thoả
hiệp.

| | officecli làm writer (họ) | pandoc làm writer (mình) |
|---|---|---|
| `styles.xml` | giữ nguyên byte | bị pandoc viết lại; phải alias thêm ~50 style |
| Kiểm được "bám mẫu" bằng | so sánh bằng nhau — mạnh và rẻ | xuất xứ font (gate 3) — yếu hơn nhưng khả thi |
| Công thức toán | **đo được: 6/6 file lỗi literal LaTeX** qua `officecli add --type equation` | 0/6 lỗi |
| Bảng, danh sách, inline markup | agent phải dịch từng block thành thao tác | pandoc lo |
| Template lạ (bìa, front matter) | ổn — vì không dựng lại bố cục | ổn |
| Số thao tác cho tài liệu 25 trang | hàng trăm lệnh batch | một lệnh |

**Điều kiện phân định:**
- Tài liệu **có công thức toán** ⇒ pandoc. Bằng chứng 6/6 của mình đủ dứt khoát.
- Yêu cầu **`styles.xml` không được đổi một byte** (ví dụ nghiệm thu hợp đồng soi gói OOXML)
  ⇒ officecli, chấp nhận trả giá bằng công sức dựng từng block.
- Còn lại ⇒ pandoc, vì chi phí mỗi tài liệu thấp hơn một bậc độ lớn.

Lưu ý quan trọng: **bằng chứng 6/6 của mình đo trên `officecli add --type equation`, không
phải trên toàn bộ đường `merge → remove → batch` của họ.** Nó không chứng minh đường của họ
hỏng; nó chỉ chứng minh officecli không nên dựng *công thức*. Đừng dùng nó rộng hơn phạm vi
đã đo.

---

# Phần C — Kiến nghị

## C1. Nên nhập, theo thứ tự

**Đợt 1 — năm kiểm tra cơ học, gộp thành một gate mới trong `gates.md`** (ước tính một buổi):

Gate 12 *"vệ sinh gói và bám mẫu"*, gồm #1–#5 của §B5. Cả năm đọc được từ `out.docx` +
`template.docx` bằng `officecli`, không thêm phụ thuộc. Viết theo tinh thần đếm-và-đối-chiếu,
không phải danh sách cấm. Đặc biệt #1 nên chạy **cả trên `ref.docx` sau PREP**, vì đó là nơi
metadata template còn nguyên.

**Đợt 2 — một dòng trong report** (§B5 #6): tách `content_status` khỏi `GATE PASS`, và cấm suy
ra cái này từ cái kia. Rẻ, và vá đúng thất bại 2026-07-31 ở một trục mới.

**Đợt 3 — chỉ khi chuyển sang nhiều subagent** (§B5 #7): mô hình `G/S/X/A` + hợp đồng gói.
Đây là thiết kế tốt nhất trong bộ của họ, nhưng nó là lời giải cho một bài toán mình **chưa
có**. Nhập sớm là nhập nợ.

**Nhập ở dạng cơ chế, không phải dạng nội dung:** ý tưởng "profile kích hoạt có điều kiện" và
"mặc định an toàn, nâng cấp phải có yêu cầu rõ" (`context-only` → `implementation-audit`) đáng
mượn; danh sách lớp thực thể ngành Hoá học – Môi trường thì không.

## C2. Không nên nhập

- **Bảng `ENGLISH_TERMS` 38 mục** — tier 3 thuần tuý, và sai ngành thì sai hết.
- **Các profile theo lĩnh vực** (KHCN Hoá học – Môi trường, mô hình tri thức) — đúng cho bài
  toán của họ, vô nghĩa với đường ống template của mình.
- **Toàn bộ tầng thuyết minh KH&CN Việt Nam** (bảng sản phẩm, Nội dung/Công việc, biên bản
  nghiệm thu) — chỉ có nghĩa nếu mình cũng nhận thuyết minh làm đầu vào.
- **`render_docx.py`** — 850 dòng đã bị chính tác giả cấm gọi.
- **Chiến lược officecli-làm-writer** — trừ khi rơi vào đúng điều kiện ở §B7.

## C3. Ba câu hỏi cần người quyết

1. **Có ghép hai bên không?** Đề xuất của tôi: dùng Pha 1–6 của họ để sinh `manuscript.md`,
   rồi thay Pha 7–8 bằng hai skill của mình. Được: nội dung có truy vết + hình thức có bản đồ
   vai trò và 10 gate. Mất: mất ba kiểm tra bám-mẫu-tuyệt-đối của họ (đổi lấy gate 3), và phải
   dịch `manuscript-format.md` sang cú pháp pandoc — hai bên khác nhau ở đúng một chỗ đáng kể
   (`Bảng: <chú thích>` đứng trước bảng, và caption ảnh nằm trong alt text).
2. **Bài toán thật của mình có cần tầng nội dung không?** Nếu người dùng luôn tự viết
   `content.md` thì §B5 #6–#7 là thừa và chỉ nên lấy đợt 1.
3. **Có chấp nhận `styles.xml` bị pandoc sửa không?** Nếu bên nghiệm thu soi gói OOXML thì
   toàn bộ kiến trúc của mình phải xem lại — đây là câu hỏi ràng buộc mạnh nhất, và nó thuộc
   về người biết yêu cầu nghiệm thu.

---

# Phần D — Giới hạn của chính tài liệu này

Nói thẳng, vì đây là tiêu chuẩn dự án đang dùng:

1. **Chưa chạy skill của chuyên gia lần nào.** Không có thuyết minh thật, không có template
   của họ, không có MCP `officecli` được xác nhận trong phiên này. Mọi nhận định về hành vi là
   suy ra từ mã, không phải quan sát.
2. **Không có bằng chứng về chất lượng đầu ra thật của họ.** Một bộ skill có thể có ít cổng
   hơn mà vẫn ra tài liệu tốt hơn, nếu tầng nội dung của nó mạnh — và tầng nội dung là thứ
   không đọc mã nào đánh giá được.
3. **Các con số đếm là đếm tĩnh.** "33 điểm phát lỗi" là số lần gọi `errors.append`, không
   phải số lỗi phân biệt được trên thực tế; một vài điểm có thể không bao giờ chạm tới.
4. **Bảng §B3 giả định gate của mình chỉ bắt đúng thứ nó tuyên bố.** `officecli validate` có
   thể đã bắt sẵn vài lỗi OPC mà tôi ghi là "lỗ của mình". Cần một lần đo trước khi viết gate
   12, nếu không sẽ xây trùng.
5. **Chưa xem ba skill còn lại trong `experts/`** (`research-topic-docx` 56 KB,
   `scientific-diagram-renderer`, `scientific-source-figure-curator`). Riêng
   `research-topic-docx` là một đường ống chuyên đề 20–25 trang có `metadata.diagram-skill` và
   `source-figure-skill` trỏ sang hai skill kia — tức là bên đó **có một kiến trúc nhiều skill
   phối hợp** mà tài liệu này chưa đụng tới. Đáng đọc tiếp, và có thể sẽ đổi kiến nghị ở §C1
   đợt 3.
