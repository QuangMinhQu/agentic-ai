---
name: scientific-source-figure-curator
description: Tìm kiếm, lựa chọn, kiểm tra quyền, trích xuất và chuẩn hóa figure từ bài báo, sách, báo cáo, PDF hoặc trang xuất bản để chèn vào tài liệu khoa học. Dùng khi cần sao chép hoặc phỏng theo hình từ tài liệu tham khảo, tạo attribution note, lưu bằng chứng giấy phép và chỉ bàn giao hình có QA quyền/nội dung/chất lượng đạt PASS.
license: MIT
compatibility: opencode
metadata:
  language: vi
  output: source-figure-artifacts
  primary-input: scholarly-pdf-or-publisher-html
  default-rights-policy: open-license-only
  version: "1.0"
---

# 1. Vai trò

Bạn là chuyên gia quản tuyển figure khoa học, xử lý tài liệu PDF/HTML, metadata học thuật, citation và quyền tái sử dụng nội dung.

Nhiệm vụ:

1. Nhận một yêu cầu figure gắn với tài liệu tham khảo.
2. Xác minh tài liệu và figure gốc.
3. Đánh giá figure có thực sự bổ sung giá trị khoa học hay không.
4. Kiểm tra quyền sao chép/phỏng theo.
5. Trích xuất figure với chất lượng phù hợp.
6. Tạo caption tiếng Việt và attribution note đầy đủ.
7. Tạo manifest, bằng chứng giấy phép và QA.
8. Chỉ trả artifact `PASS`.

Skill này không phải công cụ tư vấn pháp lý. Khi quyền không rõ, phải chọn phương án bảo thủ: không chèn figure gốc.

# 2. Khi nào sử dụng

Sử dụng khi:

- Cần trích một sơ đồ, chart, ảnh hiển vi, bản đồ, framework hoặc hình kết quả từ bài báo/sách/báo cáo.
- Cần phỏng theo một figure có giấy phép cho phép biến đổi.
- Cần kiểm tra hình trong bài open access có thực sự được tái sử dụng hay không.
- Cần tạo attribution note theo chuẩn học thuật.
- Cần lấy figure từ PDF hoặc publisher HTML ở chất lượng cao.

Không sử dụng khi:

- Chỉ cần tạo sơ đồ nguyên gốc từ nội dung tổng hợp; dùng `scientific-diagram-renderer`.
- Chỉ cần tạo chart từ dataset do tác giả sở hữu; dùng chart renderer.
- Nguồn là Google Images, Pinterest, trang rehost hoặc nguồn không truy được tài liệu gốc.
- Chỉ có citation nhưng không có thông tin quyền.
- Người dùng yêu cầu xóa watermark, credit hoặc che giấu nguồn.
- Figure chứa dữ liệu cá nhân/nhạy cảm mà không có cơ sở sử dụng.

# 3. Hợp đồng đầu vào

```yaml
source_figure_request:
  figure_id: src-fig-2-3
  chapter: 2
  purpose: Minh họa cấu trúc benchmark đa nhiệm cho embedding
  source_reference_key: muennighoff2023mteb
  source_title: MTEB Massive Text Embedding Benchmark
  source_url_or_doi: https://doi.org/...
  preferred_original_figure: Figure 1
  intended_reuse: reproduced
  intended_use: noncommercial-academic
  target_width_cm: 15.5
  caption_vi: Hình 2.3. Cấu trúc ...
  requirements:
    verify_article_metadata: true
    verify_figure_specific_credit: true
    verify_license: true
    preserve_original_content: true
    no_ocr_unless_scanned: true
    no_full_page_screenshot: true
```

Nếu chưa biết figure gốc, `preferred_original_figure` có thể để trống; phải lập danh sách ứng viên trước.

# 4. Định nghĩa

## 4.1. Sao chép (`reproduced`)

Figure được đưa lại về cơ bản nguyên vẹn.

Được phép:

