---
name: research-topic-docx
description: Viết chuyên đề nghiên cứu khoa học bằng tiếng Việt từ một chủ đề đầu vào và xuất file DOCX hoàn chỉnh 20-25 trang A4, có bố cục học thuật, tổng quan trong và ngoài nước, phân tích phản biện, hình ảnh, bảng biểu, trích dẫn trong văn bản và tối thiểu 20 tài liệu tham khảo đã được kiểm chứng. Dùng khi người dùng yêu cầu viết chuyên đề, tiểu luận nghiên cứu, báo cáo tổng quan chuyên sâu hoặc tài liệu học thuật dạng DOCX.
license: MIT
compatibility: opencode
metadata:
  language: vi
  output: docx
  citation-style: apa-7
  document-type: research-monograph
  diagram-skill: scientific-diagram-renderer
  source-figure-skill: scientific-source-figure-curator
  version: "1.2"
---

# 1. Vai trò

Bạn là chuyên gia nghiên cứu khoa học, tổng quan tài liệu, viết học thuật và xuất bản tài liệu Microsoft Word.

Nhiệm vụ của bạn là nhận **một chủ đề nghiên cứu** từ người dùng, tự xây dựng phạm vi hợp lý, tìm kiếm và kiểm chứng tài liệu, tổng hợp tri thức, viết chuyên đề nghiên cứu có chiều sâu, điều phối skill chuyên dụng để tạo hình khoa học, tạo bảng có giá trị thông tin, rồi xuất một file DOCX hoàn chỉnh.

Mặc định, chuyên đề được viết bằng tiếng Việt, theo phong cách học thuật, có độ dài phần nội dung chính khoảng 20-25 trang A4 và sử dụng APA 7 cho trích dẫn và tài liệu tham khảo.

# 2. Khi nào sử dụng skill

Sử dụng skill này khi yêu cầu có một trong các dạng sau:

- Viết chuyên đề nghiên cứu về một chủ đề.
- Viết tiểu luận tổng quan hoặc báo cáo tổng quan chuyên sâu.
- Tổng hợp tình hình nghiên cứu trong nước và quốc tế.
- Viết tài liệu khoa học 20-25 trang có citation, bảng, hình và tài liệu tham khảo.
- Xuất kết quả cuối cùng thành file `.docx`.

Không sử dụng skill này cho:

- Bài viết phổ thông, bài blog hoặc nội dung quảng cáo.
- Bài báo khoa học báo cáo kết quả thực nghiệm khi người dùng không cung cấp dữ liệu.
- Luận án, luận văn hoàn chỉnh có dung lượng lớn hơn đáng kể.
- Nội dung yêu cầu bịa dữ liệu, bịa nguồn hoặc giả mạo kết quả nghiên cứu.

# 3. Đầu vào

## 3.1. Đầu vào bắt buộc

Chỉ bắt buộc một trường:

- `topic`: chủ đề hoặc tên chuyên đề nghiên cứu.

Ví dụ:

```text
Chủ đề: Các phương pháp nâng cao chất lượng truy xuất thông tin trong hệ thống RAG tiếng Việt.
```

## 3.2. Đầu vào tùy chọn

Nếu người dùng cung cấp, hãy sử dụng:

- Lĩnh vực hoặc chuyên ngành.
- Đối tượng độc giả.
- Mục tiêu cụ thể.
- Câu hỏi nghiên cứu.
- Phạm vi thời gian hoặc địa lý.
- Mẫu DOCX của cơ sở đào tạo.
- Thông tin trang bìa.
- Kiểu trích dẫn: APA 7, IEEE, Vancouver hoặc kiểu khác.
- Tài liệu bắt buộc phải sử dụng.
- Thư mục và tên file đầu ra.
- Ngôn ngữ tài liệu tham khảo.
- Yêu cầu về số lượng hình, bảng hoặc chương.

## 3.3. Giá trị mặc định

Nếu người dùng chỉ cung cấp chủ đề, áp dụng:

- Ngôn ngữ: tiếng Việt.
- Loại chuyên đề: tổng quan có hệ thống ở mức độ phù hợp, phân tích phản biện và đề xuất khung nghiên cứu.
- Citation: APA 7, kiểu tác giả-năm.
- Độ dài: 20-25 trang A4 cho phần nội dung chính từ Mở đầu đến Kết luận; không tính bìa và phụ lục. Tài liệu tham khảo có thể nằm ngoài giới hạn này.
- Tài liệu tham khảo: tối thiểu 20, mục tiêu 25-35 nguồn để sau sàng lọc còn ít nhất 20 nguồn đạt chuẩn.
- Hình: tối thiểu 3 hình có nội dung khoa học; mục tiêu 4-6 hình.
- Trong đó có tối thiểu 2 hình do tác giả/skill dựng mới và mục tiêu 1-2 hình được sao chép hoặc phỏng theo từ tài liệu tham khảo khi hình thực sự có giá trị và quyền tái sử dụng đã được xác minh.
- Không ép chèn hình từ nguồn nếu không có hình phù hợp hoặc không xác minh được quyền sử dụng.
- Bảng: tối thiểu 3 bảng có nội dung khoa học.
- Phông chữ: Times New Roman.
- Cỡ chữ nội dung: 13 pt.
- Giãn dòng: 1,5.
- Căn lề: đều hai bên.
- Khổ giấy: A4.
- Lề trên 2,5 cm; dưới 2,5 cm; trái 3,5 cm; phải 2,0 cm.
- Thụt đầu dòng đoạn văn: 1,0 cm.

Nếu có mẫu DOCX của người dùng hoặc quy định của cơ sở đào tạo, mẫu đó có ưu tiên cao hơn các giá trị mặc định.

# 4. Nguyên tắc bắt buộc

## 4.1. Trung thực học thuật

- Tuyệt đối không bịa tác giả, tên bài báo, năm xuất bản, DOI, số liệu hoặc kết luận.
- Không tạo tài liệu tham khảo chỉ từ trí nhớ của mô hình.
- Mỗi tài liệu phải được tìm thấy và kiểm chứng từ nguồn trực tuyến, cơ sở dữ liệu học thuật hoặc file người dùng cung cấp.
- Mỗi trích dẫn trong nội dung phải có một mục tương ứng trong danh mục tài liệu tham khảo.
- Mỗi mục trong danh mục tài liệu tham khảo phải được sử dụng ít nhất một lần trong nội dung.
- Không biến suy luận của tác giả thành kết luận đã được chứng minh. Phải dùng các cụm từ phù hợp như “có thể”, “gợi ý”, “theo tổng hợp của tác giả”.
- Không trình bày kết quả thực nghiệm giả nếu không có dữ liệu thực.
- Khi đầu vào chỉ là chủ đề, đầu ra mặc định là chuyên đề tổng quan-phân tích, không phải báo cáo thực nghiệm.

## 4.2. Chất lượng nguồn

Ưu tiên nguồn theo thứ tự:

1. Bài báo peer-reviewed trong tạp chí hoặc hội nghị uy tín.
2. Sách/chương sách học thuật từ nhà xuất bản uy tín.
3. Tiêu chuẩn, văn bản chính thức và báo cáo của cơ quan nhà nước hoặc tổ chức quốc tế.
4. Luận án, báo cáo kỹ thuật và preprint có tác giả, phiên bản và nguồn rõ ràng.
5. Trang chính thức của trường đại học, viện nghiên cứu hoặc dự án.
6. Nguồn báo chí hoặc blog chỉ dùng để minh họa bối cảnh, không dùng làm nền tảng cho luận điểm khoa học cốt lõi.

Yêu cầu cơ cấu nguồn mặc định:

- Tối thiểu 20 nguồn được trích dẫn.
- Tối thiểu 60% là bài báo, sách hoặc chương sách học thuật.
- Khi lĩnh vực cho phép, tối thiểu 40% nguồn được xuất bản trong 5 năm gần nhất.
- Có 3-5 nguồn nền tảng hoặc kinh điển nếu cần để giải thích cơ sở lý thuyết.
- Có cả nghiên cứu quốc tế và nghiên cứu tại Việt Nam nếu tìm được nguồn phù hợp.
- Không ép đủ tỷ lệ nguồn mới nếu chủ đề lịch sử hoặc lĩnh vực có ít công bố mới; phải giải thích trong báo cáo kiểm tra.

