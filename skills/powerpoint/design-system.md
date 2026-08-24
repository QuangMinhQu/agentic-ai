# Design System — sàn chất lượng bắt buộc

Đọc file này ở **Bước 2** của workflow, trước khi chốt thiết kế. Đây là sàn tối thiểu — deck vi phạm bất kỳ mục nào trong "Sàn chất lượng" đều coi là chưa đạt, bất kể nội dung hay.

---

## 1. Sàn chất lượng nội dung

- **Một ý mỗi slide.** Nếu slide cần tiêu đề thứ hai để giải thích nó chứa gì → tách slide. Gom các ý liên quan bằng section divider, không bằng mega-slide.
- **Mỗi slide có MỘT visual mang thông tin** (shape, chart, icon, bảng, ảnh) — không tính đồ trang trí. Deck toàn bullet thuần thì khác gì file Word. Ngoại lệ: slide quote, code block, một slide bảng tóm tắt duy nhất.
- **Speaker notes ở mọi slide nội dung** (`notes=...`): người thuyết trình cần kịch bản; khán giả không nên đọc slide nguyên văn.
- **Less is more — mọi element phải đáng chỗ.** Đừng đệm bằng stat trang trí, icon thừa, mục thừa ("data slop"). Slide trống thì sửa bằng layout và khoảng trắng, không phải bằng nội dung bịa ra; cần thêm lớn thì hỏi người dùng.
- **Copy đọc như người viết, không như AI.** Tiêu đề định hướng nội dung, không giật tít. Cấm: cấu trúc "Không phải X. Mà là Y.", kịch tính hóa giả tạo ("Khoảnh khắc kỳ diệu"), hype adjective (seamless, robust, game-changing, đột phá toàn diện). Để con số tự nói.
- **Sentence case** cho mọi tiêu đề/heading/label: "Cách hệ thống vận hành" — chỉ viết hoa chữ đầu và danh từ riêng.
- **Template có sẵn thắng tất cả.** File đã có theme/master thì tuân theo nó; các quy tắc bên dưới chỉ bổ sung phần template thiếu.

### Minimum-content gate — chống đẻ slide rỗng

- Body slide phải có takeaway + 2–4 support/evidence, hoặc một visual mang thông tin kèm interpretation, hoặc một decision/action cụ thể.
- Không đạt thì gộp với slide liên quan. Không dùng khoảng trắng để ngụy trang việc thiếu nội dung.
- Trước khi tách slide do density, kiểm tra cả hai slide sau tách đều đạt minimum-content gate; nếu một slide trở nên lèo tèo thì tái cấu trúc thay vì tách.
- Cover, closing, quote/statement có chủ ý và divider cần thiết là ngoại lệ; “một câu đặt giữa slide” không tự động trở thành statement slide.

---

## 2. Mật độ nội dung — gate đo được

Slide là để nhìn trong vài giây, không phải để đọc. Giới hạn **số ký tự text nhìn thấy** mỗi slide (không tính speaker notes):

| Loại slide | Ngân sách ký tự |
|------------|-----------------|
| Cover / divider / closing | ≤150 |
| Statement / quote | ≤200 |
| Slide nội dung (bullet, card, row) | ≤500 |
| Chart / diagram / bảng | ≤400 (chỉ nhãn + takeaway; con số thuộc về chart/bảng) |

Quy trình bắt buộc:

1. **Ước lượng trong outline**: mỗi slide trong build plan ghi số ký tự dự kiến của nội dung. Vượt ngân sách thì quyết định xử lý TRƯỚC khi dựng, không phải sau khi dựng xong mới chữa.
2. **Khi vượt ngân sách, xử lý theo thứ tự**: rút gọn câu chữ → chuyển thành diagram/chart/KPI callout → tách slide. **Tuyệt đối không giảm font để nhét nội dung.**
3. **QA phải chặn trước bàn giao**: `officecli score pptx <file> --json` trả `TEXT_DENSITY_HIGH` = REJECT (Gate 2c trong [qa-gates.md](qa-gates.md)). Lưu ý: số ký tự của score có thể tính cả phần text không nhìn thấy (chart part, notes...) — khi score báo vượt, tin score và xử lý slide được chỉ ra trong `slide_numbers`.