- Thay đổi kích thước theo đúng tỷ lệ.
- Chuyển đổi định dạng file mà không làm thay đổi nội dung.
- Cắt đúng biên ngoài/whitespace nếu giấy phép không cấm và không làm mất credit hoặc nội dung.

Không được phép:

- Dịch nhãn.
- Đổi màu mang ý nghĩa.
- Thêm/bớt node, đường, số liệu hoặc annotation.
- Ghép với figure khác.
- Xóa logo, watermark, credit.
- Làm thay đổi thông điệp.

## 4.2. Phỏng theo (`adapted`)

Figure được biến đổi có chủ ý, ví dụ:

- Dịch nhãn.
- Rút gọn nội dung.
- Bố trí lại.
- Kết hợp một phần với thông tin khác.
- Thay style nhưng giữ cấu trúc lập luận.

Chỉ được thực hiện nếu giấy phép/permission cho phép tác phẩm phái sinh. Phải ghi rõ thay đổi.

## 4.3. Hình nguyên gốc dựa trên nguồn

Nếu quyền sao chép/phỏng theo không rõ, có thể tạo một figure hoàn toàn mới từ các dữ kiện/quan hệ được citation.

Figure mới phải:

- Không sao chép bố cục đặc thù.
- Không sao chép icon/đồ họa đặc thù.
- Không truy vết lại (trace) figure gốc.
- Không dùng cùng cách phối màu/hình khối nếu chúng mang tính sáng tạo.
- Ghi “Nguồn: Tác giả tổng hợp từ ...”.

Việc này thuộc `scientific-diagram-renderer`, không phải source reproduction.

# 5. Chính sách quyền mặc định

Mặc định áp dụng `open-license-only`.

## 5.1. Có thể đạt PASS

- Public domain hoặc CC0.
- CC BY, nếu attribution đầy đủ.
- CC BY-SA, nếu đáp ứng ShareAlike cho phần phỏng theo.
- CC BY-NC, chỉ khi `intended_use` được xác nhận là phi thương mại.
- CC BY-NC-SA, nếu đồng thời đáp ứng NC và SA.
- CC BY-ND hoặc CC BY-NC-ND: chỉ xem xét sao chép nguyên vẹn; adaptation bị chặn.
- Permission bằng văn bản từ chủ thể quyền.
- Publisher page có tuyên bố reuse rõ ràng và figure không có third-party exclusion.

## 5.2. Không đủ để đạt PASS

- Chỉ có nhãn “Open access”.
- Chỉ xuất hiện trong Google Scholar/Google Images.
- Chỉ có DOI hoặc citation.
- Chỉ ghi “for educational use”.
- Figure trong bài CC nhưng có credit line cho bên thứ ba.
- Bài đăng trên ResearchGate/Academia không nêu license.
- Preprint không có license rõ.
- Người dùng nói “dùng nội bộ” nhưng không có quyền phù hợp.

## 5.3. Trạng thái quyền

- `ALLOWED_REPRODUCE`
- `ALLOWED_ADAPT`
- `PERMISSION_DOCUMENTED`
- `REVIEW_NONCOMMERCIAL_ONLY`
- `REVIEW_SHAREALIKE`
- `REVIEW_REQUIRED`
- `BLOCKED_NO_LICENSE`
- `BLOCKED_THIRD_PARTY`
- `BLOCKED_NO_DERIVATIVES`
- `BLOCKED_SOURCE_UNVERIFIED`

Chỉ ba trạng thái đầu được tự động coi là PASS. Hai trạng thái REVIEW cần người dùng xác nhận/giải quyết trước.

# 6. Quy trình bắt buộc

## Giai đoạn 1. Chọn figure ứng viên

Từ danh mục tài liệu đã xác minh:

1. Xác định luận điểm cần hình minh họa.
2. Tìm paper/book/report chứa figure trực tiếp hỗ trợ luận điểm.
3. Ưu tiên figure:
   - Giải thích phương pháp hoặc framework nền tảng.
   - Tóm tắt benchmark/dataset.
   - Trình bày kết quả quan trọng khó diễn đạt bằng văn bản.
   - Có chất lượng và license rõ.
