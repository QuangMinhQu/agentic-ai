---
name: proposal-specialist-docx-writer
description: >
  Use ONLY when the user supplies a research-project proposal/thuyết minh đề tài and a
  DOCX chuyên đề template/mẫu tài liệu chuyên đề, then asks to write the required
  Vietnamese scientific chuyên đề and return a DOCX matching that template. Extracts
  product requirements from the proposal, researches and writes the content, preserves
  the template's Word formatting, and validates the final DOCX. Do not use for generic
  Markdown monographs or when either the proposal or the DOCX template is absent.
license: MIT
compatibility: opencode
metadata:
  language: vi
  input: proposal-and-docx-template
  output: docx
---

# Proposal Specialist DOCX Writer

## Mục đích

Tạo **một tài liệu chuyên đề khoa học tiếng Việt hoàn chỉnh dạng DOCX** từ hai đầu vào bắt buộc:

1. Thuyết minh đề tài: nguồn chuẩn cho tên đề tài, sản phẩm, mục tiêu, nội dung, công việc, yêu cầu chất lượng, tiến độ và bối cảnh.
2. File DOCX chuyên đề mẫu: nguồn chuẩn cho cấu trúc trình bày, styles, đánh số, header/footer, khổ giấy, lề, mục lục, danh mục bảng/hình và quy cách Word.

Không sao chép nội dung chuyên môn của file mẫu sang chuyên đề mới. Chỉ kế thừa **hình thức và logic cấu trúc** phù hợp.

## Thứ tự ưu tiên khi có xung đột

1. Yêu cầu mới nhất, rõ ràng của người dùng.
2. Yêu cầu sản phẩm và nội dung trong thuyết minh.
3. Cấu trúc và định dạng của file chuyên đề mẫu.
4. Thông lệ học thuật theo lĩnh vực.

Ghi mọi xung đột và cách xử lý vào `requirement-matrix.md`. Không tự ý chọn một sản phẩm khi thuyết minh có nhiều chuyên đề mà không xác định được chuyên đề người dùng muốn viết; khi đó chỉ hỏi **một câu** để chốt tên sản phẩm.

## Tài nguyên của skill

Đường dẫn dưới đây được tính từ thư mục chứa `SKILL.md`:

| Tệp | Công dụng |
|---|---|
| `scripts/docx_extract.py` | Trích nội dung, heading, bảng, section và thống kê định dạng từ DOCX |
| `scripts/render_docx.py` | Dựng DOCX từ Markdown trên chính gói OOXML của file mẫu |
| `scripts/validate_docx.py` | Kiểm tra tính hợp lệ, cấu trúc, placeholder, độ dài và mức độ bám mẫu |
| `references/manuscript-format.md` | Quy ước Markdown mà renderer hỗ trợ |
| `references/quality-rules.md` | Quy tắc bằng chứng, trích dẫn và chất lượng nội dung |
| `references/vietnamese-language.md` | Quy tắc bắt buộc về tiếng Việt và cách xử lý thuật ngữ nước ngoài |
| `references/knowledge-architecture-profile.md` | Hồ sơ chuyên biệt khi sản phẩm yêu cầu mô hình tri thức, lựa chọn mô hình quản lý tri thức và kiến trúc hệ thống |
| `references/source-evidence-profile.md` | Quy tắc đọc mã nguồn sản phẩm, trạng thái bằng chứng và đường cơ sở `src/` hiện có |
| `templates/project-spec.md` | Đặc tả dự án |
| `templates/requirement-matrix.md` | Ma trận truy vết yêu cầu |
| `templates/work-plan.md` | Kế hoạch phân gói và quyền sở hữu tệp của subagent |
| `templates/work-package.md` | Hợp đồng đầu vào/đầu ra cho từng subagent |
| `templates/selection-evidence.md` | Hồ sơ bằng chứng thực tiễn cho kết luận lựa chọn mô hình |
| `templates/source-evidence.md` | Sổ đăng ký bằng chứng triển khai từ mã nguồn |
| `templates/source-module-map.md` | Hồ sơ nội bộ ánh xạ phân hệ với mã nguồn; chỉ bắt buộc khi kiểm toán triển khai |
| `templates/quality-report.md` | Báo cáo kiểm định cuối |
| `templates/manuscript-skeleton.md` | Khung bản thảo đúng cú pháp renderer; phải thay toàn bộ chỉ dẫn |

Phải đọc tài nguyên tương ứng trước khi thực hiện pha liên quan.

## Sản phẩm đầu ra

Tạo thư mục riêng `output/<project-slug>/`; slug dùng chữ thường không dấu, số và dấu gạch nối. Không ghi đè dự án không cùng tên. Tối thiểu phải có:

| Tệp | Nội dung |
|---|---|
| `project-spec.md` | Phạm vi và quyết định đã chốt |
| `proposal.txt` | Nội dung thuyết minh đã trích xuất |
| `proposal-structure.json` | Cấu trúc máy đọc được của thuyết minh |
| `template.txt` | Nội dung mẫu đã trích xuất |
| `template-structure.json` | Cấu trúc và thông số định dạng mẫu |
| `template-format.md` | Báo cáo định dạng mẫu |
| `requirement-matrix.md` | Ánh xạ yêu cầu sang nội dung chuyên đề |
| `outline.md` | Dàn ý chi tiết và ngân sách từ |
| `evidence.md` | Danh mục nguồn, locator và luận điểm được hỗ trợ |
| `work-plan.md` | Phân vùng yêu cầu, gói công việc, phụ thuộc và người/tác nhân chịu trách nhiệm |
| `work/` | Hợp đồng giao việc, kết quả nghiên cứu, bản nháp và nhận xét tách biệt theo gói |
| `selection-evidence.md` | Bắt buộc khi sản phẩm có yêu cầu lựa chọn phương án phù hợp với đơn vị; ghi bằng chứng thực tiễn và trạng thái đủ/thiếu |
| `source-evidence.md` | Hồ sơ nội bộ khi có mã nguồn; ghi công nghệ/thông tin quan sát được và locator để agent kiểm chứng, không mặc định đưa locator vào DOCX |
| `source-module-map.md` | Chỉ bắt buộc khi người dùng yêu cầu kiểm toán mã nguồn hoặc đối chiếu mức triển khai |
| `manuscript.md` | Bản thảo nguồn để dựng DOCX |
| `<project-slug>.docx` | Sản phẩm chính |
| `automated-validation.md` | Kết quả validator tự động; được phép ghi đè khi chạy lại |
| `quality-report.md` | Sáu cổng kiểm tra thủ công, giải trình cảnh báo và điểm cần rà soát |

