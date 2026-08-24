# Slide sinh động — reveal, focus/dim, morph, loop

Đọc file này ở **Bước 5** cho những slide có motion plan. Deck không động mặc định; mỗi slide phải chứng minh motion giúp người xem hiểu tốt hơn static.

**Triết lý**: một ý cho mỗi click. Không dump toàn bộ nội dung lên slide ngay — người xem sẽ đọc trước khi bạn nói và mất tập trung. Dẫn mắt người xem: hiện dần theo nhịp trình bày, nhấn mạnh cái đang nói, làm mờ cái chưa nói tới.

---

## 0. Ba sàn bắt buộc (đúng với mọi animation)

1. **Purposeful** — mỗi animation phải reveal hoặc emphasize (bullet hiện dần, chart build từng nhóm). Không animation trang trí thuần túy; không giúp hiểu hơn thì cắt.
2. **Degrades gracefully** — animation pptx chạy không nhất quán giữa các viewer (PowerPoint / Keynote / Google Slides / web / mobile; WPS và bản web có thể không chạy animation). Vì vậy **mọi slide phải đọc đúng khi tắt hết animation** — không bao giờ giấu nội dung quan trọng sau một reveal.
3. **Verify live** — animation là runtime-only; screenshot và `view html` KHÔNG thấy được. Kiểm tra bằng `query animation` (cấu trúc) + mở trong viewer thật trước khi bàn giao. Nếu user báo "không thấy animation", hỏi họ đang mở bằng viewer nào trước khi nghi ngờ file.

**Taste steer**: `fade` / `appear` / `wipe` / một `zoom` với duration ~300–700ms hợp hầu hết deck. `bounce` / `swivel` / `spin` / fly từ mép / choreography nhiều object thường đọc là nghiệp dư — chỉ dùng khi brand cố tình playful.

**Motion decision trước khi dựng:** ghi `goal`, `clicks`, `reason static chưa đủ`. Reveal trình tự/dependency/data build/focus là lý do hợp lệ; “cho sinh động”, “deck mặc định động” hoặc “đủ animation” không hợp lệ. Mặc định 0–2 click/body slide, tối đa 3 cho process/decision tree/data build. Toàn deck dùng tối đa 2 motion grammars.

**Candidate bắt buộc phải đánh giá và thường phải animate**: architecture, process, pipeline, dependency graph, state transition, causal chain, progressive comparison hoặc chart build có từ 3 bước/nhóm trở lên. Nếu request không yêu cầu static/handout, để toàn bộ candidate tĩnh mà không có lý do cụ thể trong build plan là REJECT. Với architecture, reveal theo hướng đọc và quan hệ phụ thuộc; connector xuất hiện cùng hoặc sau node đích.

---

## 1. Reveal từng phần (progressive disclosure)

Mỗi shape/chart gắn element con `animation`. Pattern chuẩn: item đầu nhóm `trigger=onClick`, item tiếp theo `withPrevious` (hiện cùng lúc) hoặc `afterPrevious` (nối tiếp không cần click):

```
add deck.pptx '/slide[2]/shape[@id=10]' --type animation --prop effect=fade --prop class=entrance --prop trigger=onClick --prop duration=400
add deck.pptx '/slide[2]/shape[@id=11]' --type animation --prop effect=fade --prop class=entrance --prop trigger=onClick --prop duration=400
add deck.pptx '/slide[2]/shape[@id=12]' --type animation --prop effect=wipe --prop class=entrance --prop trigger=withPrevious --prop direction=left --prop duration=400
```

- Effect entrance phổ biến: `appear`, `fade`, `wipe`, `fly`, `zoom`, `box`. `direction` (left/right/up/down/in/out) **chỉ nhận lúc add**.
- Muốn reveal từng bullet: tách mỗi bullet thành shape riêng (hoặc accept reveal cả khối shape cho đơn giản).
- Chart hiện dần dữ liệu: `chartBuild=byCategory` (từng nhóm) hoặc `bySeries` (từng chuỗi):

```
add deck.pptx '/slide[3]/chart[1]' --type animation --prop effect=wipe --prop class=entrance --prop trigger=onClick --prop chartBuild=byCategory
```

