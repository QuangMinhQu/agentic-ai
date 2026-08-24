# RULE.md — Quy ước bắt buộc

Mọi deck dựng bằng skill này phải tuân theo [RULE.md](RULE.md). Khi [design-system.md](design-system.md) và file này khác nhau, **RULE.md thắng**. QA phải đối chiếu file này trước khi bàn giao.

---

## 0. Chuẩn hóa mọi yêu cầu vào `inputs/`

- Prompt người dùng nhập trực tiếp **không được dùng làm brief ngầm xuyên suốt quá trình dựng**. Trước khi research, outline hoặc tạo PPTX, agent phải chuẩn hóa yêu cầu thành `inputs/<ten-deck>-request.md`.
- Nếu người dùng đưa file, không sửa hoặc sao chép nội dung file gốc. Tạo file request Markdown liên kết tới đúng các file được chỉ định bằng link tương đối có thể Ctrl+click.
- File request phải gồm: prompt gốc, mục tiêu, khán giả, ngôn ngữ, định dạng trình bày, yêu cầu nội dung, yêu cầu research/citation, animation, brand/template, file nguồn, giới hạn đã xác nhận, giả định được phép và đường dẫn output dự kiến.
- Chỉ hỏi lại khi thông tin thiếu hoặc mâu thuẫn có thể làm thay đổi đáng kể nội dung hay hình thức deck, ví dụ: không rõ mục tiêu/khán giả, không biết chọn file nào, thiếu tài liệu bắt buộc, yêu cầu brand xung đột, hoặc không rõ có được research hay không. Hỏi ngắn gọn, tối đa ba câu quan trọng trong một lượt, rồi **chờ người dùng xác nhận**.
- Không hỏi lại các lựa chọn agent có thể quyết định an toàn theo skill, như số slide khi user không nêu, layout cụ thể hoặc slide nào để tĩnh. Ghi các quyết định đó thành giả định trong file request.
- Khi đã đủ thông tin, tạo hoặc cập nhật file request ở trạng thái **BẢN NHÁP CHỜ DUYỆT**. Nội dung user xác nhận mới nhất thắng nội dung cũ; không giữ hai chỉ dẫn mâu thuẫn.
- Sau khi tạo bản nháp, agent phải gửi cho người dùng link Ctrl+click tới file request, tóm tắt các giả định quan trọng và hỏi rõ: **“Bạn xác nhận nội dung file request này đã đúng để agent bắt đầu dựng deck chưa?”**
- Cổng duyệt này là bắt buộc kể cả prompt ban đầu đã đầy đủ. Im lặng, chuyển sang chủ đề khác hoặc chỉ xem file không được coi là đồng ý; cần câu trả lời chấp thuận rõ như “OK”, “đúng rồi”, “duyệt” hoặc nội dung tương đương.
- Nếu người dùng yêu cầu sửa, cập nhật chính file request, gửi lại link và xin duyệt lại. Không tạo nhiều bản request cạnh tranh cho cùng một deck.
- Chỉ sau khi được duyệt mới đổi trạng thái trong file thành **ĐÃ DUYỆT**. Từ thời điểm đó, mọi bước tạo PowerPoint chỉ được lấy chỉ đạo từ file request và các file nó liên kết trong `inputs/`. Research bên ngoài chỉ được thực hiện khi file request cho phép; kết quả research ghi vào source log của build plan.
- Nếu chưa có file request **ĐÃ DUYỆT**, trạng thái là **BLOCKED**: không research, không outline, không tạo slide và không tự đoán để tiếp tục.
- Ngoại lệ duy nhất: bộ kiểm tra hồi quy tự động có thể cung cấp sẵn một file request ghi rõ `ĐÃ DUYỆT BỞI TEST HARNESS`. Agent được coi đây là phê duyệt mô phỏng của fixture; ngoại lệ này không áp dụng cho deck thật của người dùng.

### Văn phong của mọi tài liệu Markdown do agent tạo

