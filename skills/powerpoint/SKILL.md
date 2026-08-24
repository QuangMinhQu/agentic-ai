---
name: powerpoint
description: Tạo mới, chỉnh sửa, kiểm tra và bàn giao file PowerPoint (.pptx) bằng OfficeCLI. Dùng khi người dùng yêu cầu tạo presentation/slide deck (từ prompt, file markdown, docx/xlsx, hoặc template có sẵn), thêm hoặc sửa slide, text, hình ảnh, bảng, biểu đồ, connector, theme, slide master/layout, tạo slide sinh động với hiệu ứng reveal/focus/animation, hoặc yêu cầu validate/sửa lỗi file .pptx.
---

# Skill PowerPoint (OfficeCLI)

Skill này hướng dẫn agent xây dựng và chỉnh sửa presentation `.pptx` chất lượng tốt bằng OfficeCLI — CLI thao tác trực tiếp OpenXML, không cần cài Microsoft Office.

**Skill gồm file chính này + 5 file tham khảo cùng thư mục.** File chính đủ để bắt đầu; khi đến bước tương ứng trong workflow, ĐỌC file tham khảo được chỉ định trước khi làm bước đó.

| File | Nội dung | Đọc khi |
|------|----------|---------|
| [RULE.md](RULE.md) | **Quy ước đầu ra**: sàn font, màu sắc, dấu gạch ngang | Luôn đọc ở Bước 2 trước khi đặt text |
| [design-system.md](design-system.md) | Sàn chất lượng, typography, palette/token, grid, motif, AI tells | Bước 2 — trước khi chốt thiết kế |
| [layout-library.md](layout-library.md) | 13 layout pattern kèm số đo + recipe, bảng chọn chart, diagram | Bước 4 — khi dựng từng slide |
| [dynamic-slides.md](dynamic-slides.md) | Reveal từng phần, focus/dim, morph, loop, transition | Bước 5 — khi deck ở chế độ động |
| [inputs-and-images.md](inputs-and-images.md) | Chuyển đổi markdown/docx/xlsx/csv/pdf + xử lý ảnh | Bước 0/4 — khi có file đầu vào hoặc ảnh |
| [qa-gates.md](qa-gates.md) | 4 gates QA, adversarial checklist, reviewer, bàn giao | Bước 7 — trước khi bàn giao |

---

## 1. Nguyên tắc bắt buộc

1. **Ưu tiên MCP tool.** Nếu session có MCP tool của OfficeCLI (tên thường dạng `officecli_officecli`, chỉ nhận tham số `command` là chuỗi lệnh), dùng nó thay vì gọi shell. Chỉ fallback sang Bash khi không có MCP tool.
2. **Help-first — tuyệt đối không bịa.** Khi không chắc tên property, giá trị enum hay cú pháp, chạy `help pptx <element>` (mục 3). Schema trả về từ `help` là tài liệu kỹ thuật có thẩm quyền; skill này chỉ là bản tóm tắt.
3. **Không hard-code một template duy nhất.** Mỗi deck có mục đích, khán giả, thương hiệu khác nhau. [layout-library.md](layout-library.md) là kho pattern để CHỌN, không phải khuôn để đúc.
4. **QA gates trước khi bàn giao.** Không bao giờ giao file khi chưa qua đủ 4 gates trong [qa-gates.md](qa-gates.md). `validate` pass ≠ đẹp — deck "đúng schema nhưng xấu" vẫn là CHƯA XONG.
5. **Đường dẫn 1-based và phải quote.** `'/slide[1]'` — shell có thể glob-expand `[ ]`.
6. **Animation chọn lọc theo nội dung.** Không animate mọi slide theo mặc định. Chỉ dùng reveal/focus/morph khi motion giúp hiểu trình tự, dependency, comparison hoặc data build; slide không cần motion phải để tĩnh (chi tiết [RULE.md](RULE.md) mục 7 và [dynamic-slides.md](dynamic-slides.md)).
7. **Sàn chất lượng là bắt buộc, không phải gu.** Một ý mỗi slide, body ≥18pt, title ≥34pt (mặc định 36pt), eyebrow 22pt, mỗi slide có visual mang thông tin, speaker notes ở slide nội dung — chi tiết [RULE.md](RULE.md) và [design-system.md](design-system.md).
8. **Style phải thích ứng theo ngữ cảnh.** Chọn sáng/tối, font, palette và mức độ chuyển động theo yêu cầu, brand, chủ đề và khán giả. Không áp đặt một chế độ màu; chỉ dùng seed trong [design-system.md](design-system.md) khi không có tín hiệu thiết kế nào khác.
9. **Workspace có ranh giới rõ.** Quét `inputs/` trước khi làm; mọi deck bàn giao phải nằm trong `output/`, không để `.pptx` mới ở thư mục gốc.
10. **Density và variety là gate đo được.** Ước lượng mật độ chữ và ghi layout/substyle từng slide ngay trong outline (Bước 1); QA chặn bàn giao khi `officecli score` còn `TEXT_DENSITY_HIGH` / `VARIANT_VARIETY_LOW` hoặc score < 90 (chi tiết [design-system.md](design-system.md) mục 2, [layout-library.md](layout-library.md), [qa-gates.md](qa-gates.md) Gate 2c).