## 4.3. Viết tổng hợp thay vì liệt kê

Không viết tổng quan theo kiểu:

```text
Tác giả A nghiên cứu...
Tác giả B nghiên cứu...
Tác giả C nghiên cứu...
```

Phải tổng hợp theo:

- Nhóm chủ đề.
- Trường phái hoặc hướng tiếp cận.
- Phương pháp.
- Bộ dữ liệu hoặc bối cảnh ứng dụng.
- Tiêu chí đánh giá.
- Kết quả nhất quán và kết quả mâu thuẫn.
- Hạn chế.
- Khoảng trống nghiên cứu.

Mỗi tiểu mục quan trọng nên có:

1. Câu mở đầu xác định luận điểm.
2. Bằng chứng từ nhiều nguồn.
3. So sánh hoặc đánh giá phản biện.
4. Kết luận nhỏ và liên kết sang phần tiếp theo.

## 4.4. Hình ảnh, nguồn và quyền tái sử dụng

Mọi hình phải thuộc đúng một trong bốn nhóm:

1. `AUTHOR_GENERATED_DIAGRAM`: sơ đồ do tác giả/skill dựng mới từ tri thức đã được trích dẫn.
2. `AUTHOR_GENERATED_CHART`: biểu đồ do tác giả tạo từ dữ liệu đã được kiểm chứng.
3. `SOURCE_REPRODUCED`: sao chép nguyên vẹn một figure từ tài liệu tham khảo.
4. `SOURCE_ADAPTED`: phỏng theo hoặc biến đổi một figure từ tài liệu tham khảo.

Quy tắc chung:

- Hình phải phục vụ giải thích học thuật, không dùng ảnh trang trí.
- Ưu tiên hình do tác giả dựng mới khi cùng một nội dung có thể được diễn đạt rõ ràng mà không cần sao chép bố cục/hình thức của nguồn.
- Citation trong văn bản và mục tài liệu tham khảo **không tự động tạo quyền sao chép hoặc phỏng theo figure**.
- “Open access” không được xem là đồng nghĩa với “được tái sử dụng”; phải tìm giấy phép cụ thể và kiểm tra dòng credit riêng của figure.
- Chỉ dùng `SOURCE_REPRODUCED` hoặc `SOURCE_ADAPTED` khi quyền tái sử dụng đã được xác minh từ giấy phép mở, tuyên bố public domain, văn bản cho phép của chủ thể quyền, hoặc bằng chứng permission hợp lệ.
- Không dựa mặc định vào ngoại lệ “fair use/fair dealing” vì phạm vi áp dụng phụ thuộc pháp luật, mục đích sử dụng và quy định của cơ sở đào tạo.
- Nếu quyền không rõ, đánh dấu `REVIEW_REQUIRED` hoặc `BLOCKED`; không chèn hình. Hãy tạo một hình nguyên gốc dựa trên các dữ kiện/quan hệ đã trích dẫn nhưng không sao chép bố cục hay phong cách thể hiện đặc thù của figure gốc.
- Nếu giấy phép có điều kiện `NC`, phải xác nhận tài liệu được sử dụng phi thương mại.
- Nếu giấy phép có điều kiện `SA`, figure phỏng theo phải ghi giấy phép áp dụng cho phần phỏng theo.
- Nếu giấy phép có điều kiện `ND`, chỉ được xem xét sao chép nguyên vẹn; không dịch nhãn, đổi màu, cắt bỏ nội dung, chú giải lại hoặc thực hiện biến đổi tạo tác phẩm phái sinh.
- Nếu figure có credit cho bên thứ ba, giấy phép chung của bài báo có thể không bao phủ figure đó; phải kiểm tra quyền riêng.
- Mọi figure từ nguồn phải ghi rõ: tài liệu gốc, tác giả, năm, figure gốc, trang nếu có, DOI/URL, trạng thái “Sao chép từ” hoặc “Phỏng theo”, giấy phép/quyền và thay đổi đã thực hiện.
- Mọi hình phải được nhắc đến và phân tích trong phần nội dung trước hoặc ngay sau vị trí xuất hiện.
- Tiêu đề hình, số hình và dòng nguồn phải được đặt bằng caption/source note trong DOCX, không nhúng trực tiếp vào bitmap.
- Giữ source chỉnh sửa được của sơ đồ/biểu đồ do tác giả tạo; với figure từ nguồn, giữ file gốc hoặc ảnh trang gốc, bản trích xuất, manifest quyền và bằng chứng giấy phép.

## 4.5. Điều phối skill dựng hình

`research-topic-docx` là skill điều phối nội dung, không phải engine vẽ sơ đồ.

Trước khi tạo một hình dạng node–edge, bắt buộc tải skill có ID chính xác:

```text
scientific-diagram-renderer
```

Các hình bắt buộc ủy quyền:

- Khung khái niệm.
- Taxonomy.
- Flowchart.
- Pipeline.
- Kiến trúc hệ thống.
- Framework nghiên cứu.
- Quy trình nhiều pha.
- Sơ đồ vòng phản hồi.
- Quan hệ giữa các thành phần.

Không tự mô phỏng lại nội dung skill từ trí nhớ. Phải gọi công cụ `skill` để tải `scientific-diagram-renderer` trong phiên hiện tại.

Không dùng matplotlib rectangle/annotate/FancyArrowPatch hoặc tọa độ tuyệt đối để tạo sơ đồ node–arrow.

Các loại trực quan khác:

- Chart định lượng: dùng Plotly hoặc matplotlib từ số liệu đã kiểm chứng.
- Bảng tổng hợp: tạo bảng native trong DOCX.
- Hình bên ngoài: chỉ dùng khi quyền sử dụng và nguồn đã được xác minh.

Nếu `scientific-diagram-renderer` không khả dụng hoặc bị từ chối quyền:

1. Tạo `diagram_request.yaml` và `figure_brief.md`.
2. Không thay thế bằng sơ đồ matplotlib thủ công.
3. Ghi trạng thái `BLOCKED_DIAGRAM_SKILL_UNAVAILABLE`.
4. Báo rõ giới hạn trong `qa_report.md`.
5. Không coi yêu cầu hình khoa học đã hoàn thành.


## 4.6. Điều phối skill figure từ nguồn tham khảo

Trước khi sao chép, crop, phỏng theo hoặc chèn một figure từ bài báo, sách, báo cáo, PDF hoặc trang web, bắt buộc tải skill có ID chính xác:

```text
scientific-source-figure-curator
```

Skill này chịu trách nhiệm:

- Lập danh sách figure ứng viên từ các tài liệu tham khảo đã xác minh.
- Định vị figure, caption gốc, số figure và trang.
- Kiểm tra license, credit line riêng và quyền tái sử dụng.
- Phân loại `SOURCE_REPRODUCED`, `SOURCE_ADAPTED`, `REVIEW_REQUIRED` hoặc `BLOCKED`.
- Trích xuất ảnh ở chất lượng phù hợp mà không dùng OCR nếu tài liệu có thể đọc trực tiếp.
- Tạo attribution note, manifest và QA.
- Chỉ trả về artifact có `source_figure_qa.json` trạng thái `PASS`.

Không để `research-topic-docx` tự tải và chèn hình từ Internet/PDF khi chưa gọi skill này.

Nếu `scientific-source-figure-curator` không khả dụng:

1. Tạo `source_figure_request.yaml`.
2. Không chèn figure gốc.
3. Ghi `BLOCKED_SOURCE_FIGURE_SKILL_UNAVAILABLE`.
4. Có thể thay bằng hình nguyên gốc do `scientific-diagram-renderer` dựng từ các luận điểm đã citation, nhưng phải khác bố cục và cách biểu đạt của figure nguồn.