- Áp dụng cho file request, build plan, source log, báo cáo QA, summary và mọi `.md` do agent sinh ra. Viết bằng tiếng Việt chuyên nghiệp, trung tính, mạch lạc và phù hợp lĩnh vực; deck khoa học/kỹ thuật phải tuân thêm chuẩn giọng văn ở mục 5.
- Không bê giọng hội thoại vào tài liệu. Ngoại trừ phần `Prompt gốc` phải giữ nguyên lời người dùng, phần còn lại không dùng cách xưng hô, tiếng lóng hoặc nhãn vai trò như “user”, “agent bảo”, “tôi đã check”.
- Tránh thuật ngữ vận hành máy móc trong tài liệu dành cho người đọc như **“nguồn sự thật”**, **“AI-gen”**, **“hard cap”**, **“pass gate”**, **“đã verify”**. Dùng cách diễn đạt tự nhiên và chính xác hơn: **“tài liệu gốc dùng để đối chiếu”**, **“tài liệu tham khảo thứ cấp”**, **“nội dung do mô hình tạo”**, **“giới hạn đã duyệt”**, **“đã kiểm tra đối chiếu”**.
- Không dùng emoji, lời dẫn kiểu chat, câu cảm thán, lời tự khen hoặc câu báo tiến độ trong nội dung tài liệu. Tiêu đề và bullet phải mang thông tin, không dùng nhãn chung chung như “Các điểm chính” nếu có thể đặt tên cụ thể hơn.
- Không tuyên bố “đã đọc toàn văn”, “đã kiểm chứng”, “số liệu đã khớp” nếu không có dấu vết kiểm tra trong source log hoặc build plan. Khi chưa kiểm tra hết, viết rõ nghĩa vụ: “mọi số liệu phải được đối chiếu với PDF trước khi sử dụng”.
- Tách đúng chức năng tài liệu:
  - file request ghi yêu cầu, phạm vi, nguồn được phép, giọng văn, ràng buộc và đầu ra đã thống nhất;
  - build plan ghi outline chi tiết, ánh xạ slide, citation ID, motion và quyết định thiết kế;
  - báo cáo QA chỉ ghi kiểm tra, kết quả, lỗi và trạng thái.
  Không nhét toàn bộ nội dung phân tích hoặc outline cấp slide vào request nếu người dùng chưa yêu cầu duyệt chi tiết đó.
- Dùng thuật ngữ khoa học nhất quán. Định nghĩa viết tắt ở lần đầu; sau đó mới dùng dạng rút gọn. Giữ tên paper, framework, metric và thuật toán bằng tiếng Anh khi đó là tên chính thức.

Mẫu tối thiểu:

```markdown
# Yêu cầu tạo deck

Trạng thái: BẢN NHÁP CHỜ DUYỆT

## Prompt gốc
...

## Thông tin đã xác nhận
- Mục tiêu:
- Khán giả:
- Ngôn ngữ:
- Giọng văn:
- Research và citation:
- Animation:
- Brand/template:

## File đầu vào
- Thêm link Markdown tương đối tới từng file thật trong inputs/.

## Giả định được phép
- ...

## Đầu ra
- ../output/ten-deck.pptx
```

## 1. Font chữ — sàn kích thước

Set kích thước tường minh trên mọi text; không dựa default của theme.

| Vai trò | Tối thiểu | Mặc định | Ghi chú |
|---------|-----------|----------|---------|
| Cover title | 40pt bold | 42–44pt | |
| Tiêu đề slide | **34pt bold** | **36pt** | Không mặc định 40pt; chỉ tăng khi title rất ngắn và cần hero treatment |
| Eyebrow / label đề mục | **20pt bold** | **22pt** | `cap=all`, tracking vừa phải; không để trông như metadata |
| Section label trong nội dung | **16pt bold** | 16–18pt | Ví dụ OFFLINE/ONLINE, phase, lane; cấm 10–12pt |
| Subtitle / lead | **18pt** | 18–22pt | Là tầng nội dung hỗ trợ, không phải caption |
| Body text | **18pt** | 18–20pt | Câu đầy đủ không bao giờ <18pt |
| Caption / nhãn nhỏ | **14pt** | 14pt | 12pt chỉ cho axis label của chart và số trang |
| Citation footnote | **12pt** | 12–13pt | Tối đa 2 dòng, tương phản rõ; không dùng làm body text |