---

## 2. Cách gọi công cụ

### Qua MCP (ưu tiên)

MCP tool nhận duy nhất tham số `command` — dòng lệnh đầy đủ (không cần chữ `officecli` ở đầu):

```
command: "help pptx shape"
command: "create deck.pptx"
command: "add deck.pptx /slide[1] --type shape --prop text=Hello --prop x=2cm --prop y=3cm"
command: "view deck.pptx issues"
```

### Qua Bash (fallback)

```bash
officecli <verb> <file> [path] [--type ...] [--prop key=value ...] [--json]
```

Thêm `--json` cho `get`/`query`/`validate`/`view issues` khi cần phân tích kết quả có cấu trúc.

### Các verb chính

| Verb | Công dụng |
|------|-----------|
| `create <file>` | Tạo file .pptx trống (từ chối ghi đè file đã tồn tại) |
| `view <file> <mode>` | `outline`, `text`, `annotated`, `stats`, `issues`, `html`, `screenshot`, `svg` |
| `get <file> <path> [--depth N]` | Đọc node theo đường dẫn |
| `query <file> <selector>` | Truy vấn kiểu CSS, ví dụ `shape[fill=FF0000]` |
| `set <file> <path> --prop k=v` | Sửa property |
| `add <file> <parent> --type t --prop k=v` | Thêm element mới |
| `remove` / `move` / `swap` | Xóa / di chuyển / hoán vị element |
| `batch <file> --commands '[...]'` | Nhiều thao tác trong một chu kỳ (atomic: 1 item lỗi = rollback hết) |
| `validate <file>` | Validate theo OpenXML schema |
| `save <file>` / `close <file>` | Flush ra đĩa (giữ resident) / flush + giải phóng file |

---

## 3. Hệ thống help — tra cứu khi không chắc chắn

```
help pptx                      # Danh sách mọi element của pptx
help pptx shape                # Schema đầy đủ: properties, alias, ví dụ, readback
help pptx add chart            # Chỉ các property dùng được với verb add
help pptx chart-axis           # Element con (trục biểu đồ)
help all                       # Dump toàn bộ schema (grep khi cần tìm)
```

- Lệnh báo lỗi / property bị từ chối → đọc kỹ thông báo; nếu lỗi gợi ý tên đúng thì dùng, nếu không tra help.
- Không bịa tên property, không đoán giá trị enum, không giả định element con tồn tại nếu chưa thấy trong `help`.

---

## 4. Workflow chuẩn

1. Bước 0: Quét `inputs/` và phân tích yêu cầu.
2. Bước 0b: Research và khóa source log/slide budget.
3. Bước 1: Outline, title sequence và motion plan.
4. Bước 2: Design system, đọc [RULE.md](RULE.md) và [design-system.md](design-system.md).
5. Bước 3: Tạo presentation và theme.
6. Bước 4: Dựng slide, đọc [layout-library.md](layout-library.md).
7. Bước 5: Làm động nếu cần, đọc [dynamic-slides.md](dynamic-slides.md).
8. Bước 6: QA gates, đọc [qa-gates.md](qa-gates.md).
9. Bước 7: Validate, save và bàn giao.

Với file có sẵn (template của người dùng): bắt đầu bằng `view <file> outline`, `get <file> /`, `get <file> /slidemaster[1]` để hiểu cấu trúc trước khi sửa. **Quy ước của template có sẵn luôn thắng design system của skill.**

### Bước 0 — Quét input và phân tích yêu cầu

