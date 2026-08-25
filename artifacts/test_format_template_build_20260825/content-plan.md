# Kế hoạch nội dung

Nội dung: `inputs/content/test_noidung.md`
Cập nhật lần cuối: 2026-08-25

## Dàn ý nội dung

- H1 `CƠ SỞ LÝ THUYẾT`
  - H2 `Tầm quan trọng dữ liệu ảnh huấn luyện trong thị giác máy tính`
  - H2 `Các thách thức phổ biến liên quan đến dữ liệu`
  - H2 `Các lĩnh vực ứng dụng chính`
  - H2 `Các phương pháp sinh dữ liệu ảnh truyền thống`
    - H3 `Thu thập dữ liệu ảnh thủ công`
    - H3 `Tăng cường dữ liệu ảnh`
- H1 `ỨNG DỤNG VÀ ĐỊNH HƯỚNG PHÁT TRIỂN AI`
  - H2 `Tối ưu hóa hiệu năng và trí tuệ nhân tạo trên thiết bị biên`
  - H2 `Retrieval-Augmented Generation, quản lý tri thức và trách nhiệm AI`
- H1 `TÀI LIỆU THAM KHẢO`

## Sổ ánh xạ heading và component nguồn

| ID/thứ tự nguồn | Heading/component và payload/hash | Biểu diễn native/composite duy nhất | Anchor/sentinel đích | Recipe/readback/cleanup | Trạng thái |
|---:|---|---|---|---|---|
| H1-01..H1-03 | 3 H1 trong source | paragraph style Heading1 | managed zone | query heading/outline | SUPPORTED WITH REVIEW |
| H2-01..H2-06 | 6 H2 trong source | paragraph style Heading2 | managed zone | query paragraph + style readback | SUPPORTED WITH REVIEW |
| H3-01..H3-02 | 2 H3 trong source | paragraph style Heading3 | managed zone | query paragraph + style readback | SUPPORTED WITH REVIEW |
| P-001..P-046 | body paragraphs theo thứ tự | native paragraph | managed zone | query text/format | SUPPORTED WITH REVIEW |
| T-01..T-07 | 7 GFM tables | native rectangular table | managed zone | query table/row/cell | SUPPORTED WITH REVIEW |
| EQ-001..EQ-010 | 10 display `$$...$$` blocks | native display `equation` | `[[OCLI_V3_EQ_001]]`..`[[OCLI_V3_EQ_010]]` | add, move before sentinel, query text/mode, remove marker | SUPPORTED WITH REVIEW |
| IM-001..IM-025 | 25 inline `$...$` spans | chưa có native placement recipe | paragraph lân cận | không được thay đổi âm thầm | UNSUPPORTED |
| FIG-001 | `[Hình 1.1. ...]` text marker, không có asset | paragraph text giữ nguyên | managed zone | query source text | SUPPORTED WITH REVIEW |

## Các nhóm ngữ nghĩa

| Nhóm | Ranh giới/thứ tự | Chính sách vai trò mặc định | Nhóm con | Căn cứ rà soát |
|---|---|---|---|---|
| Thân bài chương | từ H1-01 đến trước H1-03 | heading/body/table/equation | 2 H1 chính và các H2/H3 | cây heading nguồn |
| Tài liệu tham khảo | H1-03 đến hết nguồn | heading/body | không | nhãn References nguồn |

## Ánh xạ nhóm vào vị trí đặt

| Nhóm | Slot/managed zone mục tiêu chính | Section vật lý | Hành động của policy | Lý do |
|---|---|---:|---|---|
| Toàn bộ manuscript | `main_manuscript` | 2 | replace | Nguồn là một bản thảo liên tục, không có section break nguồn. |

## Chính sách vai trò mặc định

| Nhóm | Heading | Body | Danh sách | Bảng | Tài liệu tham khảo |
|---|---|---|---|---|---|
| manuscript | style Heading1/2/3 theo cấp Markdown | Normal exemplar | Không có list Markdown đáng kể | bảng native chữ nhật | Normal trong nhóm References |

## Các ngoại lệ

| Ranh giới nội dung | Vai trò/thành phần | Slot/exemplar | Căn cứ đặt nội dung/rà soát |
|---|---|---|---|
| 10 display math blocks | native equation | equation exemplar + sentinel tương ứng | equation adapter và rehearsal add/move |
| 25 inline math spans | inline equation | không có | UNSUPPORTED; không âm thầm biến đổi |
| `[Hình 1.1...]` | caption-like source paragraph, không có asset | body/caption chưa có asset | giữ nguyên text nguồn; không lấy picture template làm thay thế |

## Thành phần không được hỗ trợ

| Ranh giới nội dung | Thành phần | Lý do | Cần người dùng quyết định |
|---|---|---|---|
| IM-001..IM-025 | inline equation placement | OfficeCLI `mode=inline` chưa chứng minh split/ghép run đúng vị trí | Có; nếu muốn chuyển đổi native inline math cần recipe/cho phép riêng. |

## Phần khuyết ở nguồn được policy xử lý

| Thành phần template không có ở nguồn | Quyết định của policy | Nguồn đã duyệt nếu sinh mới | Vị trí đặt/phép kiểm |
|---|---|---|---|
| Bìa/front matter | preserve | template | section/header/footer/field query |
| TOC/danh mục template | preserve, không refresh | template | ghi rõ cache có thể stale |
| Kết luận riêng | không generate | none | không sinh văn xuôi |
| Hình thật | không generate | none | không thay bằng media template |

## Các phép biến đổi đã được duyệt

| Nguồn | Trước | Sau | Thẩm quyền cho phép |
|---|---|---|---|
| Display math | `$$formula$$` | `[[OCLI_V3_EQ_NNN]]` trong staging rồi native equation | policy + equation adapter; EQ-007 dùng `\left`/`\right` thay `\big` sau warning parser; chỉ là kích thước ngoặc, ghi rõ trước/sau |
| Template manuscript | text cũ trong managed zone | replace bằng source | policy APPROVED |

## Transaction component và rollback

| Pha/adapter | File staging hoặc batch | Component/marker bị ảnh hưởng | Điều kiện promote | Trigger rollback | Bằng chứng sau cleanup |
|---|---|---|---|---|---|
| Replace zone | output copy + `replace-zone-batch.json` | text/table/picture/equation cũ trong zone | batch atomic, query và validate đạt | bất kỳ lỗi path/warning | output query không còn template body cũ |
| Markdown import | output copy + `content-staging.md` | headings/body/tables/equation markers | query đủ marker, validate | importer lỗi hoặc marker mất | marker manifest |
| Equation native | output copy, add + move | 10 equation nodes | query mode/text/order, validate | parser warning hoặc sai thứ tự | marker cleanup sau QA |

## Kiểm tra độ phủ

Mọi heading source (11) và mọi bảng (7) được ánh xạ một lần vào `main_manuscript`; 10 display equation có manifest riêng; 25 inline math có verdict `UNSUPPORTED`; marker hình được giữ nguyên text. Không có heading nguồn bị bỏ sót trong kế hoạch.
