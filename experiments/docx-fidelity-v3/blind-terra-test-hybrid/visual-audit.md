# Visual audit — host pass

Performed by: host session (not the build agent), 2026-08-19
Renderer: `officecli view <file> screenshot`, html render path (WSL2, Playwright Chromium 1228). No Word, so this is
HTML-approximate pagination, not native Word layout.
Compared: `output/test-computer-vision-hybrid.docx` (36 pages) against `../clean-inputs/test-computer-vision/template.docx` (8 pages)

Supersedes the `BLOCKED — VISUAL BACKEND` state in `final-report.md`. The build agent hit
`No headless browser available`, but Playwright Chromium 1228 is present under `~/.cache/ms-playwright` and the same
command succeeds from this session — the backend is available, the earlier probe environment did not see it.

## Evidence

| Artifact | Content |
|---|---|
| `render/template-contact.png` (8 pages), `render/output-contact.png` (36 pages) | whole-document contact sheets |
| `render/template-p1.png`, `render/output-p1.png` | cover page, template vs output |
| `render/output-p2.png` | the blank page ii |
| `render/template-p6.png`, `render/output-p3.png` | chapter-opening pages |
| `render/cmp-heading.png` | H1/H2 stacked, template over output |
| `render/output-p5.png`, `render/output-p6.png` | body prose and an imported table |

## Verdict

**REJECT** on role fidelity, though this build is materially better than the managed-manuscript sibling.

What is genuinely right: the cover is preserved pixel-for-pixel; both sections and the section-break carrier survive;
headers/footers and the roman/arabic page-number scheme are intact; automatic heading numbering from
`/numbering numId=1` still drives `CHƯƠNG 1.` / `1.1.` / `1.4.1.`; and the body role matches the template's
`Normal_style` exemplar exactly on measured values — justify, `spaceBefore 4pt`, `1.5x` line spacing,
`firstLineIndent 28.35pt` (= 567 twips), Times New Roman 14pt.

Three visible deltas remain, and the first was never looked at.

## Findings

### 1. Heading sizes are Markdown defaults, not template values

| Role | Template | Output |
|---|---|---|
| Heading 1 | 14pt (inherited, `effective.size.src = /styles/Normal`) | **18pt** direct |
| Heading 2 | 14pt (inherited) | **16pt** direct |
| Heading 3 | 14pt (inherited) | 14pt direct — correct |

The template is uniformly 14pt: `view stats` reports `fontSizeUsage {14pt: 164, 15pt: 4, 10pt: 4}` and no heading
anywhere carries a direct size. The output reports `{14pt: 69, 16pt: 6, 15pt: 4, 18pt: 3, 10pt: 1}` — the 18pt and
16pt entries are the imported H1s and H2s carrying Markdown's default sizes.

`render/cmp-heading.png` shows the consequence: the output's `CHƯƠNG 1. CƠ SỞ LÝ THUYẾT` is visibly ~30% larger than
the template's, and the 16pt justified H2 no longer fits one line — `1.1. Tầm quan trọng dữ liệu ảnh huấn luyện trong
thị giác máy` wraps, orphaning `tính`.

The repair loop found and fixed 65 first-line-indent findings and reported `final format-issue readback 0`. Heading
size was never compared to the exemplar, so a 0-finding readback coexists with the most visible defect in the
document.

Minor, same crop: the template's `CHƯƠNG 1.` auto-number prefix renders non-bold against a bold title; the output's
whole heading line is bold.

### 2. Blank page ii

Removing the stale front matter (`MỤC LỤC`, `DANH MỤC CÁC KÝ HIỆU`, `DANH MỤC CÁC HÌNH VẼ`) while preserving the
roman-numeral section carrier leaves page 2 empty except for its page number. See `render/output-p2.png`.

The policy required both the removal and the carrier, so no rule was broken — but a blank page in a delivered document
is the kind of thing a reader reports as a defect. It needs either an explicit policy decision to accept it, or a
recipe that collapses the emptied section.

### 3. Imported tables ignore the template's table exemplar

| | Template `/body/tbl[1]` | Output tables (9 of them) |
|---|---|---|
| column widths | `1671, 7172` — proportioned | equal split (`3023×3`, `2267×4`, …) |
| align | `center` | unset |
| tblLook | `01E0` with `firstRow`/`bandedRows` | absent |
| layout | `fixed` | unset |

Every imported table got Markdown's uniform column split and none of the template's table look. The template has
exactly one table to learn from, and its shape — a narrow label column against a wide description column — is
precisely the shape the 3- and 4-column imports needed.

## Checked and NOT a finding

The template defines a `Bảng biểu - title` caption style (centred italic). The source content contains no numbered
`Bảng N.` / `Hình N.` captions at all — only lead-in sentences such as "Bảng dưới đây tóm tắt…", which are body prose.
No caption role was owed, so none is claimed.

## What the gates should learn

1. Compare heading **size** against the exemplar's *effective* size, including the case where the exemplar's size is
   inherited and the import's is direct. "Zero format findings" meant zero findings of the one class that was checked.
2. Emptying a section is a pagination event. A structural gate that counts sections will not see the blank page a
   reader sees.
3. Table imports need the template's table exemplar applied — column proportions, alignment, and `tblLook` — not just
   valid borders.