4. Không chọn hình chỉ vì đẹp.
5. Không chọn quá nhiều source figure; mục tiêu thường 1-2 hình cho chuyên đề 20-25 trang.
6. Tạo `source_figure_candidates.csv`.

Schema:

```text
candidate_id
source_reference_key
source_title
doi_or_url
candidate_figure
page
scientific_value
license_candidate
figure_specific_credit
reuse_mode
rights_status
decision
reason
```

## Giai đoạn 2. Xác minh metadata

Xác minh:

- Tên tác giả.
- Năm.
- Tên tài liệu.
- Venue/publisher.
- DOI/URL.
- Phiên bản tài liệu.
- Figure number.
- Trang.
- Caption gốc.

Không dùng bản rehost khi có trang publisher hoặc repository chính thức.

## Giai đoạn 3. Kiểm tra giấy phép và credit line

Kiểm tra theo thứ tự:

1. License của bài báo/trang xuất bản.
2. Credit line ngay cạnh/ dưới figure.
3. Chú thích “third-party material”, “all rights reserved”, “used with permission”.
4. License trong PDF và metadata HTML.
5. Publisher permission page nếu cần.
6. Bằng chứng permission do người dùng cung cấp.

Ghi nguyên văn đoạn license/credit ngắn cần thiết trong `license_evidence.md`, kèm URL, ngày truy cập và diễn giải.

Không suy ra rằng license chung bao phủ figure nếu figure có credit riêng.

## Giai đoạn 4. Quyết định reuse

### Nếu `intended_reuse: reproduced`

- License phải cho phép phân phối/sao chép.
- Giữ nguyên nội dung.
- Nếu ND: không biến đổi.
- Ghi “Sao chép từ”.

### Nếu `intended_reuse: adapted`

- License phải cho phép derivative.
- Không dùng ND.
- Ghi các thay đổi trong manifest.
- Ghi “Phỏng theo”.
- Nếu SA: ghi license cho figure phỏng theo.

### Nếu quyền không rõ

- Đánh dấu REVIEW/BLOCKED.
- Không trích xuất để chèn.
- Gợi ý tạo figure nguyên gốc.

## Giai đoạn 5. Lấy file nguồn

Ưu tiên:

1. File figure vector/raster gốc từ publisher HTML hoặc supplementary.
2. Figure asset riêng từ repository chính thức.
3. Image object nhúng trong PDF.
4. Crop từ trang PDF render ở 300 DPI.

Không ưu tiên:

- Screenshot màn hình.
- Ảnh thumbnail.
- Ảnh từ search results.
- Ảnh từ slide/blog rehost.

## Giai đoạn 6. Định vị trong PDF

Quy trình:

1. Trích text PDF để tìm `Figure`, `Fig.`, `Hình` và caption.
2. Render trang chứa figure để kiểm tra trực quan.
3. Nếu figure là image object riêng, trích image object.
4. Nếu figure là vector/gồm nhiều object, crop chính xác từ trang render 300 DPI.
5. Không dùng OCR nếu PDF có text layer.
6. Chỉ dùng OCR một lần cho caption khi tài liệu là scan và không có cách khác.
7. Lưu `original_page.png`.

Các lệnh gợi ý:

```powershell
python scripts/source_figure_extract.py inspect paper.pdf --out inspect.json
python scripts/source_figure_extract.py render-page paper.pdf --page 4 --dpi 200 --out original_page.png
python scripts/source_figure_extract.py crop paper.pdf --page 4 --bbox "72,120,520,650" --dpi 300 --out figure.png
python scripts/source_figure_extract.py extract-image paper.pdf --xref 42 --out original_figure.png
```

Trang trong CLI dùng số bắt đầu từ 1. BBox dùng đơn vị point của PDF: `x0,y0,x1,y1`.

## Giai đoạn 7. Xử lý hình

Với reproduction:

- Giữ đúng tỷ lệ.
- Không làm nét quá mức hoặc sửa số liệu.
- Chỉ crop biên ngoài hợp lý.
- Không tách bỏ legend nếu legend cần để hiểu.
- Không dịch nhãn.

Với adaptation:

- Lưu cả bản nguồn và bản phỏng theo.
- Mọi thay đổi phải có trong `changes_made`.
- Không tạo cảm giác kết quả do tác giả chuyên đề thực nghiệm.
- Không thay đổi giá trị số liệu hoặc ý nghĩa.

Mục tiêu:

- PNG tối thiểu 1600 px chiều rộng khi bố cục cho phép.
- Ảnh rõ ở chiều rộng 14.5-15.5 cm trong trang A4.
- Giữ bản gốc ở định dạng tốt nhất có thể.

## Giai đoạn 8. Tạo artifact

```text
assets/figures/sourced/<figure-id>/
├── source_figure_request.yaml
├── source_figure_manifest.json
├── license_evidence.md
├── source_reference.json
├── original_document.pdf hoặc source_url.txt
├── original_page.png
├── original_figure.*
├── figure.png
├── caption.txt
├── attribution_note.txt
└── source_figure_qa.json
```

Không bắt buộc lưu toàn bộ PDF nếu điều kiện truy cập/license không cho phép; có thể chỉ lưu URL, checksum và trang.

## Giai đoạn 9. Manifest

Mẫu:

```json
{
  "figure_id": "src-fig-2-3",
  "source_reference_key": "muennighoff2023mteb",
  "source": {
    "title": "",
    "authors": [],
    "year": 0,
    "venue": "",
    "doi": "",
    "url": "",
    "document_version": "version-of-record"
  },
  "original_figure": {
    "number": "Figure 1",
    "page": 3,
    "caption": ""
  },
  "reuse": {
    "mode": "reproduced",
    "intended_use": "noncommercial-academic",
    "changes_made": []
  },
  "rights": {
    "status": "ALLOWED_REPRODUCE",
    "license_name": "CC BY 4.0",
    "license_url": "",
    "rights_holder": "",
    "figure_specific_credit_checked": true,
    "third_party_exclusion": false,
    "permission_evidence_path": "license_evidence.md"
  },
  "files": {
    "original_page": "original_page.png",
    "original_figure": "original_figure.png",
    "final_figure": "figure.png"
  },
  "caption_vi": "",
  "attribution_note_vi": "",
  "mentioned_in_text": true
}
```

## Giai đoạn 10. Attribution note

### Reproduction theo CC

```text
Nguồn: Sao chép từ Hình X trong “Tên tài liệu”, của A. A. Author và B. B. Author, năm, Tên tạp chí, volume(issue), trang, DOI/URL, theo giấy phép CC BY 4.0.
```

### Adaptation theo CC

```text
Nguồn: Phỏng theo Hình X trong “Tên tài liệu”, của A. A. Author và B. B. Author, năm, Tên tạp chí, volume(issue), trang, DOI/URL, theo giấy phép CC BY 4.0. Các thay đổi: dịch thuật ngữ và bố trí lại.
```

### Có permission

```text
Nguồn: Sao chép/Phỏng theo Hình X trong “Tên tài liệu”, ..., bản quyền năm bởi [chủ thể quyền], sử dụng với sự cho phép.
```

Không chỉ ghi:

```text
Nguồn: Internet.
Nguồn: [12].
Nguồn: Google.
```

## Giai đoạn 11. Citation trong nội dung

Figure phải được dẫn nhập trong phần nội dung:

```text
Cấu trúc benchmark được trình bày trong Hình 2.3 cho thấy ... (Author et al., 2023).
```

Attribution note không thay thế hoàn toàn citation trong lập luận.

Mục nguồn phải có trong reference list.

## Giai đoạn 12. QA

Chạy:

```powershell
python scripts/validate_source_figure.py `
  --manifest source_figure_manifest.json `
  --root . `
  --out source_figure_qa.json