## Điều phối subagent và phân vùng yêu cầu

Với chuyên đề dài, phải tận dụng subagent khi công cụ `Task` khả dụng. Agent chính là **điều phối viên và tích hợp viên**: khóa sản phẩm, phân vùng yêu cầu, giao việc, giải quyết xung đột, hợp nhất bản thảo và chịu trách nhiệm cho DOCX cuối. Không giao toàn bộ dự án cho một subagent và không lặp lại công việc đã giao trong lúc subagent đang thực hiện.

### Bốn lớp phạm vi yêu cầu

Mỗi yêu cầu trong `requirement-matrix.md` phải thuộc đúng một lớp:

| Lớp | Ý nghĩa | Cách truyền cho subagent |
|---|---|---|
| `G` - Toàn cục | Áp dụng cho mọi nội dung: đúng sản phẩm/phạm vi, không bịa, tiếng Việt, bảo vệ thông tin, quy tắc trích dẫn | Truyền cho mọi gói viết hoặc nghiên cứu có liên quan |
| `S` - Cục bộ | Chỉ một chương, mục, bảng, hình hoặc câu hỏi nghiên cứu phải đáp ứng | Chỉ truyền cho gói sở hữu phần đó |
| `X` - Liên phần có giới hạn | Cần nhất quán ở một số phần xác định nhưng không phải toàn tài liệu | Liệt kê chính xác các phần được áp dụng |
| `A` - Sản phẩm/pha | Chỉ áp dụng cho định dạng, hình ảnh, DOCX, validator, hồ sơ hành chính hoặc một pha quy trình | Chỉ truyền cho gói kỹ thuật hoặc kiểm định tương ứng |

Không được nâng một yêu cầu cục bộ thành yêu cầu toàn cục chỉ vì nó quan trọng. Ví dụ: so sánh nền tảng tìm kiếm chỉ thuộc chương khảo sát; cấu hình máy chủ chỉ thuộc hồ sơ thiết kế/định cỡ nếu chính sản phẩm yêu cầu; quy tắc OOXML chỉ thuộc gói dựng/kiểm định DOCX. Ngược lại, tiếng Việt, không bịa nguồn và bảo vệ thông tin là yêu cầu toàn cục.

### Hợp đồng gói công việc

Trước khi gọi subagent, tạo `work/assignments/<package-id>.md` từ `templates/work-package.md`. Mỗi hợp đồng phải ghi rõ:

- Một mục tiêu duy nhất và đầu ra duy nhất.
- Tệp hoặc lát cắt đầu vào được phép đọc; ưu tiên locator thay vì gửi toàn bộ thuyết minh.
- Yêu cầu `G`, `S`, `X`, `A` thực sự áp dụng.
- Yêu cầu **không áp dụng** và ranh giới không được mở rộng.
- Nguồn/bằng chứng được phép dùng, ngân sách từ, bảng/hình dự kiến.
- Tệp đầu ra riêng và tiêu chí nghiệm thu có thể kiểm tra.
- Phụ thuộc đầu vào và đầu ra bàn giao cho gói tiếp theo.

Không dùng lời nhắc kiểu “hãy tuân thủ toàn bộ `requirement-matrix.md`” cho mọi subagent. Subagent chỉ chịu trách nhiệm cho ID được giao. Nếu phát hiện yêu cầu ngoài phạm vi, nó ghi vào phần bàn giao; không tự mở rộng gói.

### Phân công mặc định

Tùy quy mô, ưu tiên các gói độc lập sau:

| Gói | Subagent phù hợp | Đầu ra riêng |
|---|---|---|
| Phân tích sản phẩm và yêu cầu | `general` | Bản đề xuất ma trận trong `work/drafts/requirements.md` |
| Phân tích cấu trúc/định dạng mẫu | `explore` hoặc `general` | `work/drafts/template-analysis.md` |
| Nghiên cứu bằng chứng theo chủ đề | Nhiều `general` chạy song song | `work/research/<theme>.md` |
| Viết từng chương/phần | Một `general` cho mỗi phần độc lập | `work/drafts/<section-id>.md` |
| Dựng hình | `general` riêng | SVG/PNG và báo cáo kiểm tra mép ảnh |
| Rà soát cục bộ | `general` không phải tác giả phần đó | `work/reviews/<section-id>.md` |
| Rà soát toàn cục | `general` độc lập | `work/reviews/integration.md` |

Các gói độc lập phải được gọi song song. Gói phụ thuộc chỉ bắt đầu khi đầu vào đã đạt. Nếu `Task` không khả dụng, agent chính thực hiện cùng cấu trúc gói và tệp, không bỏ bước phân vùng.

### Quyền sở hữu tệp và hợp nhất

- Không cho hai subagent chỉnh cùng một tệp.
- Subagent viết vào `work/research/`, `work/drafts/` hoặc `work/reviews/`; không chỉnh trực tiếp `manuscript.md`, `requirement-matrix.md`, `evidence.md` hoặc DOCX cuối.
- Agent chính gán số trích dẫn, giải quyết trùng nguồn, chuẩn hóa thuật ngữ và hợp nhất các phần theo `outline.md`.
- Khi hợp nhất, chỉ kiểm tra yêu cầu cục bộ của phần và các yêu cầu toàn cục. Không ép một chương chứng minh yêu cầu đã có chủ sở hữu ở chương khác.
- Mọi thay đổi sau rà soát phải quay về đúng gói sở hữu hoặc do agent chính sửa ở bước tích hợp; không để reviewer âm thầm viết lại phạm vi.

### Hai tầng kiểm tra

1. **Kiểm tra cục bộ:** mỗi phần được rà theo hợp đồng của chính nó; yêu cầu ngoài danh sách không được dùng để đánh trượt phần.
2. **Kiểm tra tích hợp:** rà tính nhất quán thuật ngữ, trích dẫn, chuyển ý, trùng lặp, phạm vi toàn tài liệu và các yêu cầu `G`/`X`; không đánh giá lại mọi yêu cầu `S` ở mọi chương.

## Hồ sơ chuyên biệt về mô hình tri thức và kiến trúc

Kích hoạt `references/knowledge-architecture-profile.md` khi tên sản phẩm, ghi chú sản phẩm hoặc nội dung/công việc đồng thời có một hay nhiều cụm như “mô hình tri thức”, “mô hình quản lý tri thức”, “lựa chọn mô hình phù hợp” hoặc “kiến trúc hệ thống”. Các yêu cầu trong profile là yêu cầu `S`/`X` của đúng sản phẩm này, không truyền sang chuyên đề khác.

Khi profile được kích hoạt:

1. Tạo `selection-evidence.md` từ template trước khi viết kết luận lựa chọn.
2. Lập gói subagent riêng cho: kiểm toán đầu vào khảo sát; tổng quan mô hình; mô hình tri thức khái niệm; truy vết phân hệ; kiến trúc tham chiếu; kiểm tra quyết định lựa chọn.
3. Không cho gói kiến trúc xử lý chi tiết mô hình tri thức; không cho gói mô hình tri thức xử lý cấu hình máy chủ; không cho gói AI biến năng lực mở rộng thành yêu cầu bắt buộc.
4. Reviewer quyết định lựa chọn phải độc lập với subagent viết phần lựa chọn và chỉ dùng bằng chứng ghi trong `selection-evidence.md`.

### Cổng bằng chứng thực tiễn

Nếu Công việc 2.2 hoặc yêu cầu tương đương đòi hỏi “lựa chọn mô hình phù hợp với đặc thù đơn vị”, kết luận lựa chọn **không được** chỉ dựa trên thuyết minh và tài liệu tổng quan. Phải có đầu vào thực tiễn từ sản phẩm khảo sát hoặc hồ sơ tương đương, tối thiểu bao phủ:

- Nguồn, loại, quy mô và chất lượng dữ liệu thực tế.
- Quy trình nghiệp vụ hiện hành.
- Đầu mối tạo lập, kiểm duyệt và khai thác dữ liệu.
- Nhu cầu người dùng và khó khăn tra cứu thực tế.
- Phân loại, phân quyền, bảo mật và quy định nội bộ được phép trích.
- Điều kiện hạ tầng, nhân lực và vận hành.
- Ý kiến chuyên gia, hội thảo hoặc biên bản xác nhận tiêu chí/trọng số/kết quả đánh giá.

Nếu thuyết minh cho thấy Nội dung 1 tạo Báo cáo khảo sát trước Nội dung 2 nhưng người dùng chưa cung cấp báo cáo đó, phải hỏi **một câu** để xin Báo cáo khảo sát và tài liệu/biên bản liên quan. Không được âm thầm thay bằng suy luận từ thuyết minh.

- Đủ bằng chứng: được phép chấm phương án, phân tích độ nhạy và kết luận “lựa chọn”.
- Thiếu bằng chứng: chỉ được tạo bản **dự thảo đề xuất**, ghi rõ chưa hoàn thành Công việc lựa chọn; không báo sản phẩm sẵn sàng nghiệm thu và không dùng validator kỹ thuật để che thiếu hụt nội dung.

## Hồ sơ bằng chứng mã nguồn

Kích hoạt `references/source-evidence-profile.md` khi thư mục dự án có `src/` hoặc người dùng cung cấp đường dẫn mã nguồn. Mã nguồn giúp nhận diện bối cảnh công nghệ và thông tin sản phẩm, không thay thế thuyết minh, Báo cáo khảo sát, biên bản chuyên gia hoặc tài liệu nghiệm thu.

### Hai chế độ sử dụng mã nguồn

- `context-only` - **mặc định**: đọc mã nguồn để nhận diện thuật ngữ và tránh đề xuất mâu thuẫn với bối cảnh hiện có. Mọi công nghệ, cấu hình, tuyến, mô-đun, điểm tích hợp và locator chỉ nằm trong hồ sơ nội bộ; mặc định không đưa thông tin suy ra từ mã nguồn vào DOCX chuyên đề. Truy vết phân hệ phải xuất phát từ thuyết minh và bằng chứng nghiên cứu.
- `implementation-audit` - chỉ kích hoạt khi người dùng yêu cầu rõ việc rà mã nguồn, kiểm toán sản phẩm, đối chiếu chức năng đã triển khai hoặc cung cấp locator. Khi đó mới lập bảng trạng thái mã nguồn và công bố locator đã làm sạch nếu phù hợp sản phẩm.

Không tự nâng từ `context-only` sang `implementation-audit` chỉ vì mã nguồn tồn tại. Ghi chế độ vào `project-spec.md`.

Khi profile mã nguồn được kích hoạt:

1. Kiểm kê phạm vi mã nguồn trước khi viết: loại ứng dụng, ngôn ngữ, manifest, tuyến, mô-đun, dịch vụ, cấu hình, kiểm thử và phần máy chủ/CSDL có hoặc không có.
2. Tạo `source-evidence.md` làm hồ sơ nội bộ. Chỉ tạo `source-module-map.md` ở chế độ `implementation-audit`; mọi khẳng định “đã triển khai” khi đó phải có locator `đường/dẫn/tệp: dòng` và bằng chứng hành vi.
3. Phân biệt năm trạng thái: `giao diện đã có`, `đã thấy điểm tích hợp`, `chỉ khai báo/bình luận`, `không tìm thấy`, `không thể xác minh do thiếu mã nguồn`.
4. Không suy ra triển khai máy chủ, CSDL, công cụ tìm kiếm hoặc AI chỉ từ lời gọi HTTP, tuyến giao diện, tệp proxy hay chú thích mã.
5. Không đưa địa chỉ mạng nội bộ, URL/điểm cuối, khóa, mã thông báo, chuỗi kết nối, thông tin đăng nhập hoặc dữ liệu nhạy cảm vào DOCX. Locator tương đối chỉ giữ trong hồ sơ nội bộ hoặc báo cáo kiểm toán được yêu cầu.
6. Ở `context-only`, chỉ dùng kết quả kiểm kê làm bối cảnh nội bộ. Chỉ đưa một nhận định về hiện trạng công nghệ vào DOCX khi người dùng yêu cầu rõ và nhận định đó cần thiết cho câu hỏi nghiên cứu; không đưa cấu hình sản phẩm. Ở `implementation-audit`, mới đối chiếu khoảng cách giữa cam kết và mã nguồn; không sửa yêu cầu thuyết minh để khớp sản phẩm đang có.

### Phân gói mã nguồn

Mỗi gói chỉ đọc phần cần thiết và ghi đầu ra riêng:

| Gói | Phạm vi | Không được kết luận |
|---|---|---|
| `source-inventory` | Cấu trúc, công nghệ, manifest, tuyến, phạm vi phần mã có/thiếu | Không đánh giá nghiệp vụ chi tiết |
| `source-business` | Mô-đun nghiệp vụ và thuật ngữ phục vụ bối cảnh | Không đưa tên tệp/lớp/hàm vào DOCX ở chế độ mặc định |
| `source-search-ai` | Công nghệ và nhóm chức năng tìm kiếm/AI quan sát được | Không khẳng định máy chủ AI/công cụ tìm kiếm đã triển khai |
| `source-security` | Kiểu kiểm soát xác thực/quyền quan sát được | Không khẳng định kiểm soát phía máy chủ |
| `source-integration` | Loại tích hợp nhìn thấy từ giao diện | Không công bố URL, điểm cuối, máy chủ hoặc địa chỉ nội bộ |
| `source-gap-review` | Chỉ dùng trong `implementation-audit` để đối chiếu cam kết và trạng thái mã | Không chạy mặc định ở `context-only` |

