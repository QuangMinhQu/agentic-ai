---
title: "BÁO CÁO ĐÁNH GIÁ ĐỘ TRUNG THÀNH ĐỊNH DẠNG DOCX"
subtitle: "Đối chiếu các task run Claude Sonnet và lần dựng blind độc lập"
author: "Codex"
date: "18/08/2026"
lang: vi-VN
toc: true
toc-title: "Mục lục"
---

# Kết luận điều hành

Kết luận ngắn: **không thể xác nhận toàn bộ output của Sonnet là đã đúng format template**. Trong năm task được xem xét, chỉ task phân tích `eval-2` có DOCX output giống template tuyệt đối ở mức byte, nhưng đó là task phân tích chứ không phải task ghép nội dung. Bốn task build có kết quả như sau:

| Task | Gate của Sonnet | Kết luận format |
|---|---:|---|
| `eval-0-build-styled` | 23 OK, 3 WARN, 0 SKIP, 0 FAIL — PASS | **Không đạt đầy đủ**: trang đầu trắng do section tiền văn bản không nhận nội dung; 13 tài liệu tham khảo bị role `caption` nhận nhầm, hiển thị căn giữa và nghiêng. |
| `eval-1-direct-format` | 23 OK, 1 WARN, 0 SKIP, 1 FAIL — REJECT | **Không đạt**: hai token `\tag` còn trong DOCX; build log còn báo fallback cho CodeBlock, Header3 và ListItem. |
| `eval-2-analyze` | Không phải build | DOCX output **giống template tuyệt đối**; tuy nhiên map sinh ra chính là map đầu vào của eval-3 và đã thất bại khi gặp content thật. |
| `eval-3-unverified-map-build` | 22 OK, 2 WARN, 0 SKIP, 2 FAIL — REJECT | **Không đạt**: role `author` và `reference` không match; `CHƯƠNG 1` bị nhận nhầm thành title và rời khỏi outline. |
| `eval-4-optional-fields-verify` | 23 OK, 3 WARN, 0 SKIP, 0 FAIL — PASS | **Đạt cấu trúc, chưa trung thành typography**: 39 đoạn thân bài vẫn ở `Normal` 12pt trong khi phần thân template hiển thị 13pt; chỉ 13 reference được nâng lên 13pt. |

Vì vậy, hai kết quả `PASS` của Sonnet là **pass kỹ thuật theo gate hiện hành**, không đồng nghĩa với trung thành định dạng thị giác và ngữ nghĩa. Hai lỗi lớn nhất lọt qua gate là role caption nuốt reference ở eval-0 và thân bài 12pt thay vì 13pt ở eval-4.

# Phạm vi và nguyên tắc blind

Tôi chỉ sử dụng:

- hai input của mỗi cặp: `template.docx` và `content.md`/`noidung.md`;
- artifact đầu ra nằm trong task: DOCX, build log, gate sheet và ảnh render;
- hai skill `.claude/skills/analyzing-docx-template` và `.claude/skills/building-docx-from-template`;
- agent definition `.claude/agents/docx.md`;
- `officecli` 1.0.144 và Pandoc 3.8.

Tôi **không đọc** `grading.json`, `session.jsonl`, các `REPORT.md`, các summary có sẵn hoặc bất kỳ lời giải/nhận xét chấm điểm nào. Để tránh tự động dùng map có sẵn bên cạnh template, ba cặp input duy nhất được sao chép sang vùng độc lập trước khi chạy skill.

Hash cho thấy eval-2, eval-3 và eval-4 dùng cùng một cặp template/content. Vì vậy tôi dựng blind ba cặp duy nhất, sau đó đối chiếu riêng từng output Sonnet.

# Phương pháp đánh giá

Mỗi cặp được kiểm tra qua bốn lớp:

1. **Đo template** bằng `survey.py`: style sử dụng, font, kích thước, direct formatting, cluster vai trò và mức trung thực của style definition.
2. **Tái dựng blind**: tự viết `pick.json`, compile map có content, sinh contract và build DOCX bằng script chính thức của hai skill.
3. **Đối chiếu máy**: gate sheet, `officecli view ... stats`, outline, số section, font/size distribution, style distribution và claim log.
4. **Đối chiếu thị giác**: đọc contact sheet và các trang đại diện ở độ phân giải đầy đủ.

