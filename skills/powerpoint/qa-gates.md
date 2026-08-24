# QA Gates — không bàn giao khi chưa qua đủ

Đọc file này ở **Bước 6–7**. Giả định mặc định: **deck luôn có vấn đề**. Vòng render đầu tiên gần như không bao giờ đúng; nếu bạn không tìm thấy lỗi nào, nghĩa là bạn chưa soi đủ kỹ.

**CẢNH BÁO: structural score 100 KHÔNG thay thế visual review.** Score/harness chỉ thấy cấu trúc (mật độ chữ, variety metadata, schema) — không thấy connector trôi nổi ở frame đầu, nền tối đơn điệu, vùng trống vô nghĩa, hay element cắt ở mép. Deck score 100 vẫn có thể FAIL visual; phải chạy đủ Gate 3 (hoặc ghi rõ phần nào not visually verified).

Delivery gate: mọi gate PASS thì mới bàn giao. Thất bại ở bất kỳ gate nào → sửa và kiểm tra lại từ gate đó. `validate` pass chỉ là Gate 1 — nó chứng minh file đúng cú pháp OOXML, KHÔNG chứng minh file đẹp. Gate không chạy được (thiếu tool/renderer) phải ghi **BLOCKED** — không bao giờ coi BLOCKED là PASS, cũng không báo PASS giả cho phần chưa kiểm tra được.

---

## Gate 0 — Research, scope và slide economy

Trước khi validate file, kiểm file request và build plan:

- Phải có `inputs/<ten-deck>-request.md` theo [RULE.md](RULE.md) mục 0. File này chứa prompt gốc, xác nhận/giả định, file nguồn liên kết, output dự kiến và trạng thái `ĐÃ DUYỆT`. Thiếu request, còn `BẢN NHÁP CHỜ DUYỆT`, request mâu thuẫn hoặc agent đã research/dựng trước khi user duyệt → **BLOCKED/REJECT**.
- Đối chiếu deck và build plan với file request, không đối chiếu bằng trí nhớ hội thoại. Deck dùng file ngoài `inputs/` mà request không liên kết, hoặc tự research khi request cấm → REJECT.
- Kiểm văn phong mọi Markdown do agent tạo theo [RULE.md](RULE.md) mục 0. Request/build plan dùng giọng chat, emoji, tiếng lóng, thuật ngữ máy móc như “nguồn sự thật/AI-gen/hard cap/đã verify”, tuyên bố kiểm chứng không có dấu vết hoặc trộn sai chức năng tài liệu → REJECT và viết lại trước khi tiếp tục.

- Prompt chỉ có chủ đề/vấn đề phải có source log 3–5 nguồn, ưu tiên ít nhất 2 nguồn sơ cấp; mọi claim cần proof gắn citation ID và slide. Không research được → BLOCKED, không bịa.
- Có `Slide budget: N` cùng lý do, phù hợp loại deck theo [RULE.md](RULE.md) mục 6 và đã được người dùng duyệt trong file request. Không có giới hạn cứng chung. Deck tăng quá 10% hoặc hơn 2 slide so với budget đã duyệt mà chưa xin duyệt lại → REJECT.
- Deck dưới 10 slide không có agenda/divider hình thức.
- Mỗi body slide pass minimum-content gate: takeaway + support/evidence, visual + interpretation, hoặc decision/action. Slide không pass phải MERGE.
- Motion plan mỗi slide ghi static hoặc goal/clicks/reason; slide động quá 2 click (quá 3 với process/data build), loop không có yêu cầu, hoặc animation chỉ “cho sinh động” → REJECT.

Gate này chống hai thất bại đối nghịch: slide quá dày và deck dài do tách thành nhiều slide rỗng.

## Gate 1 — Schema

```
validate deck.pptx
```

Có lỗi schema → REJECT, đọc thông báo, sửa, chạy lại đến khi sạch.

## Gate 2 — Issues tự động

```
view deck.pptx issues          # có thể lọc --type format|content|structure, thêm --json
```

Liệt kê vấn đề overflow/format/structure (shape lệch khỏi slide, hint text-fit, contrast cơ bản...). Còn bất kỳ issue nào → REJECT, sửa, chạy lại đến khi sạch.

## Gate 2b — Placeholder sót

```
view deck.pptx text
```

Quét output tìm: `xxxx`, `lorem`/`ipsum`, `<TODO>`, `placeholder`, `{{...}}`, `$VAR$`, "this slide layout", dấu cách thừa, tiêu đề trống, cặp `()`/`[]` rỗng trong tiêu đề chart. Trúng bất kỳ cái nào → REJECT.