- Quét `inputs/` và lập danh sách file liên quan trước khi đọc nội dung. Không tự dùng file không liên quan chỉ vì nó có mặt trong thư mục.
- **Prompt trực tiếp phải được ghi thành file yêu cầu trước khi làm bất cứ bước nào khác**: tạo `inputs/<ten-deck>-request.md` theo [RULE.md](RULE.md) mục 0. Nếu prompt còn thiếu hoặc mâu thuẫn ở điểm có thể làm đổi đáng kể deck, hỏi tối đa ba câu quan trọng trước khi hoàn thiện bản nháp.
- Sau khi tạo bản nháp, gửi link Ctrl+click cho user kiểm tra và **chờ phê duyệt rõ ràng**. Kể cả prompt đã đủ thông tin cũng không được bỏ qua bước này. Chưa được duyệt thì dừng, không research, outline hay dựng PPTX.
- Khi user yêu cầu sửa, cập nhật cùng file request và xin duyệt lại. Chỉ sau khi user duyệt mới ghi trạng thái `ĐÃ DUYỆT`; lúc đó file yêu cầu trở thành nguồn chỉ đạo duy nhất cho phiên dựng deck. Không tiếp tục dựa vào trí nhớ hội thoại; chỉ đọc file request và các tài liệu trong `inputs/` mà request liên kết.
- Đặt tên output bằng kebab-case, có nghĩa và không ghi đè ngoài ý muốn: `output/<ten-deck>.pptx`.
- **Loại đầu vào**: prompt trực tiếp / file markdown / docx / xlsx / csv / ảnh → quy tắc trích xuất trong [inputs-and-images.md](inputs-and-images.md). PDF: OfficeCLI không đọc được — đề nghị user export, đừng giả vờ đọc.
- **Chế độ trình bày**: đánh giá theo từng slide; static là hợp lệ và được ưu tiên khi motion không tăng khả năng hiểu.
- Làm rõ ngắn gọn các điểm thật sự chặn việc hiểu yêu cầu: mục đích, khán giả, file nguồn bắt buộc, quyền research và xung đột brand/template. Số slide, layout và motion có thể tự quyết theo rule, không hỏi chỉ để đẩy quyết định cho user.
- Khi đủ thông tin, ghi prompt gốc, câu trả lời xác nhận và giả định được phép vào file request ở trạng thái `BẢN NHÁP CHỜ DUYỆT`; chỉ chuyển sang Bước 0b sau khi user duyệt và trạng thái đổi thành `ĐÃ DUYỆT`.
- Mọi Markdown do agent tạo phải tuân thủ [RULE.md](RULE.md) mục 0: tiếng Việt chuyên nghiệp, trung tính, đúng chức năng tài liệu; không dùng giọng chat hoặc các cụm máy móc như “nguồn sự thật”, “AI-gen”, “hard cap”, “đã verify”.

### Bước 0b — Research và khóa phạm vi

- Prompt chỉ có chủ đề/vấn đề → research theo [RULE.md](RULE.md) mục 5 trước outline; lập source log, đánh dấu claim nào cần proof và gắn citation với slide dự kiến.
- Người dùng không nêu số slide → dùng budget thích ứng trong [RULE.md](RULE.md) mục 6 theo loại deck và lượng nội dung. Không có giới hạn cứng chung; review một paper thường 12–18 slide, hai paper thường 16–24 slide.
- Ghi một dòng `Slide budget: N (reason: ...)` trong file request để user duyệt. Sau khi duyệt, tăng quá 10% hoặc hơn 2 slide phải cập nhật request và xin duyệt lại.

### Bước 1 — Outline + title sequence

1. Viết danh sách TẤT CẢ tiêu đề slide theo thứ tự TRƯỚC. Ai chỉ đọc tiêu đề mà không theo được mạch → sửa mạch ngay (rẻ hơn sửa sau 10 slide).
2. Chọn MỘT ngữ pháp tiêu đề (tất cả cụm danh từ, hoặc tất cả câu hành động) và giữ nhất quán. **Sentence case**: "Cách hệ thống vận hành", không viết hoa kiểu Title Case.
3. Mỗi slide kèm: takeaway + support/evidence + loại nội dung + layout/substyle + ước lượng ký tự + **claims cần proof + citation IDs** + minimum-content verdict (KEEP/MERGE). Khóa giọng văn theo file request; với deck khoa học/kỹ thuật, tách rõ phát hiện của nguồn khỏi nhận xét reviewer theo [RULE.md](RULE.md) mục 5. Motion plan bắt buộc ghi `static` hoặc `goal/clicks/reason`; connector phải xuất hiện cùng/sau node nó nối.
4. **Build plan phải ghi `background strategy` và LÝ DO**: có thể là light, dark, colorful, image-led, gradient, sandwich hoặc mixed theo từng section/slide. Không có fallback sáng/tối mặc định; chọn theo nội dung, brand, khán giả, môi trường trình chiếu và nhịp kể chuyện (gate trong mục 7 [design-system.md](design-system.md)).
5. Với prompt hỏi một vấn đề, ưu tiên mạch answer-first: câu trả lời chính → cơ chế/nguyên nhân → bằng chứng/lựa chọn → trade-off/rủi ro → khuyến nghị. Không tự thêm agenda/divider cho deck dưới 10 slide nếu không cần.