Cả ba template đều được skill phân loại `DIRECT-FORMATTED`. Điều này quan trọng: chỉ giữ style name hoặc section là chưa đủ; phần “look” chính nằm ở direct formatting và phải được đưa vào role map/restyle.

# Đánh giá chi tiết output Sonnet

## 1. eval-0-build-styled

### Điều đã làm đúng

- Section count và geometry được giữ: 2 section.
- Heading hierarchy, 9 bảng và 10 phương trình OMML đều còn nguyên.
- Font output chỉ còn Times New Roman; cỡ chủ đạo 14pt phù hợp phần thân template.
- Gate sheet: `23 OK, 3 WARN, 0 SKIP, 0 FAIL`.

### Sai lệch quan trọng

**Thứ nhất, template không phù hợp với writer hiện tại.** Gate báo 1/2 section không nhận nội dung. Trang 1 của output trắng hoàn toàn, trong khi template có tiền văn bản/Mục lục ở section trước. Writer xóa body template rồi append toàn bộ content vào section cuối; vì vậy không thể gọi đây là bảo toàn đầy đủ format của template.

**Thứ hai, role caption nhận sai 13 tài liệu tham khảo.** Build log ghi role `caption` nhận 14 paragraph: một placeholder hình và toàn bộ 13 reference `[1]` đến `[13]`. `officecli stats` xác nhận style `Bảng biểu - title` xuất hiện 14 lần. Kết quả thị giác là danh mục tài liệu tham khảo căn giữa, nghiêng như caption — sai rõ ràng.

![Eval-0 Sonnet: tài liệu tham khảo bị định dạng như caption](visual/eval0-sonnet-p29.png){width=75%}

Gate `role map fully matched` chỉ kiểm tra role có match hay không, không kiểm tra role đã match đúng nghĩa. Đây là trường hợp điển hình: số match hợp lệ nhưng claim sai.

### Kết luận

**Không đạt đầy đủ format**, dù gate PASS. Hai lỗi là section tiền văn bản bị bỏ trống và reference bị gán caption.

## 2. eval-1-direct-format

### Điều đã làm đúng

- Trang đầu bám khá sát template Springer: title 16pt, authors, affiliation 8.5pt, chapter note, motto, abstract, keywords.
- Reference có 13 đoạn, 8.5pt, hình học hanging indent phù hợp template.
- Heading1/2 được restyle theo giá trị thực đo từ template.
- 2 công thức được ghi thành OMML và ảnh render cho thấy số phương trình ở mép phải.

### Lỗi chặn giao hàng

Gate sheet kết luận `GATE REJECT`: `23 OK, 1 WARN, 0 SKIP, 1 FAIL`. Hai token `\tag` còn trong text/XML. Skill quy định không được bỏ qua vì `\tag` mang số phương trình; xóa nó sẽ làm mất nghĩa, còn `--allow-math-loss` sẽ hạ toàn bộ công thức thành literal text.

Ngoài ra build log báo ba block kind rơi về body style:

- `CodeBlock`;
- `Header3` (hai tiêu đề Appendix 1/2);
- `ListItem`.

`officecli outline` của output Sonnet không còn hai Header3 Appendix. Các paragraph Important, Definition, Warning, Table caption và Example cũng nằm trong body role thay vì role riêng; style distribution chỉ có 10 role style.

### Kết luận

**Không đạt và không nên giao**. Hình thức nhìn chung tốt, nhưng gate fatal là xác đáng; đồng thời coverage cho block đặc biệt chưa đủ.

## 3. eval-2-analyze

DOCX output và template có cùng SHA-256 `0747af85067bf8c2c6f7a717115f4ce7ca09c9c324aee61041368a720a644229`; `cmp` trả về bằng nhau tuyệt đối. Đây là hành vi bình thường cho task phân tích-only: không có tài liệu mới cần build.

Tuy nhiên, map output của eval-2 có SHA-256 `c8d309f1...` và giống tuyệt đối map đầu vào của eval-3. Khi gặp content thật ở eval-3, map này thất bại: `author` và `reference` match 0, còn title nhận nhầm `CHƯƠNG 1`. Vì vậy artifact DOCX của eval-2 không lỗi, nhưng **kết quả phân tích chưa đủ dùng cho lần build đầu tiên**.

## 4. eval-3-unverified-map-build

Đây là kết quả yếu nhất:

- `GATE REJECT`, 22 OK / 2 WARN / 2 FAIL;
- role `author` và `reference` match 0;
- role `title` nhận `CHƯƠNG 1. CƠ SỞ LÝ THUYẾT`;
- heading đầu tiên rời khỏi outline; outline bắt đầu bằng Heading2 `1.1...`;
- style distribution chỉ có một `Tpl Title`; reference vẫn ở Normal;
- font-size distribution: 54 occurrence 12pt và chỉ 11 occurrence 13pt.

![Eval-3 Sonnet: CHƯƠNG 1 bị định dạng như title và rời outline](visual/eval3-sonnet-p1.png){width=75%}

**Kết luận: không đạt.** Đây cũng là bằng chứng thực nghiệm rằng map analyze-only của eval-2 không được phép xem là đã verify.

## 5. eval-4-optional-fields-verify

Eval-4 đã sửa hai lỗi chính của eval-3:

- `author` được đánh dấu optional;
- role reference match đúng 13 đoạn;
- `CHƯƠNG 1` trở lại Heading1 và outline đầy đủ;
- gate PASS: 23 OK / 3 WARN / 0 FAIL.

Tuy nhiên, output vẫn chưa thật sự mang toàn bộ typography của template. Template dùng 13pt cho phần thân bài trực tiếp; `officecli` đo 592 occurrence 13pt trong template. Output eval-4 có:

- 39 paragraph ở `Normal`;
- 41 occurrence 12pt;
- 13 reference ở `Tpl Reference` và tổng cộng 24 occurrence 13pt.

Trên trang 13, phần thân phía trên nhỏ hơn rõ rệt so với reference phía dưới. Đây là hiệu ứng map chỉ sửa reference mà không tạo role body.

![Eval-4 Sonnet: thân bài nhỏ hơn reference do 12pt/13pt](visual/eval4-sonnet-p1.png){width=75%}

**Kết luận: đạt cấu trúc, chưa đạt hoàn toàn format.** Gate `typography coverage` chỉ WARN nên không chặn sai lệch 12pt/13pt này.

# Kết quả dựng blind độc lập

## Cặp eval-0

Map blind chỉ tạo role body và restyle Heading1; các role bìa/Mục lục được hoãn vì content không có và selector theo vị trí sẽ nhận nhầm chương đầu.

Kết quả:

- `23 OK, 3 WARN, 0 SKIP, 0 FAIL — GATE PASS`;
- 97 paragraph, 9 bảng, 10 phương trình;
- 75 paragraph dùng `Tpl Body Text`;
- reference không còn bị caption nuốt; trang 29 căn trái và không nghiêng.

![Eval-0 Codex blind: reference không bị định dạng như caption](visual/eval0-codex-p29.png){width=75%}

Kết quả này tốt hơn Sonnet về phân loại reference, nhưng vẫn có trang đầu trắng do giới hạn multi-section/front-matter. Vì vậy tôi cũng **không coi đây là bản bảo toàn đầy đủ template**.

## Cặp eval-1 Springer

Map blind cuối có 18 role: title, authors, affiliation, chapter note, motto, abstract, keywords, reference, table caption, code, Important, Definition, Example, Question/Warning dùng chung style, hai Appendix subheading và body fallback; Heading1/2 được restyle.

Kết quả machine/visual:

- title/authors/affiliation/chapter note/motto/abstract/keywords bám trang mẫu;
- 13 reference ở 8.5pt;
- CodeBlock và các didactic block có named role riêng;
- hai Appendix subheading được định dạng đậm bằng role thay vì rơi vào body;
- style distribution có 16 role style thay vì 10 của Sonnet.

Giới hạn còn lại: `officecli outline` vẫn không liệt kê hai Appendix subheading. Chúng đã đúng hình thức, nhưng custom role style chưa mang outline level tương đương Heading3; vì vậy tính ngữ nghĩa và khả năng điều hướng vẫn chưa hoàn chỉnh.

Gate cuối: `23 OK, 3 WARN, 0 SKIP, 1 FAIL — GATE REJECT`. FAIL duy nhất vẫn là hai `\tag`; ListItem còn fallback body, Question là trường optional vắng và typography coverage giảm từ 5 xuống 4 cỡ.

Do không được sửa input, kết quả đúng theo skill là **từ chối giao DOCX**. Đây là kết luận giống Sonnet ở điểm fatal, nhưng bản blind phủ typography của block đặc biệt tốt hơn.

