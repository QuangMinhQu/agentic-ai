# Template Contract: test_format_template.docx

## Outline

```
[DANH MỤC CÁC KÝ HIỆU, CHỮ VIẾT TẮT] (Normal)
[DANH MỤC CÁC HÌNH VẼ] (Normal)
GIỚI THIỆU (heading 1)
CƠ SỞ LÝ THUYẾT (heading 1)
  1.1. Tầm quan trọng dữ liệu ảnh huấn luyện trong thị giác máy tính (heading 2)
    1.1.1. Thu thập dữ liệu ảnh thủ công (heading 3)
KẾT LUẬN (heading 1)
TÀI LIỆU THAM KHẢO (heading 1)
```

## Style Inventory

| Style ID | w:name | Used | Declared Geometry |
|---|---|---|---|
| Normal | Normal | 30 paragraphs | size=14pt |
| Normalstyle | Normal_style | 3 paragraphs | align=both, spaceBefore=4pt, firstLineIndent=28.35pt |
| Bngbiu-title | Bảng biểu - title | 2 paragraphs | italic, align=center, spaceBefore=3pt, spaceAfter=3pt, size.cs=11pt |
| Heading1 | heading 1 | 4 paragraphs | bold, align=center, spaceBefore=6pt |
| Heading2 | heading 2 | 1 paragraph | bold, align=both, spaceBefore=6pt |
| Heading3 | heading 3 | 1 paragraph | bold, italic, align=both, spaceBefore=6pt |
| TOC1 | toc 1 | 6 paragraphs | bold, underline |
| TOC2 | toc 2 | 4 paragraphs | underline |
| TOC3 | toc 3 | 2 paragraphs | underline |
| TableofFigures | table of figures | 3 paragraphs | hangingIndent=28.05pt, spaceBefore=6pt |
| ListParagraph | List Paragraph | 1 paragraph | (reference entry, Arial font) |

**Defined total:** 680 styles
**Used total:** ~11 styles

## Verdict

**DIRECT-FORMATTED**

The template's style definitions mostly match rendered output, but:
- Title page paragraphs are on Normal style with direct formatting overrides (bold, center, size)
- Body text uses Normal_style custom style (not Normal) with firstLineIndent
- Reference entries use List Paragraph with Arial font (direct override)
- Heading styles are standard and truthful

## Roles

| Role | Style | Match | Why |
|---|---|---|---|
| title-main | Normal | Para, pattern `^BÁO CÁO CHUYÊN ĐỀ` | Main title, bold center on Normal |
| title-subtitle | Normal | Para, pattern `^NGHIÊN CỨU VÀ ĐÁNH GIÁ` | Subtitle, bold center 15pt on Normal |
| section-header | Normal | Para, pattern `^DANH MỤC CÁC` | Section headers, bold center |
| body-text | Normal_style | Para, pattern `^Nội dung` | Body paragraphs, justified with firstLineIndent |
| caption | Bảng biểu - title | Para, pattern `^Hình \d` | Figure captions, italic centered |
| reference | List Paragraph | Para, section `^TÀI LIỆU THAM KHẢO` | Reference entries under TÀI LIỆU THAM KHẢO |

## Table Situation

- 1 table present (11×2, abbreviations table)
- Table style: TableNormal (default)
- Table data is NOT a typographic role

## Gate Contract

- **font_whitelist:** Times New Roman, Arial
- **expected_tables:** 1
- **accepted non-defects:** Normal → Body Text + FirstParagraph rename; empty paragraphs disappear; image caption drift (CaptionedFigure/ImageCaption)

## Verification

- **visual_verification:** none (Qwen3.6-27B-GGUF has no vision; user should open the .docx or contact-sheet PNG themselves)
- **round-trip:** passed (expected diffs only)

## Map

- **path:** `experiments/templates/test_format_template.map.json`
- **styles:** 4 (Normal, Normal_style, Bảng biểu - title, List Paragraph)
- **roles:** 6
