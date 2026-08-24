# Layout Library — chọn pattern, đừng chế bừa

Đọc file này ở **Bước 4** trước khi dựng slide. Mỗi slide chọn MỘT pattern; thay đổi pattern giữa các slide (lặp lại một pattern duy nhất khiến deck trông đơn điệu). Đây là kho building block — nội dung đòi hỏi layout khác thì xây layout khác, nhưng phải có lý do.

## Variety gate (bắt buộc)

- **Build plan phải ghi layout/substyle cho từng slide** trước khi dựng (Bước 1).
- **Không dùng cùng một substyle cho toàn bộ body slides.**
- **Không dùng card-grid/card-row quá 2 slide liên tiếp** — chuỗi card lặp lại là lý do deck giống landing page HTML.
- **Deck ≥6 slide: tối thiểu 3 họ layout khác nhau**, phù hợp nội dung.
- Xen kẽ statement, data slide, diagram, timeline, half-bleed, bố cục bất đối xứng giữa các body slide.
- **Variety phục vụ nội dung, không quay ngẫu nhiên để đủ quota**: số liệu → data slide/KPI; quy trình → flow/timeline; so sánh → two-column/bảng; tuyên bố lớn → statement. Chọn pattern theo loại nội dung, rồi mới kiểm tra mình có đang lặp substyle không.
- QA đối chiếu: `officecli score` trả `VARIANT_VARIETY_LOW` = chưa đạt, phải tổ chức lại layout rồi kiểm tra lại (Gate 2c trong [qa-gates.md](qa-gates.md)).

Quy ước số đo: slide 33.87 × 19.05cm (960 × 540pt); `M` = margin (≥1.27cm ≈ 48pt), `G` = gap (chọn 1 giá trị cố định). Mọi ví dụ dùng đơn vị `cm` hoặc `pt` — **không bao giờ số trần** (số trần = EMU).

---

## Bảng pattern nhanh

| # | Pattern | Khi nào dùng | Số đo chính |
|---|---------|--------------|-------------|
| 1 | Cover | Slide đầu | Title 40–48pt, meta line 14–16pt muted |
| 2 | Section divider | Mở đầu mỗi section | Nền tối + số section lớn mờ phía sau |
| 3 | Two-column | Khái niệm + minh chứng; so sánh 2 lựa chọn | Mỗi cột ≈14–15cm, gap 1cm |
| 4 | Card grid (2–4 card) | Pillar, bước quy trình, nhóm tính năng | Công thức grid mục 4 design-system |
| 5 | KPI callout | Một/vài số lớn duy nhất | Số 60–72pt + sublabel ≤5 từ |
| 6 | Data slide | Chart + bình luận | Chart 2/3 trái + insight card 1/3 phải |
| 7 | Timeline / Gantt | Roadmap, kế hoạch, sprint | Header cột + phase bar + milestone |
| 8 | Flowchart / process | Quy trình, pipeline | Box + connector có mũi tên |
| 9 | Decision tree | Nhánh YES/NO | Diamond trên, nhánh trái-phải, terminal dưới |
| 10 | Icon rows / icon grid | Lợi ích, năng lực, checklist | Icon circle 1.5–2cm, ≤4 hàng |
| 11 | Half-bleed image | Hero moment, case study | Ảnh full 1 nửa slide, nửa kia nội dung |
| 12 | Code panel | Snippet API, config, JSON | Nền tối + font mono + caption |
| 13 | Quote | Trích dẫn quan trọng | Chữ lớn canh giữa + nguồn muted |

---

## Recipe chi tiết

### 1. Cover

Kết quả thị giác: nền tối (hoặc nền ảnh có scrim), title lớn, meta line, đủ yếu tố định hướng — title + subtitle + người trình bày/khách hàng + ngày. Chỉ có title đọc như slide bỏ dở.