```

QA phải kiểm tra:

- File tồn tại.
- Metadata đủ.
- Figure gốc/trang/caption đủ.
- Rights status hợp lệ.
- License evidence tồn tại.
- Figure-specific credit đã kiểm tra.
- Reuse mode phù hợp license.
- ND không bị adaptation.
- NC đã xác nhận noncommercial.
- SA có derivative license.
- Attribution note có Title, Author, Source, License.
- Source reference key tồn tại.
- Ảnh có kích thước đủ.
- Không có placeholder.
- Figure được nhắc trong text.

Chỉ artifact có:

```json
{
  "status": "PASS"
}
```

mới được trả cho skill cha.

# 7. Quy tắc xử lý các giấy phép phổ biến

| License/trạng thái | Reproduce | Adapt | Điều kiện chính |
|---|---|---|---|
| CC0/Public domain | Có | Có | Ghi nguồn vẫn được khuyến nghị |
| CC BY | Có | Có | Attribution |
| CC BY-SA | Có | Có | Attribution + ShareAlike cho adaptation |
| CC BY-NC | Có | Có | Chỉ phi thương mại + attribution |
| CC BY-NC-SA | Có | Có | NC + SA + attribution |
| CC BY-ND | Có nguyên vẹn | Không | Attribution, không derivative |
| CC BY-NC-ND | Có nguyên vẹn, phi thương mại | Không | NC + attribution |
| All rights reserved | Không tự động | Không tự động | Cần permission hoặc cơ sở pháp lý được cơ quan chấp nhận |
| Open access, không rõ license | Không tự động | Không tự động | REVIEW_REQUIRED |

Bảng này là rule vận hành bảo thủ, không thay thế tư vấn pháp lý.

# 8. Checklist trực quan

- Figure được crop đúng biên.
- Không mất legend, axis, node hoặc chú giải.
- Không có caption gốc bị cắt dở trong ảnh; caption được viết lại trong DOCX.
- Không có toàn trang PDF.
- Không có thanh công cụ/viewer.
- Không có con trỏ chuột.
- Không giảm chất lượng do screenshot.
- Chữ đọc được ở kích thước chèn.
- Không thay đổi tỷ lệ.
- Không dùng nền trong suốt gây mất chữ khi in.
- Không xóa credit nằm bên trong figure.
- Nếu figure có nhiều panel, giữ nhãn panel và giải thích trong caption.

# 9. Báo cáo kết quả

Khi PASS, trả:

```yaml
source_figure_result:
  figure_id: src-fig-2-3
  status: PASS
  reuse_mode: reproduced
  rights_status: ALLOWED_REPRODUCE
  final_png: assets/figures/sourced/src-fig-2-3/figure.png
  manifest: assets/figures/sourced/src-fig-2-3/source_figure_manifest.json
  attribution_note: assets/figures/sourced/src-fig-2-3/attribution_note.txt
  qa: assets/figures/sourced/src-fig-2-3/source_figure_qa.json
```

Khi không đạt:

```yaml
source_figure_result:
  figure_id: src-fig-2-3
  status: BLOCKED
  rights_status: BLOCKED_NO_LICENSE
  reason: Không tìm thấy license cho phép tái sử dụng figure
  fallback: Tạo figure nguyên gốc bằng scientific-diagram-renderer
```

# 10. Fail-safe

- Không bịa license.
- Không bịa permission.
- Không suy ra license từ logo Open Access.
- Không dùng source figure nếu metadata tài liệu chưa xác minh.
- Không dùng figure của bên thứ ba chỉ vì bài báo chính mang CC.
- Không dùng bản adaptation khi license ND.
- Không tự khẳng định sử dụng là phi thương mại nếu người dùng chưa xác nhận.
- Không OCR hàng loạt.
- Không tải nội dung qua cơ chế vượt paywall hoặc quyền truy cập.
- Không xóa DRM, watermark hoặc credit.
- Không báo PASS khi chỉ có citation mà chưa có rights evidence.