---

## 3. Typography — thang bậc cụ thể

**Không dựa default của theme** (theme drift giữa các master). Set kích thước tường minh trên mọi text. **Sàn chi tiết và quy ước dấu câu xem [RULE.md](RULE.md)** — khi hai file khác nhau, RULE.md thắng.

| Element | Tối thiểu | Thường dùng | Chiều cao shape tối thiểu |
|---------|-----------|-------------|---------------------------|
| Tiêu đề slide | **≥34pt bold** | 36pt | ≥2cm |
| Eyebrow / label đề mục | **≥20pt bold** | 22pt, cap-all + tracking vừa | ≥1cm |
| Section label / subtitle | ≥16pt / ≥18pt | 16–22pt | ≥1cm |
| Body text | **≥18pt** | 18–20pt | ≥1cm |
| Caption / nhãn nhỏ | **≥14pt muted** | 14pt | ≥0.6cm |
| Citation footnote | **≥12pt** | 12–13pt | ≥0.55cm/dòng; không dùng màu quá nhạt |

Quy tắc kèm theo:

- **Thang mặc định `36 → 22 → 18 → 14`** cho title → eyebrow → lead/body → caption. Không nhảy từ title 40pt xuống label 11pt.
- Rule of thumb chống tràn: **chiều cao shape tối thiểu ≈ font_pt × 0.05cm**. Sublabel 18pt trong box cao 0.8cm sẽ tràn.
- **Ngoại lệ hợp lệ duy nhất cho body <18pt**: axis label của chart, legend, footer/số trang, sublabel KPI ≤5 từ ("Active users"). Câu mô tả đầy đủ phải ≥18pt.
- **Body canh trái**; chỉ canh giữa cho tiêu đề và hero number.
- "Card không vừa chỗ" → bỏ bớt card, KHÔNG giảm font.
- Dùng `lineSpacing` (1.2–1.4x), `spaceBefore`/`spaceAfter`, `margin` để tạo nhịp; tránh lạm dụng `autoFit` (chữ tự thu nhỏ khó kiểm soát).

### Cặp font (tối đa 2 họ font mỗi deck)

Chọn theo sắc thái tài liệu. Font thứ ba (display) chỉ được phép cho số lớn/cover title nếu cặp chính giữ nguyên.

| Header | Body | Hợp với |
|--------|------|---------|
| Georgia | Calibri | Business trang trọng, tài chính, báo cáo điều hành |
| Arial Black | Arial | Marketing mạnh mẽ, ra mắt sản phẩm |
| Cambria | Calibri | Chuyên nghiệp truyền thống, pháp lý, học thuật |
| Trebuchet MS | Calibri | Tech thân thiện, startup, SaaS |
| Impact | Arial | Headline lớn, sự kiện, keynote |
| Consolas | Calibri | Developer tools, kỹ thuật |
| Calibri | Calibri Light | Corporate sạch, tối giản |

Set cả hai font tường minh trên từng shape (`font=Georgia` cho title, `font=Calibri` cho body), đồng thời ghi vào theme (`headingFont`/`bodyFont`).

---

## 4. Màu sắc

### Token — đặt tên vai trò, đừng nói chung chung

Ánh xạ vào theme/color thực tế khi dựng:

| Token | Vai trò | Ánh xạ gợi ý |
|-------|---------|--------------|
| `ink` | Chữ chính trên nền sáng; nền hero tối | `dk1` |
| `accent` | Thanh nhấn, highlight, CTA, icon key | `accent1` |
| `accent2/3` | **Chỉ** cho diagram/infographic cần phân biệt lane | `accent2`/`accent3` |
| `surface` | Fill panel/card nhạt | màu hex riêng hoặc `lt2` |
| `muted` | Caption, footer, axis label | màu hex riêng |
| `faint` | Đường kẻ mờ, label de-emphasized | màu hex riêng |
| `accentSoft` | Fill card được highlight (tint rất nhạt của accent) | màu hex riêng |

### Palette — tùy biến theo brand và chủ đề