## Cặp dùng chung eval-2/3/4

Map blind tạo ba role có bằng chứng trực tiếp:

- body: cluster 20 đoạn, 13pt, căn đều, cách trước/sau 6pt;
- reference: 13 đoạn, 13pt, hanging indent 28.1pt;
- figure caption: 13pt, nghiêng, căn giữa, cách trước 18pt;
- đồng thời restyle Heading1/2/3 theo direct formatting thực của template.

Kết quả:

- `23 OK, 2 WARN, 0 SKIP, 0 FAIL — GATE PASS`;
- outline đầy đủ;
- 38 paragraph thân bài dùng `Tpl Body Text`;
- 13 reference dùng `Tpl Reference`;
- một placeholder hình dùng `Tpl Figure Caption`;
- `officecli` báo 65 occurrence đều ở 13pt, không còn 12pt.

![Template dùng 13pt và caption nghiêng căn giữa](visual/shared-template-p6.png){width=75%}

![Output blind: thân bài 13pt, caption mang role riêng](visual/shared-codex-p1.png){width=75%}

Hai WARN còn lại hợp lý: typography output chỉ dùng một cỡ do content không có front matter, và `[Hình 1.1...]` vẫn là placeholder chữ vì content không có file ảnh.

Đây là kết quả tốt nhất trong ba phương án cho cặp dùng chung và trung thành format hơn eval-4.

# Bảng so sánh định lượng

| Cặp | Template | Sonnet | Blind độc lập |
|---|---|---|---|
| eval-0 | 57 para; 2 section; 14pt chủ đạo; có front matter/TOC | 97 para; 14 caption-style paragraph, gồm 13 reference; trang 1 trắng | 97 para; 75 body-role paragraph; reference không bị caption; vẫn trang 1 trắng |
| eval-1 | 179 para; 170 Normal direct-formatted; cỡ 10/8.5/12/16/11pt | 101 para; 10 role style; 2 `\tag`; Code/Header3/List fallback | 101 para; 16 role style; special blocks phủ tốt hơn; vẫn 2 `\tag`, List fallback |
| shared | 137 para; body 13pt; Heading definitions không trung thực | eval-3: 54×12pt, 11×13pt; eval-4: 41×12pt, 24×13pt | 65×13pt; body/reference/caption có role; Heading1/2/3 restyle |

Nội dung text giữa các output cùng cặp là ổn định: số paragraph, word và character giống nhau. Khác biệt chính nằm ở style assignment và effective formatting, không phải mất nội dung văn bản.

# Lỗi và khoảng trống của pipeline phát hiện trong lần kiểm tra

## 1. Gate không phát hiện role đúng số nhưng sai nghĩa

Eval-0 PASS dù caption nhận cả reference. Cần thêm kiểm tra semantic claim, ít nhất:

- caption không được nhận hàng loạt paragraph dưới heading tài liệu tham khảo;
- một role có 14 claim với hai hình dạng văn bản khác nhau (`[Hình ...]` và `[n] tác giả...`) phải WARN/FAIL;
- báo cáo claim sample bắt buộc phải được đọc trước khi chấp nhận PASS.

## 2. Typography coverage chỉ WARN là quá nhẹ cho DIRECT-FORMATTED

Eval-4 giữ body ở 12pt trong khi template dùng 13pt mà vẫn PASS. Với verdict `DIRECT-FORMATTED`, thiếu body role hoặc sụt cỡ chủ đạo nên là FAIL, hoặc cần gate so effective body face chứ không chỉ đếm distinct sizes.

## 3. Template có section tiền văn bản cần refusal rõ hơn

Eval-0 có front matter ở section trước, writer append toàn bộ content vào section cuối và tạo trang trắng. Đây khớp mode `unsupported-template` trong agent definition. Cảnh báo hiện tại nên nâng thành refusal khi section rỗng chứa cover/TOC/form fields.

## 4. Gate readback không xử lý output spill của officeCLI

Trong một bản map thử nghiệm có 19 style, lệnh `officecli batch ... --json` trả metadata `data.outputFile` vì payload readback 8.495 byte được ghi ra file tạm. `gates.py` vẫn truy cập `item["output"]` và ném:

```
KeyError: 'output'
  at gates.py:846, gate_role_styles
```