Quy tắc phân cấp:

- Tiêu đề thường khoảng 1.6–2× body. Eyebrow phải đủ lực để tạo tầng điều hướng: mặc định 22pt so với title 36pt; không dùng tracking rộng để bù cỡ chữ quá nhỏ.
- Tối đa 2 họ font mỗi deck; font thứ ba chỉ cho số lớn/cover nếu cặp chính giữ nguyên.
- Cùng một vai trò thì cùng kích thước trên mọi slide: eyebrow 22pt, title nội dung 36pt, section label 16–18pt theo một giá trị đã chọn.
- Không nhảy từ title 40pt xuống section label 11pt. Thang mặc định là `36 → 22 → 18 → 14`.
- **Gap eyebrow → title phải đo theo bounding box, tối thiểu 10pt**: `title.y >= eyebrow.y + eyebrow.height + 10pt`. Không căn bằng baseline hoặc tọa độ cũ sau khi đổi font; bounding box chạm/chồng nhau là REJECT.
- **Không ngắt cụm nghĩa**: tên riêng, thuật ngữ ghép và cụm tiếng Anh như `agent harness`, `multi-agent system`, `OpenCode server` phải nằm cùng dòng khi có thể. Dùng non-breaking space hoặc ngắt dòng thủ công trước toàn bộ cụm; không để một từ/cụm ngắn lọt thỏm ở dòng cuối.
- **Chống widow/orphan trong title**: dòng cuối không được chỉ có 1–2 từ hoặc ngắn dưới khoảng 35% chiều rộng dòng dài nhất. Sửa theo thứ tự: viết gọn → nới text box → đặt line break theo nghĩa → điều chỉnh nhẹ font nhưng không dưới sàn. QA phải kiểm trên ảnh render, không chỉ nhìn text box.

## 2. Màu sắc

- **Token theo vai trò**: `ink` (chữ chính), `accent` (nhấn/CTA), `surface` (nền panel), `muted` (caption), `faint` (đường kẻ), `accentSoft` (fill highlight). Đừng chọn màu "cho đẹp" ngoài hệ token.
- **Dominance**: 1 màu chiếm 60–70% thị giác, 1 accent sắc; body không dùng quá 4 màu.
- **Nền không có chế độ mặc định**: chọn nền sáng, tối, màu đặc, gradient, ảnh, all-light, all-dark hoặc phối theo section/slide dựa trên nội dung, brand, khán giả, không gian trình chiếu và nhịp kể chuyện. Màu mè được phép khi có hệ token, có chủ đích và vẫn đọc rõ.
- Build plan phải ghi `background strategy` và lý do ngắn cho **mọi** lựa chọn nền. Không được lấy bất kỳ mode màu nào làm fallback vô thức.
- Có thể đổi nền giữa các slide để mã hóa section, trạng thái, mức độ quan trọng hoặc tạo nhịp. Giữ palette và motif liên kết toàn deck; tránh đổi màu ngẫu nhiên chỉ để đạt variety.
- **Tương phản (sàn cứng)**: fill brightness <30% thì mọi chữ/icon trên đó phải `FFFFFF` hoặc brightness >80%; không đặt chữ đọc được lên nền accent rực; chữ trên nền sáng dùng `ink`, caption dùng `muted`.
- **Bảng không được thừa kế màu chữ mù quáng từ theme**: với từng ô header có fill tối hoặc accent đậm, đặt màu chữ **trắng `FFFFFF` một cách tường minh cho mọi paragraph/run** và dùng bold. Không chỉ đặt màu ở shape/table cha rồi giả định cell sẽ kế thừa. Header fill sáng thì dùng `ink` và vẫn phải đạt contrast tối thiểu.
- **Header bảng phải có nghĩa và không được trống**: mọi cột/hàng cần nhận diện phải có nhãn nhìn thấy; hàng header tô màu nhưng trống chữ, chữ trùng màu nền, chữ chỉ còn ký tự lỗi hoặc số header không khớp số cột dữ liệu đều là lỗi bàn giao.
- **Tương phản khoa học cho sơ đồ**: node, lane hoặc nhóm có vai trò khác nhau phải phân biệt bằng độ sáng, chroma, outline hoặc pattern đủ rõ. Không dùng panel xám rất nhạt trên nền gần trắng kèm viền mảnh khiến cấu trúc bị “rửa mờ”. Thành phần cốt lõi không dùng `muted`; connector và label phải đọc được khi trình chiếu.
- Với chữ thường, hướng tới contrast tối thiểu 4.5:1; chữ lớn tối thiểu 3:1. Hai surface kề nhau phải có khác biệt thị giác rõ hoặc outline đủ tương phản; không dựa vào chênh lệch màu rất nhỏ.
- Màu accent của text (số thứ tự, eyebrow) phải là bản **sáng hơn** của accent khi nằm trên nền tối (ví dụ `BAE6FD` thay `2563EB` trên panel đậm).