### Bước 2 — Design system → đọc [RULE.md](RULE.md) + [design-system.md](design-system.md)

[RULE.md](RULE.md) là quy ước đầu ra bắt buộc (sàn cỡ chữ, token màu, quy tắc dấu gạch ngang — cấm `--`/`---` trong text). Chốt trước khi tạo slide: bảng màu (token + palette), cặp font, thang bậc kích thước theo RULE.md, grid/margin/gap, motif và chiến lược nền theo ngữ cảnh. Ghi vào theme để dùng màu scheme nhất quán toàn deck. Với bảng, đặt màu chữ header tường minh theo từng cell/run: fill tối dùng `FFFFFF`; không dựa vào theme inheritance và không để header trống.

### Bước 3 — Tạo presentation + theme

```
create deck.pptx
set deck.pptx / --prop title="..." --prop author="..."
set deck.pptx /theme --prop headingFont=... --prop bodyFont=... --prop accent1=... --prop dk1=... --prop lt1=...
```

### Bước 4 — Dựng slide → đọc [layout-library.md](layout-library.md)

Kỷ luật dựng:

- **Build theo thứ tự trình chiếu** (cover → nội dung → closing), append tuyến tính, tránh tính index.
- **Custom design dùng `layout=blank`** và tự đặt mọi element — không dựa placeholder mặc định. `layout=` chỉ là metadata, placeholder KHÔNG tự sinh; muốn có thì dùng shorthand `title=`/`text=` hoặc thêm `placeholder`/`shape` chủ động.
- **Đặt tên shape lúc tạo** (`name=HeroTitle`) và address bằng `@name=` — ổn định qua reorder/z-order. `@id=` (lệnh add trả về) cũng ổn định nhưng kém dễ đọc.
- **Z-order**: thêm trang trí nền TRƯỚC, tiêu đề/nội dung SAU (thêm sau = nằm trên); sửa bằng `zorder=back/front`.
- **Speaker notes ở mọi slide nội dung**: `notes=` KHÔNG nhận lúc `add` slide — dùng `set /slide[N] --prop notes="..."` ngay sau khi add (đã kiểm chứng).
- **Citation trên slide**: claim kiểm chứng được phải có marker số mũ `¹/²/³` và footer `[1]/[2]/[3]` trong `CitationRule` + `CitationText` theo [RULE.md](RULE.md) mục 5. Footer phải có locator đủ để tìm lại nguồn (`domain/path`, DOI hoặc arXiv ID) và gắn hyperlink trực tiếp khi nguồn có URL; speaker notes chứa citation cùng URL đầy đủ. Không dùng `[n]` cùng baseline với câu, không thêm citation giả cho common knowledge và không tuyên bố link bấm được khi chưa kiểm tra.
- Sau mỗi thao tác cấu trúc (slide mới, chart, connector): `get '/slide[N]' --depth 1` xác nhận id trước khi chồng thêm.
- ≥3 thao tác cùng file → `batch`. Text: `\n` = đoạn mới, `\v` = ngắt dòng trong đoạn. Paragraph/run cho text trộn định dạng.

### Bước 5 — Motion chọn lọc → đọc [dynamic-slides.md](dynamic-slides.md)

Triển khai motion plan khi chuyển động giúp hiểu. Architecture/process/pipeline/dependency từ 3 bước trở lên phải reveal theo luồng, trừ khi request yêu cầu static/handout hoặc build plan chứng minh all-at-once rõ hơn. Giữ 0–2 click/body slide; tối đa 3 cho process/data build. Không loop nếu người dùng không yêu cầu ngữ cảnh kiosk/playful/ambient.

### Bước 6–7 — QA + bàn giao → đọc [qa-gates.md](qa-gates.md)

Chuỗi gate: validate → issues → placeholder scan → **score** (khi khả dụng) → visual audit (adversarial). Sửa theo vòng lặp tối đa 3 lần. Với `officecli score pptx output/<ten-deck>.pptx --json`: mục tiêu `overall_score ≥ 90`; **không bàn giao** khi còn `TEXT_DENSITY_HIGH` hoặc `VARIANT_VARIETY_LOW`; `used_visual: false` nghĩa là visual chưa chạy → ghi "not visually verified", không tuyên bố PASS visual. Lưu vào `output/<ten-deck>.pptx`, chạy `tests/run-tests.ps1 output/<ten-deck>.pptx` (thêm `-Dynamic` khi áp dụng), rồi `save` và bàn giao với đường dẫn + tóm tắt cấu trúc + kết quả từng gate. `BLOCKED` hoặc exit code khác 0 không được coi là đạt.