```
add deck.pptx / --type slide --prop layout=blank --prop background=1E2761
add deck.pptx '/slide[1]' --type shape --prop name=CoverTitle \
  --prop text="Đánh giá chiến lược FY26" \
  --prop x=2cm --prop y=6.5cm --prop width=29.87cm --prop height=3.5cm \
  --prop font=Georgia --prop size=44 --prop bold=true --prop color=FFFFFF --prop align=center
add deck.pptx '/slide[1]' --type shape --prop name=CoverMeta \
  --prop text="Chuẩn bị cho Ban lãnh đạo Acme — Triển vọng FY26" \
  --prop x=2cm --prop y=10.5cm --prop width=29.87cm --prop height=1.5cm \
  --prop font=Calibri --prop size=16 --prop color=CADCFC --prop align=center
```

Title có thể canh trái thay vì giữa (hiện đại hơn) — nhưng chọn một kiểu và giữ cả deck.

### 2. Section divider

Cover thu gọn + **số section khổng lồ mờ đặt TRƯỚC** (thêm trước để z-order nằm sau chữ). Text-only không dùng được `opacity` (opacity cần fill để bám — đã kiểm chứng), nên dùng màu hòa sẵn với nền, ví dụ nền `1E2761` thì số màu `2A3570`:

```
add deck.pptx '/slide[N]' --type shape --prop name=BigNum --prop text="01" \
  --prop x=22cm --prop y=2cm --prop width=12cm --prop height=12cm \
  --prop size=220 --prop bold=true --prop color=2A3570 --prop align=center
# rồi mới thêm title section lên trên
```

### 3. Two-column

Text trái + visual phải (hoặc 2 cột so sánh). Mỗi cột ≈14–15cm, gap 1cm. Cột phải là ảnh/chart/sơ đồ; nếu cả hai cột là chữ → cân nhắc pattern khác (deck toàn chữ là thất bại).

### 4. Card grid

Grid math từ design-system: `col_width = (33.87 − 2M − (N−1)G) / N`. Card cùng chiều cao, fill `surface` hoặc fill đậm + chữ trắng; heading 20pt bold, body 14–18pt. Không quá 4 card một hàng; 5–6 card → lưới 2×3.

### 5. KPI callout — số khổng lồ

Element phổ biến nhất của deck điều hành. Số **60–72pt bold** + sublabel ≤5 từ bên dưới (14–16pt muted). Dùng shape text, **KHÔNG dùng chart**.

**Quy tắc sizing (đã kiểm chứng logic)**: số 60pt chứa ~5 ký tự trong card rộng 9.78cm (`84.2`, `118%`). Giá trị dài hơn (`$84.2M`) → tách: `$84.2` là số lớn, "USD millions" là sublabel — không giảm font để nhét đơn vị.

Card grid 3 KPI + 1 card "watch" màu cảnh báo để risk đọc được trong 1 giây:

```
# Card nền:  x=1.27/11.97/22.67cm, y=5cm, width=9.94cm, height=7cm, fill=1E2761 (hoặc B85042 cho card watch)
# Số lớn:    cùng x, y=5.8cm, height=3cm, size=60, bold, color=FFFFFF, align=center
# Sublabel:  cùng x, y=9.2cm, height=1cm, size=14, color=CADCFC, align=center
# Chip +24%: cùng x, y=10.4cm, height=1cm, size=14, bold, align=center
```

### 6. Data slide — chart + insight card

Trái 2/3: chart với màu series theo palette. Phải 1/3: card "Insight chính" — heading 20pt + body 18pt; khán giả đọc takeaway trước khi đọc cột.

```
add deck.pptx '/slide[N]' --type chart --prop chartType=column \
  --prop data="Thực tế:42,45,48,55;Kế hoạch:40,42,45,48" \
  --prop categories="Q1,Q2,Q3,Q4" --prop colors=1E2761,CADCFC \
  --prop legend=bottom --prop gridlines=E0E0E0:0.5 \
  --prop x=1.5cm --prop y=4.5cm --prop width=20cm --prop height=13cm
# Insight card: shape nền surface x=23cm y=4.5cm width=9.5cm height=13cm + heading + body bên trong
```

### 7. Timeline / Gantt