## 3. Đường gạch trang trí và dấu câu

### 3.1. Shape đường gạch — cấm theo hình học

- **Cấm đường/thanh ngang dài dùng để trang trí**, gồm underline dưới title, divider ngang, baseline chạy xuyên slide và thanh mảnh để lấp khoảng trắng.
- Một shape được xem là gạch ngang dài khi `width >= 25% slideWidth` và `height <= 0.15cm` (hoặc là line ngang có độ dài tương đương). Gặp mẫu này trong QA → **REJECT và xóa**, không chỉ đổi màu hay làm mờ.
- Không được lách rule bằng cách gọi đường dài là `BaseLine`, `Divider`, `Rule`, `AccentLine`, timeline hoặc motif. Timeline dùng các milestone độc lập, khoảng trắng hoặc connector ngắn giữa hai mốc; không vẽ một baseline dài xuyên slide.
- Ngoại lệ: trục dữ liệu thật của chart, connector ngắn có nghĩa, và **CitationRule** theo mục 5. CitationRule không phải trang trí: chỉ tồn tại khi có footnote nguồn, nằm ngay trên citation footer và dài 20–35% slide width; không chạy full-width.
- Khi user nói “bỏ gạch ngang dài”, hiểu là **shape/line nhìn thấy trên slide**, không phải ký tự dash trong câu.

### 3.2. Dấu câu trong text

- **Không dùng em-dash `—`, en-dash `–`, `--` hoặc `---` trong text hiển thị trên slide.** Dash dễ bị wrap thành một gạch cô độc ở đầu/cuối dòng và tạo cảm giác máy viết.
- Viết lại bằng dấu chấm, dấu phẩy, dấu hai chấm hoặc tách thành hai câu. Hyphen đơn `-` chỉ được giữ bên trong thuật ngữ/tên riêng bắt buộc như `Retrieval-Augmented`.
- Không giả lập đường trang trí bằng chuỗi ký tự `___`, `===` hoặc nhiều dash liên tiếp.
- Dấu chấm giữa `·` chỉ cho liệt kê ngắn song song (≤3 cụm, mỗi cụm ≤4 từ).
- `---` trong source markdown (frontmatter/separator) là cú pháp file, không bao giờ đưa vào text slide.

**Check tự động**: harness quét `—|–|--|---` trong `view text` (check 3); trúng là FAIL.

## 4. Kích thước khối & margin

- Margin mọi mép **≥1.27cm**, đặc biệt margin dưới (timeline/baseline không bám đáy slide).
- Chọn MỘT giá trị gap duy nhất cho cả deck (0.76cm hoặc 1.27cm).
- Text phải nằm gọn trong shape: chiều cao shape tối thiểu ≈ font_pt × 0.05cm; tràn thì nới container hoặc tách slide, **không giảm font**.