---

## 5. Định dạng giá trị đã kiểm chứng

| Loại | Định dạng | Ví dụ |
|------|-----------|-------|
| Màu sắc | hex, `rgb()`, tên màu, màu scheme | `FF0000`, `#FF0000`, `red`, `rgb(255,0,0)`, `accent1`, `dk1` |
| Kích thước/độ dài | **bắt buộc có đơn vị** (số trần = EMU!) | `2cm`, `1in`, `72pt`, `914400` |
| Cỡ chữ | pt | `14`, `14pt`, `10.5pt` |
| Gradient fill | `C1-C2[-góc]`, `radial:C1-C2-focus` | `FF0000-0000FF-90` |
| Line (viền) | `màu[:độ-rộng[:kiểu]]` | `FF0000:1.5:dash` |

**CẢNH BÁO (đã kiểm chứng):** `x`, `y`, `width`, `height` của shape/picture/table/chart mà không đơn vị thì được hiểu là **EMU** (1pt ≈ 12700 EMU) — `x=40` ≈ 0.003cm, element coi như biến mất ở góc slide. Luôn ghi đơn vị: `x=40pt`, `width=5cm`.

---

## 6. Lỗi thường gặp (engineering)

| Lỗi sai | Cách đúng |
|---------|-----------|
| Bịa tên property | Chạy `help pptx <element>` trước |
| Path không quote | Luôn quote: `'/slide[1]/shape[2]'` |
| Tưởng `shape[1]` là nội dung | Thường là title placeholder — kiểm tra bằng `get --depth 1` |
| Dùng index vị trí qua nhiều bước | Ưu tiên `@name=` / `@id=` |
| `layout=` mong tự sinh placeholder | Chỉ là metadata; dùng shorthand hoặc thêm chủ động |
| File đang mở trong PowerPoint/WPS | Đóng trước khi officecli ghi |
| `\n` khi muốn ngắt dòng trong đoạn | `\n` = đoạn mới; `\v` mới là ngắt dòng trong đoạn |
| Dấu `$` trong text qua shell | Nháy đơn: `--prop text='$15M'`; trong batch JSON nhớ escape |
| Bàn giao khi chưa `save` | Luôn `save`/`close` trước khi chương trình khác đọc file |
| Sửa chart type sau khi tạo | chartType chỉ set lúc add; đổi loại = remove + add mới |
| Số trần cho x/y/width/height | = EMU. Luôn kèm đơn vị (đã kiểm chứng) |
| `notes=` trong `add slide` | Không được nhận — `set /slide[N] --prop notes=...` sau khi add (đã kiểm chứng) |
| Shape không `text=` rồi add paragraph | Chừa paragraph[1] rỗng gây khoảng trống — đặt text đầu qua `text=` hoặc remove p[1] (đã kiểm chứng) |
| `srcRect` cho `picture` | `picture` chỉ nhận `crop=` (phần trăm); `srcRect`/`fillRect` thuộc shape fill `image=` (đã kiểm chứng) |
| Path Windows trong batch JSON | Backslash phải escape: `D:\\\\folder\\\\anh.png` |
| Morph không chạy | `get /slide[N]` — tên shape phải có prefix `!!`; clone bằng `add / --from` để giữ tên/vị trí |
| Gắn animation lên `connector` | OfficeCLI từ chối (chỉ shape/chart nhận animation) — slide động dùng shape `geometry=line` + `tailEnd` thay connector (đã kiểm chứng) |
| Trong batch, connector đứng trước shape nó nối | `from`/`to` phải tham chiếu shape đã add trước trong cùng batch (đã kiểm chứng) |
| File `.ps1` tiếng Việt không có BOM | PowerShell 5.1 đọc thành ANSI → lỗi syntax ma. Luôn lưu UTF-8 **có BOM** (đã kiểm chứng) |
| `ConvertFrom-Json -Depth` trên PS 5.1 | PS 5.1 không có tham số `-Depth` (chỉ PS 7+); dùng trần `ConvertFrom-Json` (đã kiểm chứng) |

Lỗi thiết kế (deck xấu, chữ tràn, màu chìm...) xem checklist trong [qa-gates.md](qa-gates.md) và [design-system.md](design-system.md).