- Shorthand: `set <shape> --prop animation=fade` tạo entrance cơ bản; dùng element `animation` khi cần trigger/delay/repeat chính xác.

## 2. Animation dependency — connector và element liên kết (GATE BẮT BUỘC)

Bug phổ biến phá nát frame đầu: node hiện dần nhưng đường nối (connector) luôn hiện sẵn → **frame đầu chỉ còn mũi tên trôi nổi, không có node**. Quy tắc:

1. **Connector không bao giờ được visible trước node nguồn/đích của nó.** Slide có node mang entrance animation thì mọi connector nối giữa các node đó cũng PHẢI có entrance animation.
2. **Connector xuất hiện CÙNG hoặc SAU node đích**: gắn entrance của connector vào cùng click-group với node đích (`withPrevious` trong nhóm của node đích), hoặc nhóm đến sau.
3. **Frame đầu phải sạch**: trước click đầu tiên, vùng nội dung không có element "mồ côi" (mũi tên/đường/nhãn không có host). Nguyên tắc chung: element nào chỉ vào / nối vào / chú thích cho element khác thì không được xuất hiện trước element đó.
4. Trục chart/grid có nghĩa được phép luôn visible. Timeline baseline dài vẫn bị cấm theo [RULE.md](RULE.md); dùng milestone độc lập hoặc connector ngắn giữa các mốc.
5. **"Có animation" KHÔNG đủ để PASS**: QA phải kiểm **thứ tự xuất hiện** và **trạng thái frame đầu**, không chỉ đếm số animation.

Cách verify:

```
query deck.pptx connector          # mọi connector
query deck.pptx animation          # mọi animation — mỗi connector phải có entrance
```

**GIỚI HẠN TOOL (đã kiểm chứng): OfficeCLI KHÔNG chấp nhận animation trên element `connector`** — chỉ shape/chart nhận animation. Vì vậy trên slide có reveal, **KHÔNG dùng `connector` cho mũi tên cần xuất hiện theo node**; thay bằng **shape `geometry=line`** kèm `tailEnd=triangle` (hoặc `headEnd` nếu mũi tên chỉ về phía điểm đầu shape) — shape line animate được và vẽ đúng như connector:

```
add deck.pptx '/slide[3]' --type shape --prop name=C12 --prop geometry=line \
  --prop x=21.82cm --prop y=12.6cm --prop width=0.8cm --prop height=0cm \
  --prop line=94A3B8:1.5 --prop tailEnd=triangle
add deck.pptx '/slide[3]/shape[@name=C12]' --type animation --prop effect=fade --prop class=entrance --prop trigger=onClick --prop duration=400
```

Quy tắc tọa độ: `x,y` = điểm đầu, `width/height` = delta tới điểm cuối (đường dọc: width=0; đường ngang: height=0; `tailEnd` ở điểm cuối, `headEnd` ở điểm đầu). Connector thật (không animation) chỉ dùng ở slide TĨNH.

Verify dependency: với mỗi mũi tên (shape line), xác định node nguồn/đích và click-group của chúng; group của mũi tên phải ≥ group của node đích. Mũi tên không có animation trong khi node hai đầu có entrance → REJECT.

## 3. Focus/dim — nói đến cái nào, các cái kia mờ đi

### Cách A — emphasis animation trên 1 slide

Deck gọn, hợp khi ≤4 object và trình tự focus đơn giản:

```
add deck.pptx '/slide[4]/shape[@id=A]' --type animation --prop effect=pulse --prop class=emphasis --prop trigger=onClick
add deck.pptx '/slide[4]/shape[@id=B]' --type animation --prop effect=darken --prop class=emphasis --prop trigger=withPrevious
add deck.pptx '/slide[4]/shape[@id=C]' --type animation --prop effect=desaturate --prop class=emphasis --prop trigger=withPrevious
```

Các hiệu ứng emphasis đã được kiểm chứng: `darken`, `lighten`, `desaturate`, `fillColor`, `pulse`, `grow`, `bold`, `colorPulse`, `teeter`, `growShrink`, `transparency`.

### Cách B — state slides + morph

Ổn định, dễ QA, hợp khi nhiều object / nhiều trạng thái / cần chính xác tuyệt đối:

1. Dựng slide "state 0" với toàn bộ object.
2. Nhân bản: `add deck.pptx / --from '/slide[N]'` (clone giữ nguyên nội dung + tên).
3. Trên slide mới: làm mờ object không được nói tới — `opacity=0.25` với shape CÓ fill hoặc picture (đã kiểm chứng: opacity chuyển thành `fill=accent1+alpha25`); text không fill thì đổi `color` sang xám nhạt. Muốn nhấn mạnh hơn: phóng to nhẹ object focus (đổi x/y/width/height) để morph có chuyển động.
4. `set deck.pptx '/slide[M]' --prop transition=morph`.
5. Verify: `get /slide[M]` — tên shape được auto-prefix `!!` nghĩa là cơ chế khớp morph đã kích hoạt (đã kiểm chứng); nếu output có `matchedShapes` thì phải > 0.

**Quy tắc chọn**: một bước chuyển focus đơn giản → Cách A; chuỗi nhiều trạng thái, infographic, sơ đồ phức tạp → Cách B. Không trộn hai cách trên cùng một slide.

## 4. Transition giữa các slide

```
set deck.pptx /slide[2] --prop transition=fade
set deck.pptx /slide[3] --prop transition=morph
set deck.pptx /slide[4] --prop transition=push-left-500
```

- Cú pháp `TYPE[-DIR][-SPEED|DUR_MS]` (`push-right-1500`, `fade-slow`).
- Mặc định là `fade` hoặc không transition; `morph` chỉ khi có chủ đích (state slides). Tránh hiệu ứng lòe loẹt (vortex, origami, airplane...) trừ khi ngữ cảnh cho phép.
- `advanceClick=true` mặc định; `advanceTime=5000` chỉ cho deck kiosk tự chạy.

## 5. Loop — điểm nhấn sống động

Loop là opt-in cho kiosk/playful/ambient, không phải cách mặc định để slide "thở":

```
add deck.pptx '/slide[1]/shape[@id=7]' --type animation --prop effect=pulse --prop class=emphasis --prop trigger=withPrevious --prop duration=2500 --prop repeat=indefinite
```

Quy tắc: user/ngữ cảnh phải yêu cầu rõ; ghi lý do trong motion plan. Nếu được phép, hiệu ứng nhẹ, duration 2–4 giây, tối đa 1 loop/slide, không loop trên chữ chính. Không có lý do → REJECT và xóa.

## 6. Quy tắc tiết chế chung

- 0–2 click/body slide; tối đa 3 cho process/data build. Số object có thể lớn hơn khi nhiều object dùng `withPrevious`, nhưng không biến mỗi object thành một click.
- Duration thống nhất toàn deck (300–700ms cho entrance/emphasis).
- Nhất quán: cùng loại nội dung thì cùng hiệu ứng.
- Không dùng `class=motion` (motion path) nếu không có mục đích kể chuyện rõ ràng. Cú pháp đúng là `--prop class=motion --prop path=line` — KHÔNG tồn tại `--prop type=motionPath`.
- Bài test cuối: tắt hết animation mà slide vẫn rõ ràng, dễ đọc → mới đạt.
- **Deck tĩnh theo yêu cầu** (bản in/handout): bỏ toàn bộ animation/transition; Cách B vẫn dùng được vì mỗi state là một slide thật.

## 7. QA animation

Screenshot chỉ chụp trạng thái tĩnh. Bắt buộc:

```
query deck.pptx animation                          # liệt kê mọi animation
get deck.pptx '/slide[2]/shape[@id=10]/animation[1]'   # chi tiết trigger/effect
```

Kiểm tra: đúng `trigger` (onClick đầu nhóm, withPrevious sau), đúng `class`, thứ tự hợp reveal plan, không animation thừa, **và mọi connector đều có entrance không sớm hơn node đích của nó (mục 2)**. Sau đó nhắc người dùng mở file trong **PowerPoint desktop** và bấm F5 để thấy hiệu ứng thật — báo rõ rằng viewer khác có thể không chạy animation (sàn #2). Kiểm tra cả **frame đầu** (trước click đầu): không mũi tên/element mồ côi.