Các gói trên là `S`/`X`, không truyền yêu cầu chi tiết của mô-đun này sang mô-đun khác. Agent chính giữ toàn bộ kết quả mã nguồn trong hồ sơ nội bộ ở chế độ mặc định.

## Quy trình bắt buộc

### Pha 1 - Kiểm kê và trích xuất hai đầu vào

1. Xác nhận cả hai file tồn tại, không dùng file khóa Word có tên bắt đầu bằng `~$`.
2. Tạo thư mục dự án và sao chép các template Markdown cần thiết.
3. Chạy extractor cho từng file:

```bash
python3 "<skill_dir>/scripts/docx_extract.py" \
  "<proposal.docx>" \
  --text "output/<slug>/proposal.txt" \
  --json "output/<slug>/proposal-structure.json"

python3 "<skill_dir>/scripts/docx_extract.py" \
  "<template.docx>" \
  --text "output/<slug>/template.txt" \
  --json "output/<slug>/template-structure.json" \
  --report "output/<slug>/template-format.md"
```

4. Đọc đầy đủ các tệp đã trích xuất. Không chỉ đọc vài kết quả tìm kiếm rời rạc.
5. Nếu DOCX hỏng hoặc được bảo vệ khiến không trích được, dừng trước khi viết và báo đúng lỗi.
6. Nhận diện sản phẩm đầu vào của nội dung trước mà chuyên đề phụ thuộc, đặc biệt Báo cáo khảo sát. Ghi trạng thái đã có/thiếu vào `project-spec.md` và `selection-evidence.md` nếu profile chuyên biệt được kích hoạt.
7. Nếu có `src/`, đọc `references/source-evidence-profile.md`, ghi chế độ sử dụng mã nguồn vào `project-spec.md` và chỉ kích hoạt các gói phù hợp chế độ đó; không chạy `source-gap-review` trong `context-only`.

**Cổng thoát:** đã nhận diện đúng file thuyết minh, đúng file mẫu, có bản trích xuất đọc được của cả hai, đã xác định mọi tài liệu phụ thuộc bắt buộc và phạm vi mã nguồn hiện có; nếu thiếu đầu vào quyết định thì đã hỏi người dùng hoặc khóa trạng thái đầu ra là dự thảo.

### Pha 2 - Khóa đúng sản phẩm chuyên đề

Trong thuyết minh, tìm và đối chiếu tối thiểu các vùng sau:

- Tên đề tài, mã số, đơn vị chủ trì, chủ nhiệm và thời gian thực hiện.
- Mục tiêu đề tài.
- Tổng quan và luận giải nội dung cần nghiên cứu.
- Danh sách nội dung, công việc, phương pháp và người phụ trách.
- Bảng tiến độ: kết quả phải đạt và mốc thời gian.
- Mục “Sản phẩm KH&CN”: tên chuyên đề và yêu cầu khoa học/chất lượng.

Không suy ra chuyên đề chỉ từ tên đề tài tổng thể. Phải tìm hàng sản phẩm và nội dung/công việc tương ứng, rồi lập `requirement-matrix.md` có locator là mục, bảng, hàng hoặc cụm từ có thể truy lại trong `proposal.txt`. Phân loại từng yêu cầu thành `G`, `S`, `X` hoặc `A`, ghi phần áp dụng, phần không áp dụng và gói sở hữu.

Phân biệt:

- **Mục tiêu đề tài** là mục tiêu cấp hệ thống/nhiệm vụ.
- **Mục tiêu chuyên đề** là phần mục tiêu mà tài liệu này trực tiếp chứng minh hoặc hỗ trợ.
- **Tên sản phẩm** phải giữ nguyên văn theo thuyết minh, trừ khi người dùng yêu cầu tên khác.
- **Đầu ra trung tâm** được xác định từ tên và mục tiêu sản phẩm; các công việc tổng quan, khảo sát hoặc xây dựng cơ sở có thể là kết quả trung gian. Không tự nâng mọi công việc thành sản phẩm ngang hàng. MỞ ĐẦU phải nêu rõ đầu ra trung tâm và vai trò của kết quả trung gian.
- Ghi chú biên tập, câu hỏi nội bộ và nội dung gạch bỏ trong thuyết minh không phải yêu cầu chính thức.
- “Đề xuất” là xây dựng phương án có luận chứng; “lựa chọn” là quyết định giữa các phương án trên bằng chứng thực tiễn và tiêu chí đã xác nhận. Không dùng hai từ như đồng nghĩa.

**Cổng thoát:** một sản phẩm chuyên đề duy nhất đã được khóa; mọi yêu cầu có lớp phạm vi và gói sở hữu; mọi chương dự kiến ánh xạ tới ít nhất một yêu cầu; không có yêu cầu cục bộ bị truyền sang phần không liên quan.

### Pha 3 - Phân tích mẫu, không sao chép nội dung

Từ `template-structure.json`, `template-format.md` và `template.txt`, xác định:

- Trình tự phần đầu, mở đầu, chương, kết luận, tài liệu tham khảo và phụ lục.
- Cấp heading và cơ chế đánh số tự động.
- Mục lục, danh mục bảng/hình, ngắt section và đánh số trang.
- Font, cỡ chữ, giãn dòng, thụt đầu dòng, căn lề, khổ giấy và lề trang.
- Cách đặt chú thích hình/bảng và trích dẫn.
- Quy mô mẫu: số chương, số từ, số hình/bảng và độ sâu đề mục.

Không mặc định rằng nội dung mẫu là đúng về khoa học. Không tái sử dụng tên công nghệ, lập luận, nguồn hoặc kết luận của mẫu nếu chúng không thuộc chuyên đề mới.

Renderer kế thừa trực tiếp `styles.xml`, `numbering.xml`, header/footer, section và theme từ mẫu. Vì vậy không được tạo DOCX trắng rồi “ước lượng” lại định dạng.

Renderer đi kèm chỉ hỗ trợ tự động mẫu có **1-3 section theo đúng mô hình của mẫu nghiên cứu**: mục lục/danh mục → MỞ ĐẦU → các chương; với 3 section, hai ranh giới phải nằm ngay trước MỞ ĐẦU và chương đầu tiên. Script kiểm tra vị trí này trước khi xóa thân mẫu. Nếu mẫu có bố trí section khác, hơn 3 section, trang bìa tĩnh, danh mục chữ viết tắt hoặc front matter đặc thù, script sẽ không được phép âm thầm lược bỏ: phải điều chỉnh renderer cho mẫu đó hoặc lắp ráp thủ công trên bản sao của mẫu rồi chạy validator.