Một màu **dominant 60–70% thị giác**, 1–2 màu hỗ trợ, 1 accent sắc. Không bao giờ các màu cân bằng ngang nhau. Nếu đổi màu của deck sang một chủ đề hoàn toàn khác mà vẫn "ổn" → chưa đủ đặc trưng cho chủ đề này.

| Theme | Primary | Secondary | Accent | Text | Muted |
|-------|---------|-----------|--------|------|-------|
| Midnight Executive | `1E2761` | `CADCFC` | `FFFFFF` | `333333` | `8899BB` |
| Coral Energy | `F96167` | `F9E795` | `2F3C7E` | `333333` | `8B7E6A` |
| Forest & Moss | `2C5F2D` | `97BC62` | `F5F5F5` | `2D2D2D` | `6B8E6B` |
| Charcoal Minimal | `36454F` | `F2F2F2` | `212121` | `333333` | `7A8A94` |
| Warm Terracotta | `B85042` | `E7E8D1` | `A7BEAE` | `3D2B2B` | `8C7B75` |
| Berry & Cream | `6D2E46` | `A26769` | `ECE2D0` | `3D2233` | `8C6B7A` |
| Ocean Gradient | `065A82` | `1C7293` | `21295C` | `2B3A4E` | `6B8FAA` |
| Teal Trust | `028090` | `00A896` | `02C39A` | `2D3B3B` | `5E8C8C` |
| Cherry Bold | `990011` | `FCF6F5` | `2F3C7E` | `333333` | `8B6B6B` |
| Dark Tech | `0B1120` | `1E293B` | `38BDF8` | `FFFFFF` | `94A3B8` |

Bảng này chỉ là **seed, không phải menu hay mặc định**: user đưa brand color thì theo brand; blend tự do theo chủ đề (ví dụ Forest primary + gold `D4A843` accent), miễn tương phản và vai trò token vẫn rõ. Không suy diễn rằng một ngành bắt buộc phải dùng một palette cố định.

### Sàn tương phản (bắt buộc)

- Nền sáng → chữ dùng cột **Text**; nền tối → chữ `FFFFFF` hoặc Secondary sáng. **Muted** chỉ cho caption/footer/axis.
- Sơ đồ khoa học không dùng panel xám rất nhạt trên nền gần trắng nếu không có outline đủ rõ. Thành phần chính phải có contrast cao hơn metadata; node khác vai trò cần phân biệt rõ bằng value/chroma/outline, không chỉ chênh vài phần trăm độ sáng.
- **Fill brightness <30%** (`1E2761`, `36454F`, berry/cherry đậm...): mọi chữ, icon, chart series trên đó phải `FFFFFF` hoặc brightness >80%. **Mid-gray (~44% như `6B7B8D`) đọc được trên laptop nhưng biến mất trên máy chiếu.**
- **Không đặt chữ nhỏ đọc được lên nền accent rực** — accent dành cho thanh nhấn, icon, fill trang trí.
- Kiểm tra cả cặp chữ/nền khi dùng màu scheme (`accent1`...) — resolve ra hex rồi mới phán tương phản.

---

## 5. Grid, margin, khoảng trắng

Slide chuẩn widescreen **33.87 × 19.05cm** (960 × 540pt). Tư duy như lưới 12 cột:

- **Margin mép ≥1.27cm** (≈48pt) mọi phía.
- **Gap giữa các khối: chọn MỘT giá trị duy nhất** (0.76cm hoặc 1.27cm) và dùng nhất quán toàn deck — gap lẫn lộn nhìn như đồ chưa hoàn thiện.
- **≥20% diện tích là khoảng trắng.** Lấp đầy mọi pixel = nghiệp dư.
- **Compose, đừng web-center**: khoảng trắng là cấu trúc. Slide nặng phần trên, trống 1/3 dưới là bố cục đúng; bất đối xứng có chủ đích (nội dung trái, thở bên phải) "thiết kế" hơn là căn giữa mọi thứ. Đừng lấp gap chỉ vì nó ở đó.
- **Công thức card grid** (không nhặt tọa độ bằng tay):

```
usable    = 33.87 − 2·margin − (N−1)·gap
col_width = usable / N
```