## Gate 2c — Score (chạy khi khả dụng)

```
officecli score pptx deck.pptx --json
```

Chỉ chạy khi bản officecli đang cài có lệnh `score` (thăm dò bằng `officecli score --help` trước). Lưu ý: có **hai dự án khác nhau cùng tên "officecli"** (bản prompt-generator chỉ có `new/score/review`; bản DOM/OpenXML có `validate/view/get/query`) — đừng mặc định lệnh của bản này tồn tại ở bản kia.

Đọc JSON và xử lý:

- `overall_score` — mục tiêu mặc định **≥ 90** (nâng ngưỡng nếu người dùng yêu cầu cao hơn). Dưới ngưỡng → REJECT, sửa, chạy lại.
- `issues[].code` — **chặn bàn giao** khi còn bất kỳ mã nào: `TEXT_DENSITY_HIGH`, `VARIANT_VARIETY_LOW`, hoặc issue `severity: high`. Issue thường kèm `slide_numbers` → sửa đúng slide đó theo quy tắc density/variety trong [design-system.md](design-system.md) + [layout-library.md](layout-library.md), không tìm cách lách công cụ.
- `used_visual` — nếu `false` (ví dụ thiếu LibreOffice): visual chưa chạy → Gate 3 chỉ được tính theo chế độ fallback hình học và phải ghi rõ **"not visually verified"**; KHÔNG tuyên bố PASS visual.
- Nếu lệnh `score` không tồn tại: gate này **BLOCKED** — ghi vào báo cáo bàn giao, tuyệt đối không báo PASS giả, và vẫn chạy đầy đủ các gate còn lại.
- Score PASS (kể cả 100) vẫn PHẢI chạy Gate 2d và Gate 3 — score không nhìn thấy lỗi thị giác.

## Gate 2d — Geometry (bắt buộc, tính được bằng DOM)

`get deck.pptx '/slide[N]' --depth 1 --json` cho từng slide, lấy x/y/width/height mọi element rồi kiểm:

- **Margin dưới ≥1.27cm**: element thấp nhất phải cách mép dưới slide ≥1.27cm (và các mép khác tương đương). Timeline/baseline đặt quá thấp = REJECT.
- **Không có gạch ngang dài**: duyệt mọi shape/line; nếu `width >= 25% slideWidth` và `height <= 0.15cm`, REJECT và xóa. Chỉ miễn trục chart, connector ngắn, hoặc `CitationRule` hợp lệ: có `CitationText`, nằm ở footer, dài 20–35% slide width. Tên khác không tạo ngoại lệ.
- **Typography hierarchy**: với deck không có brand scale riêng, dùng `36 → 22 → 18 → 14` cho title → eyebrow → lead/body → caption. Section/phase label phải ≥16pt. REJECT nếu title 40pt đi cùng label 10–12pt hoặc nếu cùng một vai trò đổi size giữa các slide.
- **Eyebrow/title spacing**: đo bounding box, không nhìn tọa độ anchor. Bắt buộc `title.y - (eyebrow.y + eyebrow.height) >= 10pt`; gap âm hoặc dưới 10pt = REJECT.
- **Không element bị cắt**: `y + height ≤ slideHeight − 1.27cm`, `x + width ≤ slideWidth − 1.27cm`; không element âm.
- **Không overlap ngoài chủ đích** (giao bounding box), alignment theo trục chung, gap đều.
- Deck động: kiểm thêm **animation dependency** theo mục 2 [dynamic-slides.md](dynamic-slides.md) — mọi connector có entrance không sớm hơn node đích; frame đầu không có element mồ côi.

## Gate 3 — Visual audit (BẮT BUỘC)

**Bước 1 — Screenshot từng slide:**

```
view deck.pptx screenshot --page 1     # rồi --page 2, ... đến hết deck
view deck.pptx screenshot --grid auto  # contact sheet tổng quan
```

**Bước 2 — Soi MỖI ảnh theo checklist, với tư thế adversarial** (giả định vấn đề tồn tại; không thấy gì = chưa nhìn kỹ). Mỗi lỗi ghi thành dòng `slide N: <vấn đề>`, sạch thì `PASS`:

1. **Text overflow / chữ bị cắt** ở mép shape hoặc mép slide — kiểm tra ĐẦU TIÊN, lỗi phổ biến nhất và luôn lộ với người dùng. Nếu text không vừa: giảm font (nhưng không dưới sàn design-system), tách slide, hoặc nới container — không bao giờ cắt nội dung.
2. **Overlap**: shape/chart/số trang trí khổng lồ đè lên nhau, trừ khi xếp lớp có chủ đích (nhãn trên hình).
3. **Box quá hẹp**: text vừa về kỹ thuật nhưng wrap thành nhiều dòng 1–2 từ.
3a. **Ngắt cụm nghĩa / dòng mồ côi**: title hoặc label tách tên riêng, thuật ngữ ghép hay cụm tiếng Anh; dòng cuối chỉ còn 1–2 từ hoặc ngắn dưới khoảng 35% dòng dài nhất → REJECT. Dùng non-breaking space hoặc line break theo nghĩa rồi render lại.
4. **Dark-on-dark / low contrast**: fill brightness <30% mà chữ/icon <80% brightness; chữ tối trên nền tối; icon tối trên nền tối thiếu vòng tròn tương phản.
4b. **Table integrity / header contrast**: duyệt từng bảng và từng header cell. Header fill tối/accent đậm mà bất kỳ paragraph/run nào không phải trắng hoặc brightness >80% → REJECT. Header tô màu nhưng trống, nhãn không nhìn thấy, ký tự lỗi, thiếu tên đối tượng hoặc số header không khớp số cột dữ liệu → REJECT. Không chấp nhận lý do “theme tự kế thừa”; phải đặt lại màu chữ trực tiếp trong cell rồi render lại.
4a. **Washed-out scientific diagram**: panel xám nhạt gần bằng nền, outline/connector quá mờ, node cốt lõi dùng màu muted hoặc các vai trò không phân biệt được → REJECT. Kiểm contrast chữ và khác biệt surface trong ảnh render.
5. **Ảnh sai quy cách** (xem [inputs-and-images.md](inputs-and-images.md)): ảnh méo, chữ đặt trần trên ảnh busy, screenshot/logo bị crop, ảnh trong suốt trôi nổi trên nền trắng.
6. **Connector thiếu đầu mũi tên** — flowchart thành đường kẻ vô hướng.
7. **Trang trí lệch pha nội dung**: element canh theo title 1 dòng nhưng title đã wrap 2 dòng.
8. **Footer/citation đâm vào nội dung** phía trên.
9. **Margin/gap hẹp**: element sát mép slide (<~1.27cm) hoặc card gần nhau (<~0.76cm).
10. **Gap không đều**: một bên trống trải, bên kia chật chội (hỏng nhịp layout).
11. **Lệch hàng**: card/icon không cùng baseline, width không đều giữa các element lặp lại.
12. **Thứ tự slide**: khớp mạch kể chuyện (cover đầu → divider trước section của nó → closing cuối).
13. **Card-row lặp lại**: ≥2 slide liên tiếp cùng bố cục card-row/card-grid → đọc như landing page HTML → REJECT, đổi pattern (flow, bất đối xứng, statement...).
14. **Khoảng trống vô nghĩa (excessive empty space)**: vùng trống lớn không phục vụ bố cục (nội dung dồn lên để mặc 1/3 dưới trống hoác, hoặc cột chữ lèo tèo giữa slide rộng). Khoảng trắng là cấu trúc — nhưng trống do thiếu nội dung/thiếu ý đồ là lỗi; sửa bằng layout hoặc thêm visual mang thông tin, không nhồi chữ.
15. **Nền không hợp ngữ cảnh / đơn điệu vô cớ**: không phạt all-dark, all-light hay colorful chỉ vì mode màu. REJECT khi nền, bố cục và nhịp đều lặp vô cớ; màu không mang vai trò; hoặc background strategy mâu thuẫn brand, khán giả, môi trường trình chiếu hay khả năng đọc (gate mục 7 [design-system.md](design-system.md)). Kiểm cả frame đầu của slide animated: không mũi tên/element mồ côi trước click đầu.
16. **Sparse-slide inflation**: body slide chỉ có heading/một câu/ba nhãn rời rạc mà không có visual hoặc ý đồ trình diễn rõ → REJECT và gộp. Kiểm tổng số slide với budget; khoảng trắng đẹp không cứu được một slide không đáng tồn tại.
17. **Motion sai mục đích hoặc bỏ sót candidate**: animation lặp cùng một fade trên mọi slide, quá nhiều click, loop trang trí hoặc transition lòe loẹt → REJECT. Architecture/process/pipeline/dependency từ 3 bước trở lên để tĩnh mà không có lý do cụ thể hoặc yêu cầu static/handout → REJECT. Motion phải khớp goal trong build plan và toàn deck tối đa hai motion grammars.
18. **Citation integrity và khả năng truy nguồn**: claim có số liệu/ngày/benchmark/quote/so sánh/causal claim mà không có marker mũ + footer → REJECT. Inline `[1]` cùng baseline, marker/footer không khớp, citation không hỗ trợ claim, footer quá 2 dòng, chữ <12pt, rule full-width hoặc slide common knowledge bị gắn nguồn cho có → REJECT. Footer chỉ ghi tên tổ chức/trang chung chung mà thiếu tên tài liệu và locator (`domain/path`, DOI hoặc arXiv ID) → REJECT. Với nguồn có URL, kiểm tra hyperlink của `CitationText`; nếu công cụ không hỗ trợ thì locator nhìn thấy phải đủ để gõ/tìm và báo cáo QA phải ghi rõ `hyperlink chưa được xác minh`, không được tuyên bố PASS khả năng bấm link.
19. **Sai register / văn phong khoa học yếu**: deck khoa học/kỹ thuật dùng khẩu hiệu, văn hoa, tính từ cường điệu không có bằng chứng, causal language vượt thiết kế nghiên cứu, hoặc trộn nhận xét reviewer với kết luận paper → REJECT. Kiểm nhãn “Nhận xét của người review/Diễn giải/Suy luận” và thuật ngữ ở lần xuất hiện đầu.