## 5. Research và nguồn nội dung

- Khi user chỉ đưa **một chủ đề/vấn đề** mà không cung cấp nguồn, phải research trước khi viết outline. Không dựng deck bằng kiến thức nhớ lại rồi mới tìm nguồn hợp thức hóa.
- Mặc định dùng **3–5 nguồn có thẩm quyền**, trong đó ít nhất 2 nguồn sơ cấp khi có thể (tài liệu chính thức, paper gốc, dữ liệu/công bố của tổ chức). Nội dung có thể thay đổi theo thời gian phải kiểm tra nguồn hiện hành.
- Nếu user cung cấp file, coi file là nguồn chính nhưng vẫn research phần còn thiếu, trừ khi user nói rõ “chỉ dùng tài liệu tôi cung cấp” hoặc “không dùng web”.
- Ghi source log trong build plan: tên nguồn, URL/file, ngày truy cập và claim/slide được hỗ trợ.
- Không bịa số, case study hay attribution. Không có web/tool research thì báo **BLOCKED** và xin nguồn, hoặc chỉ làm conceptual deck với assumptions được ghi rõ; không giả vờ đã research.
- Với prompt “trình bày vấn đề X”, dùng mạch answer-first: **vấn đề/câu trả lời chính → cơ chế/nguyên nhân → bằng chứng/lựa chọn → trade-off/rủi ro → khuyến nghị/bước tiếp theo**. Chỉ giữ các phần thực sự có nội dung; không tạo slide cho đủ khuôn.

### Giọng văn theo loại deck

- File request phải ghi rõ `Giọng văn`. Nếu user không nêu, suy ra từ mục đích và khán giả rồi đưa vào bản nháp để duyệt; không áp một giọng văn duy nhất cho mọi deck.
- Với deck khoa học, review paper, nghiên cứu hoặc kỹ thuật: dùng giọng **chính xác, trung tính, tiết chế, có thể kiểm chứng**. Ưu tiên thuật ngữ đúng, câu trực tiếp và động từ mô tả quan sát/thực nghiệm; không dùng văn hoa, khẩu hiệu, giật tít, ẩn dụ cảm tính hoặc tính từ cường điệu như “đột phá”, “cách mạng”, “vượt trội”, “phi thường” nếu nguồn không chứng minh.
- Phân biệt bằng ngôn ngữ rõ ràng: `paper báo cáo/chứng minh/quan sát` chỉ khi thiết kế nghiên cứu hỗ trợ; `kết quả cho thấy/liên hệ với/gợi ý` khi bằng chứng chỉ mang tính quan sát. Không biến correlation thành causation và không nâng nhận xét reviewer thành kết luận của paper.
- Nhận xét do agent/reviewer suy ra phải gắn nhãn như **“Nhận xét của người review”**, **“Diễn giải”** hoặc **“Suy luận từ kết quả”**; không trộn với nội dung tác giả công bố.
- Định nghĩa acronym/thuật ngữ ở lần xuất hiện đầu; giữ thuật ngữ tiếng Anh khi bản dịch làm mất nghĩa, nhưng giải thích ngắn bằng tiếng Việt. Không lạm dụng jargon để tạo cảm giác học thuật.
- Tiêu đề vẫn phải answer-first nhưng không được viết kiểu quảng cáo. Dùng tiêu đề nêu phát hiện, câu hỏi nghiên cứu, phương pháp, kết quả hoặc giới hạn cụ thể.
- Deck marketing, keynote, brand storytelling hoặc nội dung sáng tạo được phép có giọng giàu cảm xúc hơn nếu file request yêu cầu; vẫn cấm claim không có bằng chứng và sáo ngữ không mang thông tin.

### Citation hiển thị theo từng slide