Cột thời gian (tháng/quý) làm header bar fill accent; mỗi phase là roundRect spanning số cột; milestone là ellipse trên baseline cuối. Số đo: `colW = CW / số_cột`; phase bar `x = M + start·colW + 0.1cm`, `w = span·colW − 0.2cm`. Phase quan trọng fill `ink`, còn lại fill `accent`.

### 8. Flowchart / process

Box + connector. **Mọi connector phải có đầu mũi tên** (`tailEnd=triangle`) — không có thì thành đường kẻ vô hướng.

Grid math cho 4 box ngang (margin 1.5cm, box 6cm): `gap = (33.87 − 3 − 24)/3 = 2.29cm`; x lần lượt `1.5, 9.79, 18.08, 26.37`. Mỗi box tự chứa label (`valign=middle`) — không cần shape chữ chồng lên.

```
add deck.pptx '/slide[N]' --type connector \
  --prop from='/slide[N]/shape[@name=Step1]' --prop to='/slide[N]/shape[@name=Step2]' \
  --prop shape=elbow --prop color=5B6472 --prop tailEnd=triangle
```

Hướng dẫn diagram:

- Box = hệ thống / actor / bước; arrow = data/control flow.
- Ưu tiên flow trái → phải; **nét đứt (`lineDash=dash`) = optional / async / feedback**.
- Chỉ label arrow khi nghĩa không hiển nhiên.
- `accent2`/`accent3` để tách lane/domain phụ.
- Không vẽ diagram dày đặc phải zoom. Rút gọn hoặc dùng overview + detail; chỉ tách khi mỗi slide mới đạt minimum-content gate và vẫn nằm trong slide budget.

### 9. Decision tree

Diamond trên giữa (`geometry=diamond`), nhánh YES trái / NO phải, cả hai hội tụ vào terminal dưới. Quy ước màu: đỏ = dừng/escalate, xanh dương = chuẩn, xanh lá = an toàn. Ví trí tham khảo slide 33.87cm: diamond `x=14.9cm y=2.5cm w=7cm h=3.5cm`; YES `x=3cm y=8cm`; NO `x=23cm y=8cm`; terminal `x=14.9cm y=13.5cm`. Nhớ mũi tên cho cả 4 connector.

### 10. Icon rows / icon grid

Icon trong vòng tròn fill (1.5–2cm) + heading bold + mô tả ngắn; 3–4 hàng là tối đa. Không có sẵn thư viện icon thì dùng geometry đơn giản (ellipse với ký tự/số) hoặc image placeholder — KHÔNG dùng emoji.

### 11. Half-bleed image

Ảnh chiếm full nửa trái/phải (cao = chiều cao slide), nửa kia là cột nội dung ≥14cm. Ảnh xử lý theo [inputs-and-images.md](inputs-and-images.md) (photo → crop cover, không viền). Đây là pattern "hero moment" — mỗi deck dùng 1–2 lần, không lạm dụng.

### 12. Code panel

Shape fill tối (`1E293B`/`0F172A`) + text font mono (`font=Consolas`) 12–14pt, giữ dòng bằng `\v`, margin đủ rộng. Caption nguồn italic muted bên dưới. Chỉ hiện phần code phục vụ luận điểm — không dump cả file.

### 13. Quote

Chữ lớn (24–32pt) canh giữa hoặc canh trái, khoảng trắng rộng, nguồn nhỏ muted bên dưới ("— Tên, chức danh"). Có thể thêm dấu ngoặc kép khổng lồ opacity thấp làm motif. KHÔNG gạch dưới, KHÔNG hộp viền quanh quote.

---

## Bảng chọn chart

Sai loại chart = hỏng bài test 3 giây:

| Hình dạng dữ liệu | Dùng | Tránh |
|-------------------|------|-------|
| So sánh hạng mục (A vs B vs C) | `column` (dọc) / `bar` ngang khi ≥6 hạng mục | pie (lát dính nhau), line (không có trục thời gian) |
| Time series, 1–3 chuỗi | `line` | area (che nhau), bar (ngầm hiểu rời rạc) |
| Phần của tổng thể, 2–5 lát | `pie` / `doughnut` | pie ≥8 lát (không đọc được) |
| Tương quan / phân bố | `scatter` | line (ngầm hiểu thứ tự) |
| Nhiều hạng mục × metric, dày | stacked `column` hoặc heatmap/bảng | mỗi metric một chart nhỏ — hãy gom |
| KPI đơn (một số lớn) | **Shape text 60–72pt**, không phải chart | gauge chart, bar tí hon |

Rule of thumb: >3 chuỗi VÀ >8 hạng mục → tách 2 chart hoặc chuyển bảng.

Chart sạch: `legend=none` nếu chỉ 1 chuỗi; `gridlines` nhạt (`E0E0E0:0.5`); `dataLabels=value` khi cần đọc số; series color theo palette, không lấy màu mặc định.

---

## Bảng — giữ nhỏ để đọc được

- Bảng trên slide phải đọc được trong vài giây: ≤6–7 dòng, ≤5 cột; dữ liệu lớn hơn → tách slide hoặc chuyển chart.
- Header row: fill accent/đậm + chữ trắng `FFFFFF` + bold (`headerFill=`). Phải đặt font color tường minh cho **từng cell/paragraph/run**; không dựa vào màu mặc định hoặc theme inheritance.
- Không để header cell trống. Bảng so sánh phải ghi rõ cột đối tượng, ví dụ `Tiêu chí | MASA | Skill-MAS`; bảng ablation phải ghi rõ model/setting tương ứng. Số header phải khớp số cột dữ liệu.
- Nếu header dùng fill sáng, dùng chữ `ink` và kiểm contrast; không cố dùng chữ trắng trên mọi màu nền.
- Body 14–16pt (không nhỏ hơn trừ bảng dày đặc bất khả kháng); border hairline (`border.all="0.5pt solid D5D9E0"`), bỏ border dọc nếu thừa.
- Số canh phải, chữ canh trái — nhất quán.

---

## Image placeholder — khi thiếu asset

Không bịa ảnh, không fake số. Đặt **hộp xám + caption in nghiêng mô tả chính xác cái cần có** để người dùng thay sau, và nói rõ với họ:

```
add deck.pptx '/slide[N]' --type shape --prop name=ImgPlaceholder \
  --prop text="[Ảnh sản phẩm chụp góc 3/4, nền sáng — cần asset từ team Design]" \
  --prop x=.. --prop y=.. --prop width=.. --prop height=.. \
  --prop fill=E5E7EB --prop color=5B6472 --prop size=14 --prop italic=true \
  --prop align=center --prop valign=middle
```

Dùng tiết kiệm; caption phải cụ thể (không phải "[ảnh ở đây]").

---

## Z-order & thứ tự dựng

### Citation footer — chỉ khi slide có claim cần proof

- Đặt `CitationRule` ngay trên footer, canh theo content margin, dài 20–35% slide width và không full-width.
- Đặt `CitationText` bên dưới, 12–13pt, tương phản rõ, tối đa 2 dòng. Dạng ngắn phải gồm tên nguồn và locator có thể tìm lại: `[1] Tác giả/Tổ chức, Tên tài liệu, năm, DOI/arXiv ID` hoặc `[1] Tổ chức, Tên trang, domain/path, ngày truy cập`. Gắn hyperlink vào dòng nguồn khi có URL; URL đầy đủ và citation chi tiết đồng thời nằm trong speaker notes. Trong nội dung, dùng marker số mũ `¹` thay cho `[1]` cùng baseline.
- Giữ citation trong safe margin và không để footer đẩy nội dung chính lên thành vùng trống vô nghĩa. Không có claim cần proof thì không tạo footer.

Trong mỗi slide: thêm trang trí nền trước (BigNum, scrim, shape nền) → khối nội dung → tiêu đề sau cùng. Element thêm sau nằm trên; cần sửa dùng `zorder=back/front` rồi `get --depth 1` lại trước khi chồng thêm.
