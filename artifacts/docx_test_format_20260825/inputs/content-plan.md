# Kế hoạch nội dung

Nội dung: `inputs/component_figure_caption.md`
Cập nhật lần cuối: 2026-08-25

## Dàn ý nội dung

1. `# Figure and Caption Component Fixture`
2. `## Purpose` — một đoạn văn.
3. `## Vision Workflow` — một đoạn văn, component ảnh, caption, một đoạn văn ngay sau ảnh.

## Sổ ánh xạ heading và component nguồn

| ID/thứ tự nguồn | Heading/component và payload/hash | Biểu diễn native/composite duy nhất | Anchor/sentinel đích | Recipe/readback/cleanup | Trạng thái |
|---:|---|---|---|---|---|
| 1 | H1 `Figure and Caption Component Fixture` | Paragraph heading, ánh xạ vào tiêu đề nhóm tại slot body | `paraId=04C2E2D0` (heading `GIỚI THIỆU`) | `set paragraph` rồi query text/style; không tạo heading trùng | SUPPORTED WITH REVIEW |
| 2 | H2 `Purpose` + đoạn văn nguồn | Paragraph heading + body paragraph theo exemplar `Heading2`/`Normal_style` | `paraId=051169A1` và vùng body kế tiếp | native paragraph `set`; query text/style | SUPPORTED WITH REVIEW |
| 3 | H2 `Vision Workflow` + đoạn văn trước ảnh | Paragraph heading + body paragraph theo exemplar | `paraId=05E2D782`, `paraId=3B91656F` | native paragraph `set`; query text/style | SUPPORTED WITH REVIEW |
| 4 | Ảnh `../assets/computer-vision-workflow.png`, alt text đầy đủ | `picture` native inline + `caption` paragraph | `paraId=114C20C7` → `paraId=450E8917` | `set picture src/alt/width/height`; query `picture`; giữ `relId` mới | SUPPORTED WITH REVIEW |
| 5 | Caption `Figure 1. ...` | Caption paragraph giữ `STYLEREF`/`SEQ` field của exemplar; thay run văn bản caption | `paraId=450E8917` | `set` các run text, query field/caption text; không xoá bookmark | SUPPORTED WITH REVIEW |
| 6 | Đoạn ngay sau figure | Body paragraph theo exemplar `Normal_style` | `paraId=4C9C80FE` | `set paragraph text`; query text/style | SUPPORTED WITH REVIEW |

## Các nhóm ngữ nghĩa

| Nhóm | Ranh giới/thứ tự | Chính sách vai trò mặc định | Nhóm con | Căn cứ rà soát |
|---|---|---|---|---|
| Fixture heading | H1 rồi Purpose/Vision heading | heading exemplar tương ứng | Không | Cây heading nguồn |
| Prose | Purpose, Vision Workflow, đoạn sau ảnh | body exemplar `Normal_style` | Không | Thứ tự Markdown |
| Figure composite | ảnh → caption → đoạn sau ảnh | picture + caption native | alt text là metadata, không hiển thị | Component-support và component-adapters |

## Ánh xạ nhóm vào vị trí đặt

| Nhóm | Slot/managed zone mục tiêu chính | Section vật lý | Hành động của policy | Lý do |
|---|---|---:|---|---|
| Fixture heading/prose | strict slot body scaffold trong section 2, anchors `04C2E2D0`–`4C9C80FE` | 2 | replace text trong các node đã có; không đổi carrier | Template có exemplar và paraId ổn định |
| Figure composite | strict slot `figure_caption_01`, `114C20C7`–`450E8917` | 2 | replace media, preserve fields/bookmark | Đúng component đã có trong template |

## Chính sách vai trò mặc định

| Nhóm | Heading | Body | Danh sách | Bảng | Tài liệu tham khảo |
|---|---|---|---|---|---|
| Fixture heading/prose | Heading1/Heading2 exemplar hiện hữu | `Normal_style` exemplar hiện hữu | Không có | Không có | Không có |

## Các ngoại lệ

| Ranh giới nội dung | Vai trò/thành phần | Slot/exemplar | Căn cứ đặt nội dung/rà soát |
|---|---|---|---|
| Ảnh Markdown | `picture` native inline | `114C20C7` | Importer ảnh không đủ; dùng native OfficeCLI |
| Caption Markdown | caption hiển thị + `STYLEREF`/`SEQ` | `450E8917` | Giữ field/bookmark của template |
| Alt text | accessibility metadata | picture `alt` | Không thay bằng caption hiển thị |

## Thành phần không được hỗ trợ

| Ranh giới nội dung | Thành phần | Lý do | Cần người dùng quyết định |
|---|---|---|---|
| Không có | Không có | Tất cả thành phần nguồn đã có rehearsal native hoặc exemplar | Không |

## Phần khuyết ở nguồn được policy xử lý

| Thành phần template không có ở nguồn | Quyết định của policy | Nguồn đã duyệt nếu sinh mới | Vị trí đặt/phép kiểm |
|---|---|---|---|
| TOC, field, bookmark, nội dung template còn lại | preserve | none | query inventory trước/sau |

## Các phép biến đổi đã được duyệt

| Nguồn | Trước | Sau | Thẩm quyền cho phép |
|---|---|---|---|
| Ảnh | asset tương đối trong Markdown | embedded `picture` native | media thuộc component slot |
| Caption numbering | chữ `Figure 1.` nguồn | giữ field numbering template, thay phần chữ mô tả | strict-slot, không xoá field |

## Transaction component và rollback

| Pha/adapter | File staging hoặc batch | Điều kiện promote | Trigger rollback | Bằng chứng sau cleanup |
|---|---|---|---|---|
| Ảnh–caption | bản copy rehearsal riêng, sau đó output copy | validate + picture/caption/field query đạt | warning, mất field/bookmark, sai thứ tự | không còn marker Markdown; ảnh có relId và alt |

## Kiểm tra độ phủ

Mọi heading, đoạn văn, ảnh, caption và đoạn sau ảnh của nguồn đều có một dòng ánh xạ duy nhất ở trên. Không dùng Markdown importer cho ảnh; marker nguồn không được xuất hiện trong output.