Ví dụ 3 card, margin 1.27cm, gap 0.76cm: `usable = 33.87 − 2.54 − 1.52 = 29.81 → col_width ≈ 9.94cm`; x lần lượt `1.27, 11.97, 22.67`.

---

## 6. Motif — cam kết một yếu tố nhận diện

Chọn **MỘT** element đặc trưng và lặp lại trên mọi slide: số section trong vòng tròn fill màu, ảnh bo tròn một bán kính thống nhất, icon trong vòng tròn cùng kích cỡ, góc card cùng radius. Khai báo nó trong build plan trước khi dựng:

```
Motif: số thứ tự section trong vòng tròn accent, 48pt trắng
```

Motif phụ chỉ được phép nếu không cạnh tranh với motif chính. **Style một slide rồi bỏ trống các slide còn lại = deck nhìn như bị bỏ dở.**

---

## 7. Chiến lược nền theo ngữ cảnh

**Gate bắt buộc: nền phải phục vụ nội dung, không phục vụ default.** Không có chế độ sáng/tối mặc định và không có mode nào phải xin phép riêng. Build plan ghi `background strategy` cùng lý do dựa trên brand, khán giả, môi trường trình chiếu, mật độ thông tin và nhịp kể chuyện.

- **All-dark**: hợp keynote, nội dung cinematic, tech, ảnh/video sáng hoặc không gian tối; kiểm từng run chữ, chart và icon, không để màu `dk1` thừa kế sai.
- **All-light**: hợp handout, báo cáo, workshop hoặc không gian sáng; dùng hierarchy, khoảng trắng và accent để tránh cảm giác tài liệu Word.
- **Sandwich / mixed**: dùng khi cần bookend, phân section, đổi trạng thái hoặc tạo cao trào.
- **Colorful / image-led / gradient**: được phép khi màu mang vai trò rõ như category, trạng thái, mood hoặc emphasis. Giới hạn bằng token và bảo đảm contrast; không rải màu ngẫu nhiên.

**Chống đơn điệu theo ngữ cảnh**: mọi slide cùng nền vẫn hợp lệ nếu có chủ ý và layout/nhịp kể chuyện đủ biến hóa. Chỉ REJECT khi nền, bố cục và nhịp đều lặp vô cớ, hoặc contrast/khả năng đọc không đạt. Không dùng số lượng nền sáng/tối làm proxy cho chất lượng.

Khi hoàn toàn không có tín hiệu thiết kế, dùng palette ở trên làm seed để phác thảo rồi kiểm lại theo khán giả. Tránh be/cream (`F5F5DC`, `FAF0E6`...) nếu không có lý do chủ đề hoặc brand.

---

## 8. AI tells — danh sách cấm

Những dấu hiệu khiến slide nhìn ra "AI làm" ngay lập tức:

1. **Gạch/thanh ngang dài trang trí** — tell số 1, gồm underline dưới title, divider và baseline chạy xuyên slide. Cấm shape có `width >= 25% slideWidth` và `height <= 0.15cm`; dùng khoảng trắng, alignment hoặc grouping thay thế. Timeline không được miễn trừ chỉ vì gọi line là baseline.
2. **Card bo góc với sọc màu viền cạnh trái** — tell số 2. Muốn tách card thì dùng fill nền khác biệt nhẹ, shadow, hoặc icon.
3. **Card-row lặp lại trên mọi slide** — làm deck giống landing page HTML. Không dùng card-grid quá hai slide liên tiếp; xen statement, half-bleed, data slide, sơ đồ hoặc bố cục bất đối xứng.
4. **Emoji làm iconography** (trừ khi brand dùng emoji) — dùng shape hoặc asset icon thật.
5. **Tiêu đề Title Case** + copy hype — xem mục 1.
6. **Layout lặp lại mọi slide** — thay đổi pattern giữa các slide (xem [layout-library.md](layout-library.md)).
7. **Số liệu/placeholder giả** — không tự bịa số, ngày hiện tại, tên công ty giả; thiếu asset thì dùng image placeholder (xem [layout-library.md](layout-library.md)).