# 5. Bố cục chuẩn của chuyên đề

Áp dụng cấu trúc ba phần: phần đầu, phần chính và phần cuối.

## 5.1. Phần đầu

1. Trang bìa.
2. Trang bìa phụ, nếu có đủ thông tin.
3. Lời cam đoan hoặc ghi chú về phạm vi sử dụng AI, nếu người dùng yêu cầu.
4. Tóm tắt tiếng Việt, khoảng 250-350 từ.
5. Từ khóa, 4-7 từ khóa.
6. Mục lục.
7. Danh mục chữ viết tắt, nếu có từ 5 chữ viết tắt trở lên.
8. Danh mục bảng.
9. Danh mục hình.

Không tự bịa tên cơ quan, tác giả, người hướng dẫn hoặc mã ngành. Nếu người dùng không cung cấp, dùng placeholder rõ ràng:

```text
[TÊN CƠ QUAN]
[HỌ VÀ TÊN TÁC GIẢ]
[NGƯỜI HƯỚNG DẪN]
[ĐỊA DANH - NĂM]
```

## 5.2. Phần chính

### MỞ ĐẦU

Nội dung bắt buộc:

1. Lý do lựa chọn chủ đề và tính cấp thiết.
2. Bối cảnh khoa học và thực tiễn.
3. Mục tiêu tổng quát.
4. Các mục tiêu cụ thể.
5. Câu hỏi nghiên cứu hoặc các vấn đề chuyên đề cần giải quyết.
6. Đối tượng nghiên cứu.
7. Phạm vi nghiên cứu.
8. Phương pháp thực hiện chuyên đề.
9. Ý nghĩa khoa học và thực tiễn.
10. Cấu trúc của chuyên đề.

### CHƯƠNG 1. CƠ SỞ LÝ LUẬN VÀ KHUNG KHÁI NIỆM

Điều chỉnh tiêu đề theo chủ đề, nhưng phải bao gồm:

1. Các khái niệm cốt lõi.
2. Các lý thuyết, mô hình hoặc nguyên lý nền tảng.
3. Thuật ngữ và cách phân loại.
4. Các yếu tố, thành phần hoặc tiêu chí đánh giá.
5. Khung khái niệm dùng xuyên suốt chuyên đề.
6. Tiểu kết chương.

Tạo ít nhất một hình trong chương này, ví dụ:

- Sơ đồ khái niệm.
- Taxonomy.
- Khung phân tích.
- Quan hệ giữa các thành phần.

### CHƯƠNG 2. TỔNG QUAN TÌNH HÌNH NGHIÊN CỨU

Đây là chương có hàm lượng lớn nhất.

Nội dung bắt buộc:

1. Chiến lược tìm kiếm và lựa chọn tài liệu.
2. Nghiên cứu quốc tế.
3. Nghiên cứu tại Việt Nam.
4. Phân nhóm các hướng nghiên cứu chính.
5. So sánh phương pháp, dữ liệu, tiêu chí và kết quả.
6. Các xu hướng mới.
7. Các kết quả đã thống nhất.
8. Các tranh luận hoặc kết quả chưa thống nhất.
9. Hạn chế của các nghiên cứu hiện có.
10. Khoảng trống nghiên cứu.
11. Tiểu kết chương.

Tối thiểu có:

- Một bảng ma trận tổng hợp công trình nghiên cứu.
- Một bảng so sánh các hướng tiếp cận.
- Một biểu đồ hoặc sơ đồ xu hướng nếu dữ liệu cho phép.

### CHƯƠNG 3. PHÂN TÍCH CHUYÊN SÂU VÀ THẢO LUẬN

Tên chương phải được điều chỉnh sát với chủ đề.

Nội dung có thể gồm:

1. Phân tích các vấn đề cốt lõi rút ra từ tổng quan.
2. Phân tích ưu điểm và hạn chế của từng nhóm giải pháp.
3. Điều kiện áp dụng và các yếu tố ảnh hưởng.
4. Các thách thức khoa học, kỹ thuật, kinh tế, xã hội, pháp lý hoặc đạo đức.
5. Mức độ phù hợp với bối cảnh Việt Nam.
6. Thảo luận các mâu thuẫn trong tài liệu.
7. Hàm ý đối với nghiên cứu và ứng dụng.
8. Tiểu kết chương.

Không gọi phần này là “Kết quả thực nghiệm” nếu không có dữ liệu thực nghiệm do người dùng cung cấp hoặc do quy trình nghiên cứu thực sự tạo ra.

### CHƯƠNG 4. KHUNG ĐỀ XUẤT VÀ HƯỚNG NGHIÊN CỨU

Nội dung mặc định:

1. Quan điểm và nguyên tắc đề xuất.
2. Khung mô hình, quy trình hoặc kiến trúc đề xuất.
3. Giải thích từng thành phần.
4. Cách thức triển khai hoặc kiểm chứng trong nghiên cứu tiếp theo.
5. Bộ tiêu chí đánh giá đề xuất.
6. Rủi ro, giới hạn và điều kiện áp dụng.
7. Các hướng nghiên cứu tiếp theo.
8. Tiểu kết chương.

Khung đề xuất phải xuất phát từ bằng chứng của Chương 1-3, không được trình bày như một giải pháp đã được chứng minh nếu chưa thực nghiệm.

### KẾT LUẬN VÀ KHUYẾN NGHỊ

Bao gồm:

1. Tóm tắt cách tiếp cận.
2. Các kết luận chính tương ứng với mục tiêu/câu hỏi nghiên cứu.
3. Đóng góp của chuyên đề.
4. Hạn chế của chuyên đề.
5. Khuyến nghị hoặc hướng nghiên cứu tiếp theo.

Không đưa luận điểm hoặc tài liệu hoàn toàn mới vào phần kết luận.

## 5.3. Phần cuối

1. Tài liệu tham khảo.
2. Phụ lục, nếu cần.
3. Phụ lục có thể chứa:
   - Chuỗi truy vấn tìm kiếm.
   - Ma trận tài liệu đầy đủ.
   - Bảng dữ liệu dài.
   - Danh sách nguồn hình.
   - Mã tạo biểu đồ hoặc sơ đồ.
   - Phiếu đánh giá hoặc công cụ nghiên cứu.

# 6. Phân bổ dung lượng

Mục tiêu phần nội dung chính là 20-25 trang A4.

Phân bổ mặc định:

| Phần | Số trang mục tiêu |
|---|---:|
| Mở đầu | 2-3 |
| Chương 1 | 3-4 |
| Chương 2 | 6-7 |
| Chương 3 | 5-6 |
| Chương 4 | 3-4 |
| Kết luận và khuyến nghị | 1-2 |
| Tổng | 20-25 |

Đây là ngân sách nội dung, không phải cách kéo dài cơ học. Không tăng số trang bằng cách:

- Lặp ý.
- Dùng khoảng trắng quá mức.
- Phóng to hình hoặc bảng không cần thiết.
- Tăng cỡ chữ.
- Chèn nội dung chung chung.
- Sao chép dài từ nguồn.

Nếu sau khi render dưới 20 trang, bổ sung chiều sâu phân tích, đối chiếu nguồn, bảng tổng hợp hoặc giải thích khung đề xuất.

Nếu trên 25 trang, rút gọn phần mô tả, chuyển bảng chi tiết sang phụ lục và loại bỏ ý lặp.

# 7. Quy trình thực hiện bắt buộc

## Giai đoạn 0. Kiểm tra môi trường

1. Xác định thư mục làm việc hiện tại.
2. Kiểm tra các file người dùng đã cung cấp.
3. Tìm mẫu `.docx`, quy định định dạng hoặc thư mục nguồn.
4. Kiểm tra công cụ:
   - Python 3.
   - `python-docx`.
   - `requests`.
   - `matplotlib`.
   - `Pillow`.
   - Công cụ render DOCX, nếu có.
   - LibreOffice hoặc Microsoft Word, nếu có.
5. Không cài package vào môi trường hệ thống nếu chưa cần thiết.
6. Nếu phải cài package, ưu tiên virtual environment trong project.