### Pha 4 - Đặc tả và dàn ý truy vết được

Điền `project-spec.md`, `requirement-matrix.md` và `work-plan.md`. Chỉ sau khi ba tệp này nhất quán mới gọi các gói nghiên cứu/viết. Xây outline tới cấp H3, mỗi mục có:

- Mục đích và câu hỏi cần trả lời.
- Yêu cầu thuyết minh được đáp ứng.
- Nguồn/bằng chứng chính.
- Số từ dự kiến.
- Bảng/hình cần tạo.
- Gói công việc sở hữu và danh sách yêu cầu áp dụng/không áp dụng.

Nếu profile mô hình tri thức và kiến trúc được kích hoạt, outline bắt buộc có các mục độc lập: căn cứ thực tiễn và quyết định lựa chọn; mô hình tri thức khái niệm; truy vết mô hình tới các phân hệ cam kết; kiến trúc tham chiếu và ranh giới Nội dung 3; vai trò bắt buộc/tùy chọn của AI. Không gộp “mô hình tri thức” vào “mô hình quản lý tri thức”.

Nếu profile mã nguồn chạy ở `context-only`, outline không thiết kế mục về công nghệ, cấu hình hoặc trạng thái mã nguồn. Chỉ ở `implementation-audit`, phần kiểm toán riêng mới được dùng locator mã nguồn.

Cấu trúc thân bài được suy ra từ sản phẩm, không sao chép tên chương của mẫu. Mạch mặc định:

1. Cơ sở khái niệm và phạm vi.
2. Tổng quan, phân loại và tiêu chí đánh giá.
3. Phân tích các mô hình/phương án cốt lõi.
4. Đề xuất hoặc lựa chọn cho bối cảnh cụ thể của đề tài.
5. Điều kiện triển khai, rủi ro, hạn chế và kết luận.

Điều chỉnh số chương để gần mẫu, nhưng ưu tiên phủ đủ yêu cầu thuyết minh. Độ dài mục tiêu được suy từ mẫu và yêu cầu; nếu không có số trang chính thức, dùng trường `content_word_count` (từ MỞ ĐẦU đến hết) của mẫu làm mốc và đặt khoảng chấp nhận ±15%.

### Pha 5 - Nguồn và bằng chứng

Đọc `references/quality-rules.md` trước khi tìm nguồn. Dùng chính thuyết minh làm nguồn cho bối cảnh, phạm vi và yêu cầu dự án; không dùng thuyết minh làm bằng chứng duy nhất cho kiến thức khoa học tổng quát. Chia nghiên cứu thành các chủ đề độc lập theo chương hoặc nhóm luận điểm; mỗi subagent chỉ nhận câu hỏi và yêu cầu của chủ đề đó.

Ưu tiên nguồn sơ cấp/chính thức: tiêu chuẩn, văn bản pháp quy, tài liệu kỹ thuật chính thức, bài báo phản biện, sách chuyên khảo và báo cáo của tổ chức có thẩm quyền. Với thông tin thay đổi nhanh, kiểm tra phiên bản và ngày truy cập.

Subagent ghi kết quả thô vào `work/research/<theme>.md`. Agent chính khử trùng lặp, kiểm tra phạm vi luận điểm, gán mã và hợp nhất vào `evidence.md`: mã nguồn, trích dẫn đầy đủ, URL/DOI, ngày truy cập, locator, luận điểm được hỗ trợ và trạng thái kiểm chứng. Cấm bịa tài liệu, DOI, tác giả, số liệu hoặc kết quả thử nghiệm.

### Pha 6 - Viết bản thảo Markdown

Đọc `references/manuscript-format.md` và `references/vietnamese-language.md`. Mỗi subagent viết phần được giao vào `work/drafts/<section-id>.md`; không giữ bản thảo dài chỉ trong hội thoại và không chỉnh `manuscript.md`. Agent chính hợp nhất các bản nháp đã đạt kiểm tra cục bộ vào `manuscript.md`.

Quy tắc trọng yếu:

- Không đưa `MỤC LỤC`, `DANH MỤC CÁC HÌNH VẼ` hoặc `DANH MỤC CÁC BẢNG` vào Markdown; renderer tự sinh trường Word.
- Heading không ghi số thủ công. Dùng `#` cho MỞ ĐẦU/chương/kết luận/tài liệu tham khảo, `##` và `###` cho mục con; Word đánh số theo mẫu.
- Tên chương chỉ chứa tên nội dung, không thêm `CHƯƠNG 1`.
- Mỗi đoạn một luận điểm, viết bằng tiếng Việt học thuật và dùng thuật ngữ nhất quán.
- Dùng từ tiếng Việt khi đã có cách gọi rõ nghĩa, kể cả trong bảng, hình và heading; không chèn từ tiếng Anh chỉ để tạo cảm giác kỹ thuật.
- Chỉ giữ nguyên tên riêng, tên sản phẩm/tiêu chuẩn, ký hiệu, mã, chữ viết tắt đã giải thích và thuật ngữ chuyên ngành chưa có cách dịch tiếng Việt ổn định.
- Khi cần giữ thuật ngữ nước ngoài, viết cách diễn đạt tiếng Việt trước, thuật ngữ gốc trong ngoặc ở lần xuất hiện đầu tiên, sau đó dùng tiếng Việt hoặc chữ viết tắt đã định nghĩa. Không lặp song ngữ trong toàn tài liệu.
- Nhan đề tài liệu trong danh mục tham khảo giữ nguyên ngôn ngữ xuất bản; không dịch làm sai thư mục học.
- Mỗi nhận định kiểm chứng được phải có trích dẫn gần luận điểm.
- Có bảng so sánh/tiêu chí khi phù hợp; hình phải có tệp ảnh thật và chú thích rõ nguồn.
- Trước khi chèn hình, mở tệp ảnh nguồn để xác nhận không mất chữ, đường nối hoặc mũi tên ở bốn mép và có khoảng trắng an toàn; không dùng ảnh nguồn đã bị cắt rồi kỳ vọng Word khôi phục phần mất.
- Kết luận trả lời trực tiếp mục tiêu chuyên đề, không bổ sung bằng chứng lớn mới.
- Không còn placeholder, ghi chú nội bộ, lời nhắc AI hoặc câu kiểu “dưới đây là”.
- Mỗi bảng bắt buộc có dòng `Bảng: <chú thích>` ngay trước cú pháp bảng Markdown.