**Bước 3 — Spot-check contrast trên nền tối** (issues tự động không thấy hết): với mọi fill brightness <30%, xác nhận từng run chữ, card body, chart series, icon và **từng cell của table header** là `FFFFFF` hoặc brightness >80% — mid-gray đọc được trên laptop nhưng biến mất trên máy chiếu. Với mọi bảng, đọc thành tiếng hàng header từ ảnh render; không đọc được đủ tên cột/hàng thì REJECT dù DOM có text.

**Bước 4 — Animation runtime check** (deck động, xem [dynamic-slides.md](dynamic-slides.md)): `query deck.pptx animation` xác nhận cấu trúc; screenshot KHÔNG thấy animation — nhắc người dùng mở trong PowerPoint desktop để thấy hiệu ứng thật.

### Fallback khi model không xem được ảnh

Nói rõ với người dùng: "tôi không xem được screenshot" — và:
- Siết chặt kiểm tra hình học thay thế: `get '/slide[N]' --depth 1 --json` lấy x/y/width/height mọi element, tính `x+w ≤ slideWidth`, `y+h ≤ slideHeight`, phát hiện overlap bằng giao bounding box, kiểm tra alignment theo trục chung.
- Đánh dấu các mục DOM không chứng minh được (dark-on-dark tinh tế, overlap mảnh, đầu mũi tên, độ đều gap) là **"not visually verified"** thay vì PASS, và nhờ người dùng soi screenshot.
- Nếu có thể spawn subagent/session khác có vision → giao việc soi cho nó (mục reviewer dưới).

### Fresh-eyes reviewer

Agent vừa dựng deck luôn thiên vị "nhìn ổn rồi". Nếu harness cho phép, giao screenshot + checklist này cho một **subagent/session độc lập** soi với tư thế adversarial — cặp mắt thứ hai phê phán hơn. Không có subagent thì tự soi, nhưng phải soi ảnh với tâm thế của người chưa từng nhìn code.

### Fix-verify — tối đa 3 vòng

Sửa → chạy lại Gate 3 → lặp đến khi không còn lỗi mới (một lỗi sửa xong thường lộ lỗi khác). **Sau 3 vòng không converge thì DỪNG** — khả năng cao là seesaw, nguyên nhân cấp template, hoặc hiểu sai yêu cầu. Báo cáo: `slide N: <vấn đề> — đã thử: <các cách sửa> — nghi ngờ nguyên nhân: <template | xung đột thiết kế | yêu cầu mơ hồ>` và để người dùng quyết định.

---

## Bàn giao

1. `save deck.pptx` — flush toàn bộ thay đổi ra đĩa (bắt buộc; dùng `close` nếu muốn giải phóng file luôn). Đây là bước cuối của gate, không tùy chọn; luôn an toàn, không bao giờ lỗi hay mất việc.
2. Báo người dùng: **đường dẫn file**, số slide, tóm tắt cấu trúc deck, kết quả từng gate (kể cả `officecli score` nếu đã chạy: overall_score và các code còn tồn tại), những điểm cần lưu ý (mục "not visually verified", image placeholder chờ asset, animation cần xem trong PowerPoint desktop...).