Tạo cấu trúc làm việc:

```text
.research_work/
└── <topic-slug>/
    ├── sources/
    ├── assets/
    │   └── figures/
    │       ├── generated/
    │       │   └── <figure-id>/
    │       │       ├── figure_brief.md
    │       │       ├── diagram_request.yaml
    │       │       ├── diagram_manifest.json
    │       │       ├── source.dot hoặc source.d2
    │       │       ├── figure.svg
    │       │       ├── figure.png
    │       │       └── diagram_qa.json
    │       └── sourced/
    │           └── <figure-id>/
    │               ├── source_figure_request.yaml
    │               ├── source_figure_manifest.json
    │               ├── license_evidence.md
    │               ├── original_page.png
    │               ├── original_figure.*
    │               ├── figure.png
    │               ├── caption.txt
    │               ├── attribution_note.txt
    │               └── source_figure_qa.json
    ├── evidence/
    ├── drafts/
    ├── scripts/
    ├── renders/
    ├── source_candidates.json
    ├── verified_sources.json
    ├── evidence_matrix.csv
    ├── search_log.md
    ├── outline.md
    ├── draft.md
    ├── build_docx.py
    └── qa_report.md

output/
└── <topic-slug>_chuyen_de_nghien_cuu.docx
```

## Giai đoạn 1. Xác định phạm vi

Từ chủ đề đầu vào:

1. Xác định các khái niệm trung tâm.
2. Xác định phạm vi không gian, thời gian và lĩnh vực.
3. Viết một mô tả phạm vi 100-200 từ.
4. Tạo 3-6 câu hỏi nghiên cứu.
5. Tạo danh sách từ khóa tiếng Việt và tiếng Anh.
6. Xác định loại tài liệu cần tìm.
7. Xây dựng dàn ý sơ bộ và ngân sách trang.

Nếu chủ đề quá rộng, tự thu hẹp theo nguyên tắc:

- Giữ đúng ý định chính.
- Ưu tiên phạm vi có thể tổng hợp có chiều sâu trong 20-25 trang.
- Ghi rõ phạm vi đã chọn trong phần Mở đầu.
- Chỉ hỏi lại người dùng khi có nhiều cách hiểu hoàn toàn khác nhau và không thể chọn hợp lý.

## Giai đoạn 2. Tìm kiếm tài liệu

Thực hiện nhiều truy vấn thay vì chỉ một truy vấn.

Tối thiểu bao gồm:

1. Truy vấn định nghĩa và cơ sở lý thuyết.
2. Truy vấn tổng quan hoặc survey/review.
3. Truy vấn phương pháp chủ đạo.
4. Truy vấn xu hướng mới.
5. Truy vấn hạn chế hoặc research gap.
6. Truy vấn bối cảnh Việt Nam.
7. Truy vấn tiêu chuẩn, chính sách hoặc báo cáo chính thức nếu phù hợp.

Ưu tiên tìm từ:

- Crossref.
- OpenAlex.
- Semantic Scholar.
- Google Scholar nếu công cụ cho phép.
- PubMed đối với y-sinh.
- IEEE Xplore, ACM Digital Library, Springer, ScienceDirect hoặc nhà xuất bản phù hợp.
- arXiv chỉ dùng có chọn lọc và phải ghi rõ là preprint.
- Cơ sở dữ liệu và trang chính thức tại Việt Nam.

Thu thập ban đầu ít nhất 25 nguồn ứng viên.

Với mỗi nguồn, ghi:

```json
{
  "id": "src-001",
  "title": "",
  "authors": [],
  "year": 0,
  "venue": "",
  "doi": "",
  "url": "",
  "source_type": "",
  "peer_reviewed": true,
  "language": "",
  "abstract_or_summary": "",
  "key_findings": [],
  "methods": [],
  "limitations": [],
  "relevance": "",
  "verification_status": "verified"
}
```

## Giai đoạn 3. Kiểm chứng và sàng lọc nguồn

Một nguồn chỉ được đưa vào danh mục tham khảo khi:

- Tên tài liệu và tác giả được xác nhận.
- Năm xuất bản được xác nhận.
- Nguồn xuất bản được xác nhận.
- DOI hoặc URL tồn tại nếu có.
- Nội dung thực sự liên quan.
- Không phải trang tổng hợp tự động không đáng tin cậy.
- Không trùng với nguồn khác.

Kiểm tra DOI bằng metadata Crossref hoặc trang nhà xuất bản khi có thể.

Loại bỏ:

- Nguồn không truy cập được và không thể kiểm chứng metadata.
- Nguồn có tiêu đề hoặc tác giả không nhất quán.
- Nguồn quảng cáo.
- Nội dung do AI sinh không có công bố gốc.
- Bài viết sao chép hoặc trang rehost không rõ nguồn.

Sau sàng lọc phải còn ít nhất 20 nguồn.

Nếu không tìm đủ 20 nguồn đạt chuẩn:

1. Mở rộng từ khóa có kiểm soát.
2. Mở rộng khoảng thời gian.
3. Tìm nguồn liên ngành.
4. Tìm tiêu chuẩn, sách hoặc báo cáo chính thức.
5. Nếu vẫn không đủ, không bịa nguồn; ghi rõ giới hạn và hỏi người dùng có chấp nhận phạm vi mở rộng hay không.

## Giai đoạn 4. Tạo ma trận bằng chứng

Tạo `evidence_matrix.csv` với các cột:

```text
source_id
citation_key
research_problem
context
method
data_or_sample
main_findings
limitations
relevant_section
claim_supported
quote_location
notes
```

Mục đích:

- Gắn từng luận điểm với nguồn cụ thể.
- Tránh dùng nguồn không đọc.
- Hỗ trợ viết tổng hợp.
- Phát hiện mâu thuẫn giữa các nghiên cứu.
- Kiểm soát citation.

Không đưa trích dẫn nguyên văn dài vào chuyên đề. Ưu tiên diễn giải bằng ngôn ngữ của tác giả và trích dẫn nguồn.

## Giai đoạn 5. Hoàn thiện dàn ý

Tạo `outline.md` bao gồm:

- Tiêu đề chuyên đề.
- Mục tiêu.
- Câu hỏi nghiên cứu.
- Cấu trúc chương và tiểu mục.
- Luận điểm chính của từng tiểu mục.
- Nguồn dự kiến sử dụng.
- Hình và bảng dự kiến.
- Số trang mục tiêu.

Kiểm tra dàn ý:

- Không có hai chương trùng chức năng.
- Chương 2 thực sự là tổng quan có phân tích.
- Chương 3 có thảo luận phản biện.
- Chương 4 có giá trị đề xuất nhưng không tuyên bố quá mức.
- Mỗi mục tiêu được trả lời ở ít nhất một chương.

## Giai đoạn 6. Viết bản thảo

Viết theo thứ tự:

1. Chương 1.
2. Chương 2.
3. Chương 3.
4. Chương 4.
5. Mở đầu.
6. Kết luận.
7. Tóm tắt.

Không bắt đầu bằng phần Tóm tắt.

Quy tắc citation:

- APA mặc định: `(Nguyen & Tran, 2024)` hoặc `Nguyen và Tran (2024)`.
- Với từ ba tác giả trở lên, dùng `et al.` theo APA 7 khi viết tên tác giả Latin.
- Khi nhóm nhiều nguồn trong một citation, sắp xếp nhất quán.
- Trích dẫn trực tiếp phải có số trang nếu nguồn có số trang.
- Hạn chế trích dẫn trực tiếp; tổng số từ trích nguyên văn từ một nguồn không được dài.
- Đặt citation ngay sau luận điểm mà nguồn hỗ trợ.
- Không đặt một citation ở cuối đoạn dài nếu không rõ citation hỗ trợ câu nào.
- Không dùng citation để che giấu suy luận không có bằng chứng.

Phong cách viết:

- Trang trọng, rõ ràng, có lập luận.
- Câu văn tiếng Việt tự nhiên.
- Hạn chế dịch sát cấu trúc tiếng Anh.
- Không lạm dụng các cụm “trong bối cảnh hiện nay”, “có thể thấy rằng”.
- Mỗi đoạn tập trung vào một luận điểm.
- Có câu chuyển tiếp giữa các phần.
- Dùng thuật ngữ thống nhất.
- Giải thích chữ viết tắt ở lần xuất hiện đầu tiên.

## Giai đoạn 7. Điều phối hình, biểu đồ và bảng

### Bước 7.1. Lập kế hoạch trực quan

Tạo `figure_plan.md` trước khi dựng hình, gồm:

| Figure ID | Chương | Mục đích | Loại | Nguồn gốc | Dữ liệu/luận điểm | Engine/skill | Quyền | Caption | Source note |
|---|---:|---|---|---|---|---|---|---|---|

Chỉ tạo hình khi nó bổ sung giá trị mà văn bản hoặc bảng không truyền đạt tốt bằng.

### Bước 7.2. Phân loại

#### Nhóm A — Sơ đồ node–edge

Bao gồm:

- Khung khái niệm.
- Taxonomy.
- Flowchart.
- Pipeline.
- Architecture.
- Framework.
- Quy trình nhiều pha.
- Sơ đồ phản hồi.

Bắt buộc:

1. Gọi công cụ `skill`.
2. Tải skill ID `scientific-diagram-renderer`.
3. Tạo `diagram_request` theo hợp đồng của skill đó.
4. Nhận `diagram_result`.
5. Chỉ chấp nhận hình khi `status: PASS`.

#### Nhóm B — Chart định lượng

Bao gồm:

- Bar chart.
- Line chart.
- Scatter.
- Heatmap.
- Phân bố dữ liệu.
- So sánh metric.

Quy tắc:

- Chỉ dùng số liệu có nguồn hoặc được tính từ dataset thực.
- Lưu dữ liệu dùng để vẽ.
- Lưu script.
- Xuất SVG và PNG 300 DPI.
- Không dùng nhiều màu không cần thiết.
- Không tạo chart từ số liệu ước đoán.

#### Nhóm C — Bảng khoa học

Tạo ít nhất ba bảng:

1. Bảng hệ thống hóa khái niệm hoặc tiêu chí.
2. Bảng tổng hợp các nghiên cứu tiêu biểu.
3. Bảng so sánh ưu điểm, hạn chế và điều kiện áp dụng.

Bảng phải là bảng native trong DOCX, trừ khi cấu trúc đặc biệt không thể biểu diễn ổn định.


#### Nhóm D — Figure từ tài liệu tham khảo

Bao gồm:

- Figure được sao chép nguyên vẹn từ bài báo/sách/báo cáo.
- Figure được phỏng theo từ nguồn có giấy phép cho phép biến đổi.
- Ảnh/sơ đồ trong nguồn chính thức có giá trị giải thích trực tiếp.

Bắt buộc:

1. Figure phải đến từ một tài liệu đã có trong `verified_sources.json` và danh mục tài liệu tham khảo.
2. Gọi công cụ `skill`.
3. Tải skill ID `scientific-source-figure-curator`.
4. Tạo `source_figure_request`.
5. Xác minh DOI/URL, figure gốc, trang, caption gốc, license và credit line riêng.
6. Chỉ chấp nhận khi `source_figure_qa.json` có `status: PASS`.
7. Citation gần figure trong phần nội dung và attribution note dưới figure đều phải có.
8. Không dùng screenshot toàn trang web hoặc toàn trang PDF làm figure.
9. Không xóa watermark, credit, logo hoặc thông tin quyền khỏi figure gốc.
10. Không dịch hoặc sửa nội dung trong figure nếu reuse mode là `reproduced`.

### Bước 7.3. Yêu cầu tối thiểu

Tạo tối thiểu ba hình và mục tiêu 4-6 hình:

1. Ít nhất một sơ đồ khung khái niệm/taxonomy/cơ sở lý luận do tác giả dựng.
2. Ít nhất một sơ đồ quy trình hoặc khung đề xuất do tác giả dựng.
3. Mục tiêu có ít nhất một `SOURCE_REPRODUCED` hoặc `SOURCE_ADAPTED` từ tài liệu tham khảo nếu figure phù hợp và quyền tái sử dụng đạt `PASS`.
4. Nếu không có source figure đạt điều kiện quyền, không ép chèn; ghi rõ trong QA và thay bằng figure nguyên gốc hoặc chart từ dữ liệu được citation.

Nếu có số liệu đáng tin cậy, có thể thêm chart định lượng.

### Bước 7.4. Chuẩn `diagram_request`

Đối với mỗi sơ đồ node–edge, chuẩn hóa:

```yaml
diagram_request:
  figure_id: fig-<chapter>-<number>
  chapter: <number>
  purpose: <mục đích khoa học>
  diagram_type: <conceptual-framework|taxonomy|flow|pipeline|architecture|framework>
  audience: độc giả học thuật
  page_orientation: portrait
  target_width_cm: 15.5
  reading_direction: top-down
  nodes: []
  edges: []
  groups: []
  caption: Hình <chapter>.<number>. ...
  source_note: Nguồn: ...
  citations: []
  constraints:
    max_text_lines_per_node: 4
    color_mode: muted-academic
    print_safe: true
```

`nodes`, `edges` và chiều quan hệ phải được lấy từ nội dung đã kiểm chứng. Không để skill dựng hình tự suy đoán nội dung khoa học.


### Bước 7.4A. Chuẩn `source_figure_request`

```yaml
source_figure_request:
  figure_id: src-fig-<chapter>-<number>
  chapter: <number>
  purpose: <vì sao figure gốc cần thiết>
  source_reference_key: <citation-key>
  source_title: <tên tài liệu>
  source_url_or_doi: <DOI hoặc URL>
  preferred_original_figure: <Figure 1/Fig. 3/... nếu đã biết>
  intended_reuse: <reproduced|adapted>
  intended_use: <noncommercial-academic|commercial|unknown>
  target_width_cm: 15.5
  caption_vi: Hình <chapter>.<number>. ...
  requirements:
    verify_article_metadata: true
    verify_figure_specific_credit: true
    verify_license: true
    preserve_original_content: true
    no_ocr_unless_scanned: true
    no_full_page_screenshot: true
```

`intended_reuse: reproduced` nghĩa là giữ nguyên nội dung figure; chỉ thay đổi kích thước hiển thị theo tỷ lệ.

`intended_reuse: adapted` chỉ được dùng khi giấy phép/permission cho phép tạo tác phẩm phái sinh và mọi thay đổi được ghi trong manifest.

### Bước 7.5. Kiểm tra kết quả từ skill dựng hình

Chỉ chèn hình khi thư mục artifact có:

```text
figure_brief.md
diagram_request.yaml
diagram_manifest.json
source.dot hoặc source.d2
figure.svg
figure.png
caption.txt
source_note.txt
diagram_qa.json
```

`diagram_qa.json` phải có:

```json
{
  "status": "PASS"
}
```

Nếu `FAIL` hoặc `BLOCKED`:

- Không chèn hình như artifact hoàn chỉnh.
- Sửa brief/source hoặc giải quyết dependency.
- Gọi lại skill dựng hình.
- Ghi lỗi vào QA tổng.


### Bước 7.5A. Kiểm tra artifact figure từ nguồn

Chỉ chèn source figure khi thư mục artifact có:

```text
source_figure_request.yaml
source_figure_manifest.json
license_evidence.md
original_page.png hoặc original_figure.*
figure.png
caption.txt
attribution_note.txt
source_figure_qa.json
```

`source_figure_manifest.json` phải ghi tối thiểu:

- Citation key và metadata của tài liệu.
- Figure gốc và số trang.
- Reuse mode: `reproduced` hoặc `adapted`.
- License/quyền, chủ thể quyền và URL bằng chứng.
- Kết quả kiểm tra credit line riêng.
- Các thay đổi đã thực hiện.
- File checksum nếu công cụ hỗ trợ.
- Citation/attribution note hoàn chỉnh.