Nguyên nhân là gate không theo `data.outputFile` khi batch chuyển sang chế độ spill. Tôi không sửa skill. Map cuối gộp Question và Warning — hai cluster chênh 0.05pt, dưới một twip — nên còn 18 style và gate chạy hoàn chỉnh. Dù đã có đường vòng hợp lệ cho test này, bug vẫn nên được sửa trong `gates.py`.

## 5. Equation numbering chưa được pipeline hỗ trợ đầy đủ

`\tag{1}` và `\tag{2}` có thể nhìn giống số phương trình trong renderer, nhưng literal token vẫn tồn tại và gate từ chối. Cần hỗ trợ equation number bằng cấu trúc Word/OMML thích hợp hoặc preflight dừng trước khi viết, thay vì chỉ phát hiện sau khi DOCX đã tạo.

# Khuyến nghị ưu tiên

1. **Không dùng eval-0, eval-1 hoặc eval-3 làm artifact giao hàng.**
2. **Eval-4 chỉ dùng sau khi bổ sung body role 13pt**; bản blind shared là baseline tốt hơn.
3. Nâng multi-section empty-front-matter từ WARN thành refusal khi template có nội dung tiền văn bản.
4. Thêm gate semantic cho claim role và gate effective body face cho template `DIRECT-FORMATTED`.
5. Sửa `gates.py` để đọc payload từ `data.outputFile` khi officeCLI spill batch output.
6. Hỗ trợ equation numbering hoặc dừng ở preflight khi gặp `\tag`.
7. Khi đánh giá thủ công, luôn đọc ít nhất trang đầu, một trang body/caption và trang reference; contact sheet quá cao không đủ để thấy lỗi căn giữa/nghiêng của reference.

# Xác minh trực quan

`visual_verification: screenshot`.

Các trang đã đọc trực tiếp:

- eval-0: template trang 2; Sonnet trang 1 và 29; contact sheet; blind trang 29;
- eval-1: template trang 1; Sonnet trang 1, 4 và 7; blind trang 1, 4 và 7;
- shared: template trang 6; eval-3 trang 1; eval-4 trang 1 và 13; blind trang 1 và 13.

Renderer là officeCLI headless Chromium, không phải Microsoft Word. TOC/PAGE fields vẫn cần Word trên Windows để refresh; schema hợp lệ không bảo đảm thị giác đúng.

# Dấu vết tái lập

## Input hashes

- eval-0 template: `3f758c8dde1764e339ad09023b40be21df9928dfa26e098ea3e3be6198882b60`
- eval-0 content: `dd1f1f09396d1d35566588305c33142a96c913901df907c8cf10d87f555313dc`
- eval-1 template: `3c24b158951cdb7d60840453f46340a4cc33981f1270406d9047040b6f08a77f`
- eval-1 content: `f5e3445f8eb1977ebe9c29d13958363ec11e0abb3b9fcdadf58b8c3a4e8f50fe`
- shared template: `0747af85067bf8c2c6f7a717115f4ce7ca09c9c324aee61041368a720a644229`
- shared content: `8bc7953a33b1cdf0a3d71918a4c183aabfdd4a6854120aead9bf0bc70e7ffc9f`

## Output hashes Sonnet

- eval-0: `19d0adfcaf8980eac63e53da0e1f9cbd5ea50fd75b16a335458390923b5952bd`
- eval-1: `ac567d0b796cfcd5654cf898e28dad48700526cbc5b7a1dc0cceb2dc523e50f5`
- eval-2: `0747af85067bf8c2c6f7a717115f4ce7ca09c9c324aee61041368a720a644229`
- eval-3: `57895fa98e086c78f239aab5a7369fce23b8aa50c60a27628a3e4ff894b5fbfc`
- eval-4: `70557aa5e91ca55d17828b2e400e56a190035548eb40288d62403f8870bc6fc2`

## Output hashes blind

- eval-0: `8d9de51b3eec4401e2ee85019ce5c85c6c9319e83128f28131b2f901bcdfa7bd`
- eval-1: `ee1d7e7fc88365a45caae24425c915544942d5371eed07d35de3b1d209c400e5` — artifact bị REJECT, không giao hàng
- shared: `ee91ae3dda726675a2f891ac3fd066891fc6b904d3786d68213af60986b91ad1`

Toàn bộ artifact blind, map, contract, gate sheet và ảnh kiểm tra nằm dưới `experiments/codex-blind-review-2026-08-18/`.