- Mọi claim **có tính kiểm chứng** phải cite ngay trên slide chứa claim: số liệu/phần trăm, ngày, benchmark, ranking, so sánh, quan hệ nhân quả, dự báo, direct quote, framework có tác giả, thông tin hiện hành và factual claim không hiển nhiên.
- Common knowledge, câu chuyển ý, agenda, tiêu đề thuần mô tả, nhận định/khuyến nghị do người trình bày tự đưa ra không cần cite. Định nghĩa kỹ thuật chỉ miễn khi thật sự phổ quát và được paraphrase; sao chép/định nghĩa theo một tổ chức vẫn phải cite.
- Cover chỉ có citation khi cover chứa số liệu, quote hoặc factual promise cần proof. Cover chỉ có tên chủ đề/subtitle định hướng thì không thêm footnote cho có.
- Citation footer đặt ở đáy slide, bên dưới một `CitationRule` mảnh, canh trái theo content margin. Rule dài **20–35% slide width**, không full-width; chỉ một rule/slide và chỉ khi có citation.
- Citation text 12–13pt, tối đa 2 dòng và phải giúp người xem **tìm lại được nguồn mà không cần mở speaker notes**. Dùng một trong các dạng: `[1] Tác giả/Tổ chức, Tên tài liệu, năm, DOI/arXiv ID`; hoặc `[1] Tổ chức, Tên trang, domain/path, ngày truy cập`. Không chỉ ghi tên tổ chức hoặc tên trang chung chung.
- Nếu nguồn có URL, gắn hyperlink trực tiếp vào toàn bộ dòng `CitationText` hoặc ít nhất phần tên tài liệu/domain. URL dài, query string và tham số theo dõi không hiển thị trên slide; lưu URL đầy đủ trong hyperlink và speaker notes. Nếu công cụ dựng không thể tạo hyperlink, phải hiển thị một locator có thể gõ/tìm được như `opencode.ai/docs/server`, DOI hoặc arXiv ID và ghi hạn chế này trong báo cáo QA; không được ghi “clickable” khi chưa kiểm tra.
- Speaker notes chứa citation đầy đủ theo một kiểu nhất quán: tác giả/tổ chức, tiêu đề, phiên bản hoặc ngày công bố, URL đầy đủ, ngày truy cập và vị trí bảng/hình/mục khi claim cần đối chiếu chính xác.
- Marker cạnh claim phải là **số mũ không có ngoặc**, ví dụ `¹`, `²`, `³`; footer mới dùng `[1]`, `[2]`, `[3]`. Marker đặt ngay sau claim, cỡ khoảng 60–70% text chính và nâng baseline. Nếu OfficeCLI không hỗ trợ superscript run, dùng ký tự Unicode mũ; không để `[1]` nằm cùng baseline với câu.
- Nhiều nguồn cho một claim dùng marker mũ `¹˒²`; số marker phải khớp tuyệt đối với footer. Không dùng citation marker như một phần của câu hoặc để marker rơi sang dòng riêng.
- Tối đa 3 nguồn hiển thị/slide. Nhiều hơn thì gộp thành `Sources: [1]–[5]` và đưa chi tiết vào notes, hoặc tách claim; không biến footer thành bibliography.
- Shape bắt buộc đặt tên `CitationRule` và `CitationText`; alt/citation trong notes, locator hiển thị và hyperlink phải cùng trỏ tới nguồn trong source log. Slide không có claim cần proof thì không tạo hai shape này.

## 6. Slide budget và chống rườm rà

- Không có giới hạn cứng chung cho mọi loại deck. Nếu người dùng nêu số slide hoặc khoảng slide, yêu cầu đó được ưu tiên và phải được ghi vào file request để duyệt.
- Nếu user không nêu số slide, ước lượng theo mục đích và lượng đơn vị nội dung trước outline:
  - giới thiệu nhanh, một chủ đề hẹp: **6–8 slide**;
  - executive update/decision deck: **7–12 slide**;
  - deck giải thích, đào tạo hoặc technical overview: **10–16 slide**;
  - review một paper nghiêm túc: **12–18 slide**;
  - review/đối chiếu hai paper: **16–24 slide**;
  - workshop, handout hoặc tài liệu nhiều phần: **12–24 slide**, có thể cao hơn nếu brief thực sự yêu cầu.