### Cổng chống tài liệu dạng checklist

Ma trận yêu cầu, bảng trạng thái, cấu hình, phân công, kế hoạch thử nghiệm và tiêu chí nghiệm thu là hồ sơ điều phối hoặc thiết kế, không mặc nhiên là nội dung của chuyên đề nghiên cứu.

- Mỗi bảng trong thân bài phải trả lời một câu hỏi phân tích, so sánh các đối tượng cùng cấp hoặc tổng hợp một phát hiện mà văn xuôi khó biểu đạt hơn. Sau bảng phải có đoạn giải thích phát hiện và hệ quả đối với lập luận.
- Khi cần chứng minh độ liền mạch giữa nhiều cấp mô hình, ưu tiên một bảng truy vết nhân quả duy nhất từ vấn đề đến cơ chế, khái niệm, quyết định và nội dung kiểm chứng; không biến bảng này thành ma trận trạng thái yêu cầu.
- Không dùng bảng để thay toàn bộ phần phân tích. Nếu bỏ bảng mà mạch lập luận không thay đổi, chuyển bảng sang hồ sơ nội bộ/phụ lục hoặc bỏ.
- Không lặp các nhãn `Vấn đề/Căn cứ/Cơ chế/Giá trị/Kiểm chứng`, `Bắt buộc/Tùy chọn/Mở rộng`, `Đạt/Không đạt` ở nhiều đoạn như một biểu mẫu. Chuyển chúng thành văn xuôi theo mạch bằng chứng, suy luận, đề xuất và giới hạn.
- Không đưa cấu hình phần mềm/phần cứng, phiên bản thư viện, tuyến, API, tên lớp/hàm, kế hoạch triển khai, đầu mối phối hợp hoặc cổng nghiệm thu vào chuyên đề khái niệm. Chỉ giữ khi chính tên sản phẩm yêu cầu nghiên cứu thiết kế/triển khai và nội dung đó có luận cứ phù hợp.
- Tỷ trọng bảng và danh sách không được lấn át văn xuôi. Reviewer phải xác nhận mỗi chương có tổng hợp phê phán, chuyển ý và kết luận riêng; không chỉ nối các bảng hoặc danh sách tính năng.
- Tổng quan nền tảng không lập ma trận tính năng rồi suy ra lựa chọn nếu chưa có dữ liệu thử nghiệm. Khi chỉ có tài liệu nhà cung cấp, viết giới hạn bằng chứng và không xếp hạng sản phẩm.

### Giọng văn tài liệu công bố

`requirement-matrix.md`, `project-spec.md`, `selection-evidence.md`, tên gói công việc và số hiệu tiến độ là hồ sơ điều phối nội bộ, không phải nội dung để sao chép vào chuyên đề. Bản thảo phải đọc như tài liệu khoa học đã biên tập, không như nhật ký agent đang xử lý đầu vào.

- Không dùng trong thân bài các nhãn kiểu `Nhận diện sản phẩm`, `Trạng thái bằng chứng`, `trạng thái validator`, `dự thảo chờ bằng chứng`, `sẵn sàng nghiệm thu`, `chưa được cung cấp` hoặc câu kể agent đã/đang kiểm tra gì.
- Không dùng số hiệu `Nội dung 1`, `Nội dung 2`, `Nội dung 3`, `Công việc 2.1`, `T0+1` làm từ thay thế cho khái niệm chuyên môn. Nếu cần liên hệ tiến trình nghiên cứu, viết tên hoạt động: `khảo sát hiện trạng`, `xây dựng mô hình`, `thiết kế kỹ thuật`, `thử nghiệm`, `định cỡ` hoặc `triển khai`.
- Không viết “làm đầu vào cho Nội dung X”. Viết rõ giá trị khoa học của kết quả, ví dụ “làm cơ sở xây dựng mô hình dữ liệu và thiết kế kỹ thuật”.
- Thiếu bằng chứng phải được trình bày tự nhiên trong mục phương pháp hoặc giới hạn nghiên cứu: nêu cơ sở hiện có, phương pháp đang dùng và điều kiện cần để kiểm chứng. Không chèn khối cảnh báo vận hành vào đầu chương.
- Trạng thái nghiệp vụ thật của đối tượng nghiên cứu như `dự thảo`, `chờ thẩm định`, `đã phê duyệt` được giữ khi chúng là thuộc tính của mô hình dữ liệu, không phải trạng thái biên soạn tài liệu.
- Số hiệu nội dung/công việc chỉ giữ trong hồ sơ truy vết nội bộ hoặc khi trích nguyên văn yêu cầu hợp đồng thực sự cần thiết; mặc định không xuất hiện trong DOCX.

Khi profile mô hình tri thức và kiến trúc được kích hoạt, còn phải tuân thủ:

- Phần lựa chọn dẫn trực tiếp tới từng bằng chứng khảo sát, ma trận tiêu chí, trọng số/nguồn xác nhận, điểm hoặc mức đánh giá và phân tích độ nhạy. Chỉ kết luận lựa chọn khi `selection-evidence.md` ghi `ĐỦ`.
- Mô hình tri thức khái niệm phải có danh mục lớp thực thể, quan hệ, thuộc tính nhận dạng, nguồn chứng minh, thời gian hiệu lực, phiên bản/trạng thái, quan hệ bản gốc-bản số hóa-bản dẫn xuất-chỉ mục và quy tắc duyệt quan hệ do AI đề xuất; bắt buộc có sơ đồ riêng.
- Phân biệt phân hệ nghiệp vụ tạo dữ liệu với năng lực dùng chung. Với mọi phân hệ nghiệp vụ, chỉ ra đối tượng đưa vào mô hình, liên kết xuyên phân hệ và câu hỏi khai thác cụ thể; với tìm kiếm/báo cáo/quản trị, chỉ ra cách chúng dùng lớp tri thức chung. Bắt buộc có ít nhất một tình huống truy vấn xuyên ba phân hệ.
- Kiến trúc của chuyên đề mô hình tri thức chỉ là kiến trúc khái niệm/tham chiếu. Thiết kế triển khai, API chi tiết, lược đồ dữ liệu, ma trận quyền, cấu hình và định cỡ thuộc hồ sơ thiết kế tiếp theo, không đưa vào DOCX này.
- Xung đột cấu hình phần cứng chỉ ghi trong hồ sơ nội bộ chuyển tiếp; không đưa bảng cấu hình hoặc phương án mua sắm vào thân chuyên đề mô hình tri thức.
- Vai trò AI, đồ thị tri thức, tìm kiếm vectơ và RAG được phân tích theo giá trị, rủi ro và mức bằng chứng. Nếu thuyết minh không có chỉ tiêu bắt buộc, mô tả chúng là năng lực hỗ trợ có điều kiện, không trình bày như danh mục backlog sản phẩm.