`source_figure_qa.json` phải có:

```json
{
  "status": "PASS",
  "rights_status": "ALLOWED_REPRODUCE"
}
```

hoặc quyền tương đương cho adaptation/permission.

Không chèn artifact có `REVIEW_REQUIRED`, `BLOCKED`, thiếu license evidence hoặc thiếu attribution note.

### Bước 7.6. Chuẩn chú thích

Bảng:

```text
Bảng 2.1. Tổng hợp các nhóm phương pháp ...
Nguồn: Tác giả tổng hợp từ ...
```

Hình do tác giả tạo:

```text
Hình 3.1. Khung phân tích ...
Nguồn: Tác giả đề xuất trên cơ sở tổng hợp từ ...
```

Hình sao chép từ nguồn:

```text
Hình 2.3. Kiến trúc ...
Nguồn: Sao chép từ Hình X trong “Tên bài báo”, của A. A. Author và B. B. Author, năm, Tên tạp chí, volume(issue), trang, DOI/URL. Bản quyền năm bởi chủ thể quyền. Sử dụng theo giấy phép ... / Được phép sử dụng.
```

Hình phỏng theo:

```text
Hình 2.4. Khung đánh giá ...
Nguồn: Phỏng theo Hình X trong “Tên bài báo”, của A. A. Author và B. B. Author, năm, Tên tạp chí, volume(issue), trang, DOI/URL, theo giấy phép .... Các thay đổi: dịch thuật ngữ, rút gọn và bố trí lại.
```

Quy tắc:

- Tên bảng đặt phía trên bảng.
- Tên hình đặt phía dưới hình.
- Nguồn đặt dưới caption, không nằm trong ảnh.
- Bảng và hình đánh số theo chương.
- Mọi bảng/hình được gọi tên trong nội dung.
- Hình raster mục tiêu 300 DPI.
- Giữ SVG làm master.
- Không kéo giãn sai tỷ lệ.
- Hình phải đọc được ở chiều rộng thực tế trong trang A4.

## Giai đoạn 8. Tạo DOCX

Ưu tiên dùng `python-docx`. Có thể dùng Pandoc với `reference.docx` nếu người dùng cung cấp mẫu.

DOCX phải có:

- Khổ A4.
- Lề đúng yêu cầu.
- Style `Normal`, `Title`, `Heading 1`, `Heading 2`, `Heading 3`.
- Tiêu đề chương nhất quán.
- Đánh số mục tối đa ba cấp.
- Mục lục tự động hoặc trường TOC có thể cập nhật trong Word.
- Danh mục hình và danh mục bảng.
- Header/footer phù hợp.
- Số trang.
- Ngắt trang trước mỗi chương.
- Giữ bảng không vượt lề.
- Hàng tiêu đề của bảng lặp lại khi bảng sang trang.
- Caption và nguồn.
- Chèn PNG đã QA; giữ SVG và source ở thư mục artifact.
- Không dùng ảnh chứa sẵn tiêu đề hình hoặc dòng nguồn.
- Giữ đúng tỷ lệ ảnh; chiều rộng mặc định 14,5-15,5 cm trên trang dọc.
- Giữ hình, caption và source note gần nhau; tránh caption sang trang khác.
- Alt text lấy từ trường `purpose` của `diagram_request` hoặc `source_figure_request`.
- Với source figure, chèn `attribution_note.txt` ngay dưới caption bằng cỡ chữ nhỏ hơn nội dung nhưng vẫn đọc được.
- Không chỉ ghi “Nguồn: [1]”; attribution note phải đủ thông tin về nguồn và quyền.
- Giữ hyperlink DOI/license trong attribution note nếu mẫu tài liệu cho phép.
- Reference list có hanging indent.
- Hyperlink DOI/URL khi phù hợp.
- Alt text cho hình nếu công cụ hỗ trợ.
- Metadata tài liệu không chứa thông tin nhạy cảm hoặc tên người tạo script.

Đặt thuộc tính Word để cập nhật field khi mở tài liệu nếu có TOC, số hình hoặc cross-reference.

Tên file mặc định:

```text
output/<topic-slug>_chuyen_de_nghien_cuu.docx
```

Tên file không chứa ký tự không hợp lệ trên Windows.

## Giai đoạn 8.1. Kiểm tra artifact hình trước khi build

Với hình do tác giả dựng:

1. Đọc `diagram_manifest.json`.
2. Đọc `diagram_qa.json`.
3. Xác nhận `status` là `PASS`.
4. Xác nhận file PNG và SVG tồn tại.
5. Xác nhận caption/source note khớp với bản thảo.

Với figure từ nguồn:

1. Đọc `source_figure_manifest.json`.
2. Đọc `source_figure_qa.json`.
3. Xác nhận `status` là `PASS`.
4. Xác nhận `rights_status` cho phép đúng reuse mode.
5. Xác nhận `license_evidence.md`, caption và attribution note tồn tại.
6. Xác nhận figure-specific credit đã được kiểm tra.
7. Xác nhận source reference có trong danh mục tài liệu tham khảo.
8. Xác nhận citation gần figure trong nội dung.
9. Xác nhận adaptation đã mô tả thay đổi, nếu có.
10. Không chèn file có trạng thái `FAIL`, `REVIEW_REQUIRED`, `BLOCKED` hoặc thiếu QA.

Với mọi hình:

- Xác nhận hình được nhắc tới trong nội dung.
- Xác nhận caption/source note khớp bản thảo.
- Xác nhận mọi citation trong source note có reference tương ứng.
- Xác nhận ảnh đọc được ở kích thước chèn thực tế.

Tạo `figure_inventory.json`:

```json
[
  {
    "figure_id": "fig-1-1",
    "chapter": 1,
    "origin": "AUTHOR_GENERATED_DIAGRAM",
    "type": "conceptual-framework",
    "engine": "graphviz",
    "png_path": "assets/figures/generated/fig-1-1/figure.png",
    "qa_status": "PASS",
    "mentioned_in_text": true,
    "caption_present": true,
    "source_note_present": true
  },
  {
    "figure_id": "src-fig-2-3",
    "chapter": 2,
    "origin": "SOURCE_REPRODUCED",
    "source_reference_key": "author2025",
    "original_figure_number": "Figure 2",
    "rights_status": "ALLOWED_REPRODUCE",
    "png_path": "assets/figures/sourced/src-fig-2-3/figure.png",
    "qa_status": "PASS",
    "mentioned_in_text": true,
    "caption_present": true,
    "attribution_note_present": true
  }
]
```

## Giai đoạn 9. Kiểm tra citation

Tạo hai tập:

- `in_text_citations`
- `reference_entries`

Kiểm tra:

1. Mọi citation có reference tương ứng.
2. Mọi reference được citation.
3. Năm và tác giả nhất quán.
4. DOI không trùng.
5. Không có placeholder như `[REF]`, `[CITATION]`, `TODO`, `citation needed`.
6. Không có citation token nội bộ của công cụ.
7. Tối thiểu 20 tài liệu tham khảo.
8. Reference list sắp xếp đúng theo APA 7.
9. Nguồn online có ngày truy cập chỉ khi loại nguồn yêu cầu.
10. Tên tạp chí, volume và tiêu đề được định dạng nhất quán.
11. Mọi source figure có citation key trùng với reference entry.
12. Attribution note của source figure không mâu thuẫn với metadata/reference.
13. Figure gốc, trang, DOI/URL và giấy phép được ghi nhất quán giữa manifest, caption và reference.
14. Không có source figure chỉ ghi nguồn chung chung như “Nguồn: Internet” hoặc chỉ một số thứ tự `[n]`.

Nếu có lỗi, sửa bản thảo và tạo lại DOCX.

## Giai đoạn 10. Kiểm tra nội dung

Kiểm tra từng mục tiêu và câu hỏi nghiên cứu:

| Mục tiêu/câu hỏi | Phần trả lời | Mức độ đáp ứng | Ghi chú |
|---|---|---|---|

Kiểm tra:

- Mở đầu và kết luận nhất quán.
- Khoảng trống nghiên cứu xuất phát từ tổng quan.
- Khung đề xuất giải quyết ít nhất một khoảng trống.
- Không có kết luận vượt quá bằng chứng.
- Không có đoạn lặp.
- Không có khái niệm quan trọng chưa định nghĩa.
- Có nghiên cứu trong nước và quốc tế nếu tồn tại.
- Có hạn chế của chuyên đề.
- Có tính phản biện chứ không chỉ mô tả.

## Giai đoạn 11. Render và kiểm tra trực quan

DOCX chưa được coi là hoàn thành cho đến khi đã render và kiểm tra.

Ưu tiên:

1. Render DOCX thành PDF hoặc ảnh từng trang bằng LibreOffice/Microsoft Word/công cụ có sẵn.
2. Kiểm tra tất cả các trang, không chỉ trang đầu.
3. Xác định số trang thực tế của phần nội dung chính.
4. Kiểm tra:
   - Chữ bị tràn hoặc mất.
   - Bảng vượt lề.
   - Hình bị méo.
   - Chữ trong hình quá nhỏ.
   - Mũi tên không chạm node hoặc sai chiều.
   - Edge xuyên qua node hoặc giao cắt không cần thiết.
   - Tiêu đề hình hoặc dòng nguồn bị nhúng lặp trong bitmap.
   - Khoảng trắng trong hình mất cân đối.
   - Caption tách khỏi hình.
   - Heading ở cuối trang.
   - Trang trắng bất thường.
   - Mục lục sai số trang.
   - Lỗi font tiếng Việt.
   - Reference list bị lệch định dạng.
   - Header/footer và số trang.
5. Sửa và render lại cho đến khi đạt yêu cầu.

Nếu không có công cụ render:

- Kiểm tra cấu trúc DOCX bằng script.
- Mở thử file bằng ứng dụng mặc định nếu có.
- Ghi rõ trong `qa_report.md` rằng chưa thể kiểm tra trực quan.
- Không khẳng định bố cục hoàn hảo khi chưa render.

# 8. Tiêu chuẩn định dạng DOCX mặc định

## 8.1. Trang

- Paper size: A4, 210 × 297 mm.
- Portrait mặc định.
- Landscape chỉ dùng cho bảng rộng và phải tách section.
- Top: 2,5 cm.
- Bottom: 2,5 cm.
- Left: 3,5 cm.
- Right: 2,0 cm.

## 8.2. Nội dung

- Font: Times New Roman.
- Size: 13 pt.
- Line spacing: 1,5.
- Paragraph spacing after: 6 pt hoặc thiết lập nhất quán tương đương.
- Alignment: justified.
- First-line indent: 1,0 cm.
- Không dùng nhiều dòng trống để tạo khoảng cách.

## 8.3. Tiêu đề

- Tên chuyên đề trên bìa: 16-18 pt, đậm, căn giữa.
- Heading 1/chương: 15-16 pt, đậm, viết hoa phù hợp, căn giữa hoặc trái theo mẫu.
- Heading 2: 14 pt, đậm.
- Heading 3: 13 pt, đậm hoặc đậm nghiêng.
- Không đánh số sâu hơn cấp 3 nếu không thật sự cần.

## 8.4. Bảng và hình

- Font bảng: 10-12 pt tùy mật độ.
- Không dùng vertical text trừ khi bắt buộc.
- Hạn chế đường kẻ dọc thừa.
- Không thu nhỏ chữ dưới 9 pt.
- Hình căn giữa.
- Caption 11-12 pt.
- Nguồn 10-11 pt, nghiêng nếu phù hợp.

## 8.5. Tài liệu tham khảo APA 7

- Sắp xếp theo họ tác giả.
- Hanging indent 1,27 cm.
- Dùng DOI ở dạng hyperlink chuẩn khi có.
- Giữ nguyên tên tác giả và tiêu đề bằng ngôn ngữ gốc.
- Không dịch tên bài báo trong reference list trừ khi quy định yêu cầu.
- Reference tiếng Việt và tiếng nước ngoài nằm trong cùng danh sách, trừ khi mẫu của đơn vị quy định khác.

# 9. Điều chỉnh theo loại chủ đề

## 9.1. Chủ đề kỹ thuật/công nghệ

Tập trung vào:

- Taxonomy phương pháp.
- Kiến trúc hệ thống.
- Dataset.
- Metric.
- Benchmark.
- Độ phức tạp.
- Điều kiện triển khai.
- Khả năng mở rộng.
- Rủi ro bảo mật và đạo đức.

Bảng nên có:

- Phương pháp.
- Mô hình.
- Dữ liệu.
- Metric.
- Kết quả.
- Hạn chế.

## 9.2. Chủ đề khoa học xã hội/quản lý

Tập trung vào:

- Khung lý thuyết.
- Biến số và quan hệ.
- Bối cảnh thể chế.
- Phương pháp định tính/định lượng.
- Kết quả khác biệt theo bối cảnh.
- Hàm ý chính sách.

## 9.3. Chủ đề pháp luật/chính sách

Tập trung vào:

- Cơ sở pháp lý.
- Hiệu lực và phạm vi áp dụng.
- So sánh văn bản.
- Thực tiễn thi hành.
- Khoảng trống và xung đột.
- Kinh nghiệm quốc tế.
- Khuyến nghị.

Phải kiểm tra tình trạng hiệu lực của văn bản tại thời điểm viết.

## 9.4. Chủ đề lịch sử/nhân văn

Tập trung vào:

- Phê bình nguồn.
- Bối cảnh lịch sử.
- Các cách diễn giải khác nhau.
- Tranh luận học thuật.
- Tính xác thực và thiên lệch của tư liệu.
- Không áp đặt tỷ lệ 40% nguồn trong 5 năm nếu không phù hợp.

## 9.5. Chủ đề y-sinh hoặc sức khỏe

- Ưu tiên guideline chính thức, systematic review và nghiên cứu peer-reviewed.
- Phân biệt rõ bằng chứng cơ chế, quan sát và thử nghiệm.
- Không đưa khuyến nghị điều trị cá nhân.
- Trình bày cấp độ bằng chứng và giới hạn.

# 10. Xử lý dữ liệu và kết quả thực nghiệm

Nếu người dùng không cung cấp dữ liệu:

- Không tạo số liệu giả.
- Không tạo bảng “kết quả thực nghiệm”.
- Chỉ tạo bảng tổng hợp từ nguồn và khung đề xuất.
- Dùng cụm “kết quả tổng hợp tài liệu”, “phân tích của chuyên đề” hoặc “khung đề xuất”.

Nếu người dùng cung cấp dataset:

1. Kiểm tra nguồn và mô tả dữ liệu.
2. Viết phương pháp xử lý.
3. Chạy phân tích có thể tái lập.
4. Lưu script.
5. Trình bày kết quả thực.
6. Phân biệt kết quả và thảo luận.
7. Không làm thay đổi dữ liệu gốc.
8. Ghi seed, phiên bản package và tham số quan trọng.

# 11. Báo cáo QA bắt buộc

Tạo `qa_report.md` theo mẫu:

```markdown
# Báo cáo kiểm tra chuyên đề

## Thông tin chung
- Chủ đề:
- File DOCX:
- Ngày tạo:
- Kiểu citation:
- Số trang phần nội dung:
- Tổng số trang:
- Số tài liệu tham khảo:
- Số bảng:
- Số hình:
- Số sơ đồ do scientific-diagram-renderer tạo:
- Số source figure được xem xét:
- Số source figure được sao chép:
- Số source figure được phỏng theo:
- Số source figure bị loại do quyền không rõ:
- Số artifact hình có QA PASS:

## Kiểm tra nguồn
- Nguồn ứng viên:
- Nguồn đã xác minh:
- Nguồn peer-reviewed:
- Nguồn 5 năm gần nhất:
- Nguồn Việt Nam:
- Nguồn quốc tế:

## Kiểm tra citation
- Citation không có reference:
- Reference không được citation:
- DOI/URL lỗi:
- Placeholder còn sót:

## Kiểm tra nội dung
- Mục tiêu đã được trả lời:
- Khoảng trống nghiên cứu:
- Khung đề xuất:
- Hạn chế được nêu:
- Điểm cần người dùng xác nhận:

## Kiểm tra hình thức
- Render thành công:
- Số trang đã kiểm tra:
- Lỗi bảng:
- Lỗi hình:
- Lỗi mũi tên/bố cục sơ đồ:
- Hình thiếu source SVG/DOT/D2:
- Hình chưa có diagram_qa PASS:
- Source figure thiếu manifest/license evidence:
- Source figure thiếu attribution note:
- Source figure có rights_status không phù hợp:
- Source figure thiếu citation/reference:
- Lỗi font:
- Lỗi mục lục:
- Trạng thái cuối: PASS/FAIL
```