- Các khoảng trên là điểm xuất phát, không phải quota hay trần. Build plan phải ánh xạ mỗi slide tới một câu hỏi, luận điểm, bằng chứng, phương pháp, kết quả, hạn chế hoặc hành động cụ thể; không đẻ slide để chạm mức tối đa.
- Budget được ghi trong bản nháp request cùng lý do và được user duyệt trước khi dựng. Sau khi duyệt, nếu cần tăng quá **10% hoặc hơn 2 slide** do phát hiện cấu trúc nội dung mới, cập nhật request và xin duyệt lại; không tự mở rộng vì tìm thấy nội dung thú vị.
- Deck ngắn không tự thêm agenda hay section divider, trừ khi chúng giúp điều hướng thật sự. Deck dài có nhiều paper/section được phép có slide định hướng khi nó giúp người xem hiểu cấu trúc phân tích.
- Một body slide chỉ được tồn tại nếu có ít nhất một trong ba: (a) takeaway + 2–4 supporting points/evidence; (b) một visual dữ liệu/sơ đồ có interpretation rõ; (c) một decision/action cụ thể. Không đạt thì **MERGE**, không kéo dài deck.
- Ngoại lệ sparse slide chỉ gồm cover, closing, quote/statement có chủ ý và section divider thật sự cần thiết. Slide ít chữ nhưng không có visual/ý đồ không phải “minimal”, mà là thiếu nội dung.
- Khi density cao, xử lý theo thứ tự: rút gọn → chuyển visual → tái cấu trúc/gộp bằng hierarchy → chỉ tách slide nếu slide mới cũng vượt minimum-content gate.

## 7. Animation có mục đích

- **Không animation mặc định trên mọi slide.** Chỉ animate khi motion giúp hiểu trình tự, dependency, comparison, data build hoặc focus. Slide đọc một lần là hiểu thì để tĩnh.
- **Animation là bắt buộc khi static làm giảm khả năng hiểu**: architecture/process có từ 3 bước hoặc nhiều dependency, pipeline, state transition, causal chain, progressive comparison và chart cần build phải dùng reveal/focus hợp lý, trừ khi request yêu cầu handout/static. Slide kiến trúc nên reveal theo luồng `input/client → orchestrator/server → provider/tool`, đồng thời hiện connector cùng hoặc sau node đích.
- Không đặt quota animation toàn deck, nhưng cũng không được dùng “mặc định static” để bỏ qua mọi candidate. Với mỗi slide thuộc nhóm trên mà vẫn để tĩnh, build plan phải nêu lý do cụ thể chứng minh all-at-once dễ hiểu hơn; lý do chung chung là REJECT.
- Build plan của mỗi slide phải ghi `motion: static` hoặc `motion: <goal>; clicks: N; reason: <vì sao static chưa đủ>`. Không nêu được reason thì dùng static.
- Ngân sách mặc định: **0–2 click/body slide**; tối đa 3 chỉ cho process, decision tree hoặc data build thực sự. Không dùng nhiều animation chỉ để đạt quota.
- Toàn deck dùng tối đa **2 motion grammars** nhất quán, ví dụ fade/appear cho reveal và wipe/morph cho process/state change.
- Loop bị cấm mặc định. Chỉ dùng khi user yêu cầu kiosk/playful/ambient và phải ghi lý do; không loop trên chữ chính.
- Animation phải pass frame đầu, dependency và graceful-degradation trong [dynamic-slides.md](dynamic-slides.md). “Có animation” hoặc animation count > 0 không chứng minh chất lượng.

## 8. Thực thi

- Trước outline: đối chiếu mục 5–7, khóa source log, slide budget và motion plan.
- Bước build: đối chiếu mục 1–4 khi đặt từng text và shape.
- Bước QA ([qa-gates.md](qa-gates.md)): kiểm research/citation, slide economy, animation purpose, text dash, hình học shape, typography, tương phản và table integrity. Vi phạm = REJECT, sửa trước bàn giao.