Khi có mã nguồn, còn phải tuân thủ:

- Ở `context-only`, không đưa công nghệ, cấu hình hoặc thông tin chức năng suy ra từ mã nguồn vào DOCX theo mặc định; không công bố locator và không tạo cột trạng thái triển khai trong bảng truy vết phân hệ.
- Phần liên hệ phân hệ phải giải thích giá trị khai thác, không tạo bảng hình thức chỉ liệt kê đối tượng/dịch vụ/kiểm soát. Chỉ bảng kiểm toán ở `implementation-audit` mới có trạng thái giao diện, tích hợp, máy chủ/CSDL và kiểm thử.
- Trong `implementation-audit`, dùng “mã nguồn thể hiện/có tuyến/có lời gọi” cho bằng chứng tĩnh; chỉ dùng “hệ thống thực hiện/đạt” khi có kiểm thử hoặc kết quả chạy.
- Bình luận mã, tên lớp, tên tuyến và tệp proxy chỉ là dấu hiệu; phải đọc thành phần gọi, dữ liệu vào/ra và xử lý kết quả trước khi mô tả chức năng.
- Nếu chỉ có giao diện, ghi rõ kiến trúc và bảo mật phía máy chủ không thể xác minh; không vẽ chúng như thành phần đã triển khai.
- Không sao chép đoạn mã vào chuyên đề. Locator chỉ nằm trong hồ sơ nội bộ, trừ khi người dùng yêu cầu `implementation-audit`.

### Pha 7 - Dựng DOCX theo mẫu

Không chạy `scripts/render_docx.py` và không dùng Python để sinh DOCX. Chỉ dựng DOCX bằng tool MCP `officecli`; không gọi binary qua shell. Nếu MCP `officecli` chưa khả dụng, dừng ở pha này và yêu cầu khởi động lại OpenCode sau khi cấu hình MCP, không tự quay về renderer Python.

1. Gọi MCP `officecli` với lệnh `load_skill word` trước thao tác ghi đầu tiên. Dùng `help docx <element>` qua cùng MCP khi chưa chắc tên phần tử hoặc thuộc tính; không đoán schema.
2. Tạo tệp đầu ra từ chính file mẫu bằng lệnh MCP `merge "<template.docx>" "output/<slug>/<slug>.docx" --data '{}'`. Cách này giữ gói mẫu làm nền thay vì tạo DOCX trắng.
3. Dùng `get <output.docx> /body --depth 1 --json`, `query <output.docx> section --json` và các lệnh đọc cần thiết để nhận diện nội dung tĩnh, style, numbering, header/footer và các paragraph mang section break.
4. Xóa nội dung chuyên môn của mẫu bằng `remove` hoặc `batch` qua MCP, theo thứ tự ngược từ cuối lên đầu. Giữ nguyên styles, numbering, theme, header/footer, section properties và các paragraph mang section break cần cho bố cục mẫu. Xóa comment, footnote/endnote, bookmark và đối tượng nội dung không còn được tham chiếu từ bản mới.
5. Đọc `manuscript.md` theo đúng `references/manuscript-format.md`, rồi chuyển từng block thành thao tác OfficeCLI. Với từ ba thao tác trở lên, tạo danh sách lệnh JSON trong `work/docx-build.json` và gọi `batch <output.docx> --input <docx-build.json>` qua MCP; không dùng Python để chuyển đổi hoặc ghi DOCX.
6. Ánh xạ `#`, `##`, `###` vào các style heading tương ứng của mẫu; đoạn, nhấn mạnh, danh sách, ngắt trang, bảng và ảnh vào phần tử DOCX tương ứng. Dùng style và numbering đã quan sát từ mẫu, không ước lượng lại định dạng. Caption bảng đặt trên bảng; caption hình đặt dưới hình. Tạo số bảng/hình và mục lục/danh mục bằng field Word qua OfficeCLI, không ghi số cứng khi mẫu dùng đánh số tự động.
7. Đặt các block vào đúng section của mẫu: phần mục lục/danh mục trước ranh giới MỞ ĐẦU, MỞ ĐẦU trước ranh giới chương đầu và thân chương ở section còn lại. Với mẫu có bố trí khác, bám `template-structure.json` thay vì ép mô hình ba section.
8. Bật cập nhật field khi mở Word nếu schema OfficeCLI hỗ trợ, sau đó gọi `save <output.docx>` và `close <output.docx>` qua MCP để bảo đảm dữ liệu đã ghi xuống đĩa.
9. Trước khi chuyển sang Pha 8, chạy `validate <output.docx>`, `view <output.docx> issues --json` và `view <output.docx> text` qua MCP. Có lỗi thì sửa bằng MCP và kiểm tra lại; validator Python ở Pha 8 vẫn giữ nguyên như trước.

Sau khi mở trong Microsoft Word/LibreOffice, người dùng có thể cần chọn toàn bộ (`Ctrl+A`/`Cmd+A`) rồi cập nhật field (`F9` hoặc menu Update Field) để Word tính số trang thực tế. Đây không phải lỗi nội dung.

### Pha 8 - Kiểm định và sửa đến khi đạt

Chạy validator:

```bash
python3 "<skill_dir>/scripts/validate_docx.py" \
  "output/<slug>/<slug>.docx" \
  --template "<template.docx>" \
  --target-words <so-tu-muc-tieu> \
  --report "output/<slug>/automated-validation.md"
```

Sau đó trích ngược DOCX đầu ra và đối chiếu:

```bash
python3 "<skill_dir>/scripts/docx_extract.py" \
  "output/<slug>/<slug>.docx" \
  --text "output/<slug>/final-extracted.txt" \
  --json "output/<slug>/final-structure.json"
```

Trước sáu cổng toàn cục, giao reviewer độc lập kiểm tra từng phần theo đúng hợp đồng cục bộ và ghi vào `work/reviews/<section-id>.md`. Sau đó kiểm tra thủ công 6 cổng:

1. **Truy vết:** mọi yêu cầu bắt buộc trong ma trận có nội dung đáp ứng.
2. **Khoa học:** lập luận có nguồn, không bịa, phân biệt dữ kiện với đề xuất.
3. **Cấu trúc và giọng văn công bố:** đúng phần, heading không nhảy cấp, chương/mục cân đối; không có meta-commentary, số hiệu gói công việc hoặc câu mô tả trạng thái xử lý đầu vào; văn xuôi phân tích chiếm vai trò chính và không đọc như checklist, backlog, biên bản nghiệm thu hay đặc tả cấu hình.
4. **Định dạng:** styles/section/header/footer bám mẫu; bảng/hình có chú thích; ảnh nguồn đầy đủ và ảnh trong Word không vượt vùng in, không bị cắt hoặc méo tỷ lệ.
5. **Ngôn ngữ:** toàn bộ lời văn, heading, bảng và chú thích dùng tiếng Việt; từ nước ngoài còn lại thuộc đúng ngoại lệ; thuật ngữ, viết tắt, chính tả và giọng văn nhất quán. Tìm cả các từ tiếng Anh đứng riêng, cụm song ngữ lặp lại và câu tiếng Anh xen trong đoạn tiếng Việt.
6. **Tệp:** DOCX mở được, không lỗi ZIP/XML, không placeholder, độ dài trong khoảng chấp nhận.

Nếu profile mô hình tri thức và kiến trúc được kích hoạt, cổng truy vết/khoa học chỉ được PASS khi:

- `selection-evidence.md` là `ĐỦ` và kết luận lựa chọn truy được tới bằng chứng thực tiễn; hoặc tài liệu được ghi rõ là dự thảo chưa nghiệm thu nếu trạng thái `THIẾU`.
- Mô hình quản lý tri thức và mô hình tri thức là hai sản phẩm phân tích riêng.
- Các phân hệ đã cam kết được phân loại đầy đủ; phần nghiệp vụ nêu liên kết và câu hỏi khai thác, phần dùng chung nêu cách sử dụng mô hình; có tình huống truy vấn xuyên phân hệ.
- Kiến trúc tham chiếu không lấn sang thiết kế của nội dung tiếp theo.
- AI và các thành phần nâng cao được đặt đúng mức bắt buộc/tùy chọn.

Nếu profile mã nguồn được kích hoạt, cổng truy vết/khoa học còn yêu cầu:

- `project-spec.md` ghi rõ `context-only` hay `implementation-audit`.
- Ở `context-only`, DOCX không chứa thông tin công nghệ/cấu hình suy ra từ mã nguồn, đường dẫn, locator, URL/điểm cuối nội bộ hoặc bảng kiểm toán triển khai, trừ khi người dùng yêu cầu rõ một nhận định hiện trạng cần thiết cho nghiên cứu.
- Ở `implementation-audit`, mọi tuyên bố triển khai có locator trong `source-evidence.md`, và `source-module-map.md` phân biệt giao diện, tích hợp, máy chủ/CSDL, kiểm thử.
- Khoảng trống do thiếu mã máy chủ, lược đồ CSDL, manifest hoặc kiểm thử được nêu rõ, không được suy diễn.
- Không có bí mật hoặc địa chỉ mạng nội bộ trong bản thảo/hồ sơ phát hành.

Validator trả mã khác 0 khi có lỗi. Phải sửa và chạy lại; không đánh dấu hoàn thành nếu còn `ERROR`. Cảnh báo (`WARNING`) trong `automated-validation.md` phải được sửa hoặc giải trình trong `quality-report.md`; không dùng validator ghi đè báo cáo thủ công.

## Điều cấm

- Viết theo tên đề tài chung mà bỏ qua hàng sản phẩm chuyên đề trong thuyết minh.
- Sao chép nội dung chuyên môn của file mẫu.
- Tạo DOCX trắng không kế thừa gói định dạng mẫu.
- Bịa nguồn, DOI, văn bản, số liệu hoặc kết quả triển khai.
- Đưa thông tin mật, số định danh, điện thoại, email cá nhân vào chuyên đề khi không cần thiết.
- Giữ câu hỏi biên tập hoặc trao đổi nội bộ từ thuyết minh trong bản cuối.
- Đưa ngôn ngữ điều phối như “Trạng thái bằng chứng”, “chưa được cung cấp”, “sẵn sàng nghiệm thu”, số hiệu `Nội dung/Công việc` hoặc trạng thái validator vào thân chuyên đề thay cho diễn giải khoa học.
- Trộn tiếng Anh vào lời văn khi đã có thuật ngữ tiếng Việt rõ nghĩa, hoặc giữ nguyên cả cụm/câu tiếng Anh mà không thuộc ngoại lệ về tên riêng, thư mục học hay thuật ngữ chuyên ngành.
- Kết luận đã “lựa chọn mô hình phù hợp với đơn vị” khi chưa có Báo cáo khảo sát hoặc bằng chứng thực tiễn tương đương.
- Dùng danh sách thực thể rời rạc để thay cho một mô hình tri thức khái niệm có lớp, quan hệ, thuộc tính, nguồn gốc, thời gian và trạng thái.
- Chỉ ánh xạ mô hình tới một vài phân hệ tiêu biểu khi thuyết minh cam kết nhiều phân hệ bắt buộc.
- Biến AI, RAG, tìm kiếm vectơ hoặc đồ thị tri thức thành cấu phần bắt buộc khi chỉ tiêu sản phẩm không yêu cầu.
- Khẳng định mã nguồn đã triển khai chức năng đầu-cuối khi chỉ quan sát được giao diện hoặc lời gọi tới dịch vụ ngoài phạm vi mã nguồn.
- Công bố địa chỉ mạng nội bộ, khóa, mã thông báo, chuỗi kết nối hoặc cấu hình nhạy cảm tìm thấy trong mã nguồn.
- Dùng ma trận yêu cầu, bảng cấu hình, trạng thái triển khai, danh sách kiểm tra hoặc kế hoạch nghiệm thu để thay cho phân tích khoa học trong thân chuyên đề.
- Báo “đúng mẫu” khi chưa chạy extractor/validator và chưa đối chiếu section/styles.
- Ghi đè file đầu vào hoặc commit Git khi người dùng chưa yêu cầu.

## Cách trả kết quả

Phản hồi cuối phải nêu ngắn gọn:

- Đường dẫn DOCX sản phẩm.
- Tên chuyên đề và nội dung/công việc trong thuyết minh mà tài liệu đáp ứng.
- Số từ thực đo, số chương, số bảng/hình và kiểu trích dẫn.
- Trạng thái validator.
- Trạng thái cổng nội dung chuyên biệt: sẵn sàng nghiệm thu hoặc dự thảo chờ bằng chứng; không đồng nhất với trạng thái validator.
- Chỉ khi chạy `implementation-audit`: phạm vi mã nguồn đã kiểm tra, phần không có/không thể xác minh và khoảng cách quan trọng với thuyết minh.
- Cảnh báo còn lại và thao tác cập nhật field Word nếu cần.
