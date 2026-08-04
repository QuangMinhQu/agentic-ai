# Template Contract — test_format_template.docx

Generated: 2026-08-03

## Outline

```
57 paragraphs │ 1 table │ 1 image │ 18 empty paragraphs
├── "v" (header) / "51" (header)
├── [32] "DANH MỤC CÁC KÝ HIỆU, CHỮ VIẾT TẮT" (Normal) — 11 table cells follow
├── [36] "DANH MỤC CÁC HÌNH VẼ" (Normal)
├── [43] "GIỚI THIỆU" (heading 1)
├── [45] "CƠ SỞ LÝ THUYẾT" (heading 1)
│   ├── [46] "Tầm quan trọng dữ liệu ảnh huấn luyện trong thị giác máy tính" (heading 2)
│       ├── [51] "Thu thập dữ liệu ảnh thủ công" (heading 3)
├── [54] "KẾT LUẬN" (heading 1)
├── [56] "TÀI LIỆU THAM KHẢO" (heading 1)
```

## Style Inventory — used styles

| styleId | w:name | count | type | declared props |
|---|---|---|---|---|
| `Normal` | `Normal` | 30 | paragraph | 14pt; docDefaults: Times New Roman |
| `Normalstyle` | `Normal_style` | 3 | paragraph | 14pt, firstLineIndent=28.35pt, lineSpacing=1.5x, align=both |
| `Heading1` | `heading 1` | 4 | paragraph | bold, center, spaceBefore=6pt, lineSpacing=1.5x, outlineLvl=0, numId=1 |
| `Heading2` | `heading 2` | 1 | paragraph | bold, both, spaceBefore=6pt, lineSpacing=1.5x, numId=1, ilvl=1, keepNext |
| `Heading3` | `heading 3` | 1 | paragraph | bold+italic, both, spaceBefore=6pt, lineSpacing=1.5x, numId=1, ilvl=2 |
| `TOC1` | `toc 1` | 6 | paragraph | bold, spaceBefore=6pt, tab right leader dot |
| `TOC2` | `toc 2` | 4 | paragraph | spaceBefore=6pt, leftIndent=13.9pt, tab right leader dot |
| `TOC3` | `toc 3` | 2 | paragraph | spaceBefore=6pt, firstLineIndent=28.35pt, tab left + tab right leader dot |
| `TableofFigures` | `table of figures` | 3 | paragraph | bold.cs, spaceBefore=6pt, hangingIndent=28.05pt, leftIndent=28.05pt |
| `ListParagraph` | `List Paragraph` | 1 | paragraph | font.ea=Arial, size.cs=11pt, leftIndent=54pt, numId=23 |
| `Bngbiu-title` | `Bảng biểu - title` | 2 | paragraph | italic, center, size.cs=11pt, spaceBefore/After=3pt, lineSpacing=1.2x |

**680 styles defined, 11 used.** The remaining 669 are noise (xl###, Char..., BodyText###, etc.).

## Font Defaults

- `docDefaults`: **Times New Roman** (ascii, hAnsi, eastAsia, cs all set to Times New Roman)
- `Normal`: inherits docDefaults; font size 14pt
- **font_whitelist**: `Times New Roman`, `Arial`

## Verdict: DIRECT-FORMATTED

Named styles (Heading1-3, toc 1-3, List Paragraph, Normal_style, Bảng biểu-title, table of figures) **faithfully match** their measured rendering. However:

- **The document title** ("NGHIÊN CỨU VÀ ĐÁNH GIÁ…") sits on **Normal** with direct formatting `size=15pt, bold=True, align=center` — no named style reaches it. This is **cluster #9** in the role analysis.
- **Table cells** carry direct formatting (`spaceBefore=6pt`, `spaceBefore=6pt widowControl=False`, `align=justify spaceBefore=6pt`) — this is **data**, not a typographic role.

## Roles

| # | cluster | id | style | match | why |
|---|---|---|---|---|---|
| 1 | 9 | `title` | `Tpl Title` | `Header level=1 index=1` | the first H1 is the document title (15pt bold centred). Demoted to a styled paragraph to prevent heading numbering from shifting every real section. |

## Table Situation

- 1 table (11×2): abbreviation list. Uses direct formatting in cells — **data, not a role**.
- Table style: `TableGrid` (Normal Table).

## Pandoc Lens B — styles pandoc can reproduce

All used custom styles survive pandoc's docx→native round-trip:
`toc 1`, `toc 2`, `toc 3`, `table of figures`, `Normal_style`, `Bảng biểu - title`, `List Paragraph`, `Hyperlink`.

**Title paragraph does NOT appear** — it is direct-formatted on Normal.

## Gate Notes

- Round-trip diff: `Normal` → `Body Text` + `FirstParagraph` (expected pandoc behaviour); `Bảng biểu-title` 2→1 (pandoc wraps caption in `CaptionedFigure`/`ImageCaption`). All non-defects.
- `visual_verification: none` — model cannot read images; user should open `/tmp/template_screenshot.png` or the .docx directly.

```
contract: TEMPLATE_CONTRACT.md
map:      experiments/templates/test_format_template.map.json
verdict:  DIRECT-FORMATTED
font_whitelist: Times New Roman, Arial
visual_verification: none
```