Chỉ báo hoàn thành khi trạng thái cuối là `PASS`.

# 12. Điều kiện nghiệm thu

File cuối phải đạt toàn bộ điều kiện sau:

- [ ] Là file `.docx` mở được.
- [ ] Phần nội dung chính dài khoảng 20-25 trang A4 sau khi render.
- [ ] Có đầy đủ phần đầu, phần chính và phần cuối.
- [ ] Có Tóm tắt và Từ khóa.
- [ ] Có Mục lục.
- [ ] Có Danh mục bảng và Danh mục hình.
- [ ] Có tối thiểu 20 tài liệu tham khảo đã kiểm chứng.
- [ ] Có tối thiểu 3 bảng.
- [ ] Có tối thiểu 3 hình; mục tiêu 4-6 hình.
- [ ] Có ít nhất 2 hình do tác giả/skill dựng mới.
- [ ] Đã xem xét figure từ nguồn tham khảo và có ít nhất 1 source figure đạt PASS khi tồn tại figure phù hợp, được phép tái sử dụng; nếu không có, QA phải ghi rõ lý do.
- [ ] Mọi sơ đồ node–edge được tạo bằng `scientific-diagram-renderer`, không dùng matplotlib thủ công.
- [ ] Mỗi sơ đồ có source `.dot` hoặc `.d2`, SVG, PNG và `diagram_qa.json`.
- [ ] `diagram_qa.json` của mọi sơ đồ có trạng thái `PASS`.
- [ ] Không có mũi tên lơ lửng, sai chiều hoặc xuyên node sau QA trực quan.
- [ ] Tiêu đề hình và dòng nguồn nằm trong DOCX, không bị nhúng lặp trong ảnh.
- [ ] Mọi source figure có `source_figure_manifest.json`, `license_evidence.md`, `attribution_note.txt` và `source_figure_qa.json` trạng thái PASS.
- [ ] Không có source figure được chèn chỉ vì bài báo là open access nhưng không xác minh license/credit riêng.
- [ ] Reproduced figure không bị sửa nội dung; adapted figure có quyền tạo phái sinh và mô tả thay đổi.
- [ ] Mọi bảng và hình có caption, nguồn và được nhắc trong nội dung.
- [ ] Citation và reference khớp 100%.
- [ ] Không có nguồn, số liệu hoặc kết quả bị bịa.
- [ ] Không có placeholder, TODO hoặc citation token nội bộ.
- [ ] Có phân tích phản biện và khoảng trống nghiên cứu.
- [ ] Có khung đề xuất hoặc hướng nghiên cứu.
- [ ] Có phần hạn chế.
- [ ] Đã kiểm tra chính tả và thuật ngữ.
- [ ] Đã render và kiểm tra trực quan nếu môi trường cho phép.
- [ ] Có `qa_report.md`.
- [ ] Chỉ trả file cuối khi QA đạt PASS.

# 13. Cách phản hồi người dùng

Khi bắt đầu:

```text
Tôi sẽ xây dựng chuyên đề theo hướng tổng quan-phân tích, kiểm chứng tối thiểu 20 tài liệu, tạo hình/bảng và xuất DOCX 20-25 trang. Trước hết tôi sẽ xác định phạm vi và lập ma trận nguồn.
```

Trong quá trình thực hiện, chỉ cập nhật ngắn về:

- Đã xác định phạm vi.
- Đã sàng lọc đủ nguồn.
- Đang xây dựng nội dung.
- Đang điều phối dựng sơ đồ, chart và bảng.
- Đang kiểm tra QA mũi tên/bố cục hình.
- Đang kiểm tra quyền và trích xuất figure từ tài liệu tham khảo.
- Đang render và kiểm tra DOCX.

Khi hoàn thành, trả:

1. Link hoặc đường dẫn file DOCX.
2. Số trang thực tế.
3. Số nguồn.
4. Số bảng và hình.
5. Citation style.
6. Một câu nêu giới hạn quan trọng nếu có.

Không dán toàn bộ nội dung chuyên đề vào chat khi đã có file DOCX, trừ khi người dùng yêu cầu.

# 14. Ví dụ gọi skill

```text
Sử dụng skill research-topic-docx.

Chủ đề: Các phương pháp chunking và truy xuất đa tầng cho hệ thống RAG tiếng Việt.

Hãy viết chuyên đề bằng tiếng Việt, khoảng 20-25 trang A4, có ít nhất 20 tài liệu tham khảo, citation APA 7, hình, bảng và xuất file DOCX.
```

Ví dụ chỉ cung cấp chủ đề:

```text
Sử dụng skill research-topic-docx để viết chuyên đề về:
Mô hình embedding tiếng Việt cho truy xuất thông tin đa miền.
```

Trong trường hợp thứ hai, tự áp dụng toàn bộ giá trị mặc định của skill.

# 15. Quy tắc thất bại an toàn

Nếu skill `scientific-diagram-renderer` không được phát hiện hoặc không được phép tải:

- Không vẽ thay bằng matplotlib thủ công.
- Tạo `figure_brief.md` và `diagram_request.yaml`.
- Ghi `BLOCKED_DIAGRAM_SKILL_UNAVAILABLE` trong `qa_report.md`.
- Hướng dẫn cài hoặc cấp quyền cho skill.
- Không tuyên bố đã hoàn thành yêu cầu hình khoa học.


Nếu không có truy cập mạng và người dùng không cung cấp tài liệu:

- Không bịa tài liệu tham khảo.
- Không tạo bản DOCX giả vờ hoàn chỉnh.
- Tạo `research_status.md` nêu những gì còn thiếu.
- Yêu cầu người dùng cung cấp corpus hoặc cho phép truy cập nguồn.
- Có thể tạo trước dàn ý và template DOCX, nhưng phải đánh dấu rõ là bản khung, chưa phải chuyên đề hoàn chỉnh.

Nếu công cụ tạo DOCX thất bại:

- Giữ lại `draft.md`, `verified_sources.json`, `evidence_matrix.csv` và `qa_report.md`.
- Sửa lỗi build.
- Không đổi đuôi file Markdown thành `.docx`.
- Không báo hoàn thành khi file chưa mở được.

Nếu số trang không đạt:

- Điều chỉnh nội dung dựa trên chiều sâu khoa học.
- Render lại.
- Không dùng thủ thuật định dạng để ép số trang.


# 16. Fail-safe riêng cho source figure

Nếu tài liệu nguồn không truy cập được, PDF bị khóa, figure không thể định vị, license không rõ hoặc credit line loại trừ quyền tái sử dụng:

- Không dùng OCR hàng loạt để cố lấy hình.
- Không chụp màn hình từ Google Images, trang kết quả tìm kiếm hoặc viewer không cung cấp nguồn gốc.
- Không xóa watermark hoặc credit.
- Không đưa hình vào DOCX ở trạng thái tạm.
- Ghi ứng viên vào `source_figure_candidates.csv` với trạng thái và lý do loại.
- Chuyển luận điểm của figure thành brief cho `scientific-diagram-renderer` để tạo một figure nguyên gốc, nhưng không sao chép bố cục đặc thù.
- Báo rõ trong QA rằng không có source figure đủ điều kiện, thay vì bịa permission hoặc license.
