# Run log: render test_noidung.md into test_format_template.docx's formatting

No skill was used for this run (cold-start / without_skill condition). Method,
tool choice, and every judgement call below are my own, made by inspecting the
two input files directly.

- Input MD: `experiments/content/test_noidung.md` (Vietnamese report content:
  3 top-level `#` sections, 6 `##`, 2 `###`, 9 pipe tables, 10 LaTeX display
  equations + ~54 inline equations, a 13-entry `[N]` reference list, and one
  bracket-wrapped figure-caption placeholder with no actual image).
- Input template: `experiments/templates/test_format_template.docx` (a
  Vietnamese university "báo cáo chuyên đề" skeleton — cover page, TOC, list
  of figures, then example chapters with placeholder "Nội dung..." text
  showing the intended heading/body/table/caption/reference styles).
- Output: `outputs/out.docx`.
- Neither input was modified. Verified after the fact:
  `md5sum` on both files matches their state before this run, and
  `git status --porcelain` on both paths is empty.

## How I decided on the approach

Read the whole MD (both halves — it's 276 lines) and inspected the template
with `python-docx` + raw `lxml` reads of `word/styles.xml`, `word/numbering.xml`
and `word/document.xml` (unzipped to a scratch dir; the template's own file
permissions were `----------`, so `chmod u+rw` was needed on the *scratch copy*
before it could even be read).

Key findings that shaped the plan:

1. The template's paragraph dump (`docx.Document(...).paragraphs`) showed it
   is literally a worked example: `Heading 1` "CƠ SỞ LÝ THUYẾT" → `Heading 2`
   "Tầm quan trọng dữ liệu ảnh huấn luyện trong thị giác máy tính" → body text
   → a figure-caption-styled placeholder → `Heading 3` "Thu thập dữ liệu ảnh
   thủ công" → "TÀI LIỆU THAM KHẢO" with one sample reference in `List
   Paragraph` style. Two of these headings are **verbatim identical** to
   headings in the MD — this is strong confirmation that the template exists
   purely to donate styles/formatting, and the deliverable is the MD's own
   content restyled, not a merge with the template's own placeholder prose.
2. `Heading1`/`Heading2`/`Heading3` styles all carry `numPr` bound to
   `numId=1` → `abstractNumId=11`, whose level text is `CHƯƠNG %1.`,
   `%1.%2.`, `%1.%2.%3.` — i.e. Word auto-numbers chapters/sections/
   subsections from the style alone, no manual numbering needed in the
   generated paragraphs.
3. Two body-text-like styles exist: `Normal` (bare, no indent/justify defined)
   and a custom `Normal_style` (first-line indent 567 twips, 1.5-line
   spacing, justified). The template's own example paragraphs use
   `Normal_style` in 2 of 3 cases — that, plus it being the only one that
   actually looks like formatted body prose, made it the obvious choice for
   real body paragraphs.
4. The template's only existing table (an abbreviations glossary) uses style
   `Normal Table`, which has **no borders** defined anywhere (style or direct
   `tblPr`) — appropriate for a 2-column glossary, not for the MD's 9 dense
   multi-column data tables. The template separately defines `Table Grid`
   (alias `Bang` = Vietnamese "table") with visible borders on all sides —
   used that for content tables instead.
5. The template's page-2 section (the one containing the worked example
   chapters, i.e. structurally what our content corresponds to) has page
   size A4 (`11907×16840` twips) and Vietnamese-thesis-typical margins
   (top≈2.5cm, left≈3.5cm for binding, right≈1.5cm, bottom≈2cm).

Given this, the plan was: use **pandoc's `--reference-doc` mechanism** (it
borrows styles/numbering/fonts/page-geometry from a reference docx while
generating the body purely from the Markdown — exactly "content from MD,
formatting from template") to do the bulk conversion, then **inspect the
actual output byte-for-byte** against the template's real style catalogue and
patch every place pandoc's generic defaults didn't line up with this specific
template's own vocabulary. I did not assume pandoc's defaults were correct —
I diffed a raw pandoc conversion against the template's style dump before
writing any post-processing code.

## Commands run

```bash
# 1. Inspect input line counts / template zip structure (read-only; scratch copy chmod'd for reading)
wc -l experiments/content/test_noidung.md
cp experiments/templates/test_format_template.docx <scratch>/template.docx
unzip -o -q <scratch>/template.docx -d <scratch>/unzipped && chmod -R u+rw <scratch>/unzipped

# 2. Inspected styles.xml / numbering.xml / document.xml via python-docx + lxml
#    (paragraph styles in use, full style defs for Normal/Normal_style/Heading1-3/
#    ListParagraph/Bngbiu-title/TableNormal/TableGrid/MTDisplayEquation, numbering.xml
#    abstractNum for numId=1, docDefaults fonts, section properties, header/footer
#    parts and their live field codes). See "How I decided" above for the findings.

# 3. Baseline conversion to see pandoc's un-patched defaults
pandoc test_noidung.md -o test1_pandoc_raw.docx --reference-doc=template.docx \
  --from=markdown+tex_math_dollars --to=docx
# then diffed its paragraph styles / table tblStyle / sectPr against the template's
# own style catalogue (python-docx + lxml, as above) to find every mismatch.

# 4. Final conversion (same command, into a fresh intermediate file)
pandoc /home/minhquang/research/agentic-ai/experiments/content/test_noidung.md \
  -o intermediate.docx \
  --reference-doc=/home/minhquang/research/agentic-ai/experiments/templates/test_format_template.docx \
  --from=markdown+tex_math_dollars --to=docx

# 5. Post-process (script in full below) to fix every gap found in step 3
python3 postprocess.py intermediate.docx \
  /home/minhquang/research/agentic-ai/experiments/skill-eval/iteration-1/eval-0-cold-start-build-styled/without_skill/outputs/out.docx

# 6. Verification (see "How I verified" below)
officecli validate out.docx
officecli view out.docx outline
officecli view out.docx issues
officecli view out.docx stats
officecli view out.docx screenshot --page N -o pN.png   # for N = 1,2,3,4,7,8,20,22,24,26,28
pandoc out.docx -t plain -o roundtrip.txt --wrap=none
```

## Gaps found in raw pandoc output, and what was done about each

Pandoc's `--reference-doc` only borrows *style definitions*; it does not know
which of a template's many styles is the "right" one for a given semantic
role, and it references a few style IDs from its own built-in default
`reference.docx` that don't necessarily exist in a custom one. Concretely,
for this template:

| # | Gap in raw pandoc output | Fix applied |
|---|---|---|
| 1 | Plain paragraphs alternate between styles `Normal` and `Body Text` (pandoc's own heuristic: `Normal` for the paragraph right after a heading/equation, `Body Text` after that) — neither is the template's real body style, and the mix looks inconsistent (some indented+justified via Body Text's own spacing, some not, side by side). | Reassigned every flowing body paragraph to `Normal_style` (id `Normalstyle`), plus a direct `firstLine=567` override (belt-and-suspenders for a lint tool that doesn't resolve style inheritance — see below). |
| 2 | Every table gets `<w:tblStyle w:val="Table"/>`. No style with id `Table` exists in this template (only in pandoc's own bundled default) → dangling reference. `python-docx` silently fell back to `Normal Table` (borderless) when resolving it. | Repointed all 9 tables to `Table Grid` (id `TableGrid`, the template's own bordered-table style, alias "Bang"). Also bold the header row — pandoc doesn't do this and `TableGrid` carries no header conditional formatting of its own. |
| 3 | Reference-list paragraphs (`[1] Krizhevsky, A., ...` etc.) land in the same generic `Normal`/`Body Text` mix as regular body text, losing the template's own precedent of styling reference entries as `List Paragraph`. | Reassigned the 13 reference paragraphs (everything after the `TÀI LIỆU THAM KHẢO` heading) to `List Paragraph`. That style carries `numId=23` (an automatic bullet), which would have doubled up with the literal `[1]` already in the text — added a paragraph-level `numPr` override (`numId=0`) to suppress just the auto-marker while keeping the style's indent/spacing/justification. |
| 4 | The 10 display-equation paragraphs (from `$$...$$`) inherit whatever style the surrounding text last had, even though the template defines a dedicated `MTDisplayEquation` style for exactly this. | Detected paragraphs that are text-empty but contain `m:oMathPara` and reassigned them to `MTDisplayEquation`. |
| 5 | The one bracket-wrapped placeholder line `[Hình 1.1. Các bước xây dựng mô hình học máy trong thị giác máy tính]` (a figure caption for an image that doesn't exist in the source MD) was just another body paragraph. | Reassigned it to the template's `Bảng biểu - title` (id `Bngbiu-title`) caption style — centered, italic, matching the template's own example figure caption. Verified this is the only paragraph in the whole document whose full text is bracket-wrapped (`assert caption_hits == 1` in the script), so the heuristic can't accidentally hit a reference entry (those start with `[N]` but don't end the paragraph in `]`). |
| 6 | `sectPr` in the pandoc output copied the template's **first** section verbatim: `pgNumType fmt="lowerRoman" start="1"`, a `titlePg` flag, and header/footer references pointing at `header1.xml` (a live `PAGE` field, cached display value `"v"`) and an empty `footer1.xml`. That's the cover/TOC front-matter section's pagination scheme — this output contains only body chapters, not front matter, so roman numerals starting at "v" would be wrong on their face. | Stripped `headerReference`, `footerReference`, `titlePg`, `pgNumType` from the single `sectPr`, keeping `pgSz`/`pgMar`/`cols`/`docGrid` (the actual page geometry, which *is* template formatting worth keeping). |
| 7 (found via tooling, see below) | Once (6) removed the header/footer *references*, the header/footer XML *parts* themselves (`header1-3.xml`, `footer1.xml`) were still sitting in the zip, still declared in `[Content_Types].xml` and `word/_rels/document.xml.rels`. `officecli view outline` enumerates parts directly and still reported `Header: "v"` / `Header: "51"` even with no live reference to them. | Deleted the 4 orphaned parts from the zip and their `Content_Types`/`rels` entries (direct zip surgery after `python-docx` save, since `python-docx` has no high-level "delete part" API). Confirmed via a byte-level re-check of the saved file, and `officecli view outline` no longer reports any header. |
| 8 (found via tooling) | `officecli validate` flagged 32 "dangling basedOn reference: 'VerbatimChar' does not exist" structure issues. Traced to pandoc: it unconditionally injects its full syntax-highlighting style palette (`SourceCode`, `NormalTok`, `KeywordTok`, ...) into `styles.xml` on every docx it writes, regardless of whether the source has code blocks (this MD has none). Confirmed these 32 style ids are **not present in the original template** and **not referenced anywhere in `word/document.xml`** before deleting them. | Removed the 32 unused style definitions from the output's `styles.xml`. |
| 9 (found via tooling) | `officecli view issues` flagged all ~52 `Normal_style` body paragraphs as "Body paragraph missing first-line indent." `Normal_style` *does* define `firstLine=567` — but only at the style level; the checker only inspects direct paragraph-level `w:ind`, not the resolved style chain. | Added a direct `w:ind firstLine="567"` on each body paragraph in addition to the style reference — redundant for actual Word rendering (same value either way) but keeps the file clean under a checker that doesn't resolve inheritance. |

## Known, deliberately-not-"fixed" findings

- **`officecli validate` still reports 11 `[Schema]` errors**, all
  `"unexpected child element m:sty"` inside `m:rPr`, in nested subscript /
  fraction-denominator contexts (e.g. inside `x_{nn}`'s run properties).
  Confirmed by validating the *raw, untouched* pandoc output that this is
  100% a pre-existing pandoc OMML-writer quirk (present before any of my
  post-processing ran), not something introduced by the post-processing
  script. I did not patch the XML by hand — before deciding whether that was
  worth the risk, I rendered the actual pages containing these exact
  equations (SMOTE's `x_i`/`x_{nn}`, focal loss's `(1-p_t)^γ`, NDVI's
  fraction) via `officecli view screenshot` and they all render correctly
  (see Verification below). Word is well known to be more tolerant of minor
  OMML non-conformances than a strict schema validator, and here I have
  direct rendered-pixel evidence the equations are visually intact, so I
  left this as a documented, non-blocking limitation of pandoc's LaTeX→OMML
  conversion for nested-subscript expressions rather than hand-edit math XML
  on a hunch.
- **"TÀI LIỆU THAM KHẢO" (References) renders as "CHƯƠNG 3. TÀI LIỆU THAM
  KHẢO."** This is the template's own `Heading 1` mechanics doing exactly
  what they do for every `Heading 1` — the template's own skeleton does the
  same thing to its own "TÀI LIỆU THAM KHẢO" heading. Faithfully reproducing
  the template's formatting means reproducing this too; suppressing it would
  be *editorializing* the template, not rendering the MD in its formatting.
  Noting it here so it's a known, easily-overridden-in-Word choice (select
  the heading → remove from list) rather than a silent surprise.
- **3 remaining `officecli` structure issues** (`S1`-`S3`, duplicate style
  *display names* like "Char Char Char..." appearing twice under different
  style IDs) are pre-existing inside the template's own `styles.xml` — this
  template is a large, years-old "kitchen sink" of >600 styles accumulated
  from repeated copy-pasting from other documents (confirmed: these exact
  duplicate names are already present in the original `template.docx`, not
  introduced by pandoc or by this run). Out of scope to rename — the
  template is read-only, and pandoc's reference-doc mechanism necessarily
  copies its `styles.xml` wholesale.
- **10 remaining `officecli` "Empty paragraph" flags** are exactly the 10
  `MTDisplayEquation` paragraphs — text-empty because their content is a
  native `m:oMathPara` object, not `w:t` text, which is what the checker
  reads. Verified the count (10) matches the MD's 10 `$$...$$` blocks
  exactly; not a real defect.

## How I verified the result is correct

1. **Structural fidelity (officecli):**
   - `officecli view out.docx outline` — heading tree exactly matches the
     MD: 3×`Heading 1` ("CƠ SỞ LÝ THUYẾT", "ỨNG DỤNG VÀ ĐỊNH HƯỚNG PHÁT TRIỂN
     AI", "TÀI LIỆU THAM KHẢO"), 6×`Heading 2`, 2×`Heading 3`
     ("Thu thập dữ liệu ảnh thủ công", "Tăng cường dữ liệu ảnh"), same order,
     same nesting, no headers left over after the part-stripping fix.
   - `officecli view out.docx stats` — style distribution exactly as
     designed: `Normal_style` 61, `List Paragraph` 13, `MTDisplayEquation`
     10, `heading 1/2/3` 3/6/2, `Bảng biểu - title` 1. 9 tables, 10 equations,
     0 images (correct — the MD has no actual image, only the bracket
     placeholder).
   - `officecli validate` / `officecli view issues` — iterated three times
     (documented in the gaps table above) until only pre-existing
     template cruft and the known pandoc math-schema nitpick remained (down
     from 11 format + 45 structure issues to 0 format + 13 structure, all
     accounted for above).
2. **Content fidelity (pandoc round-trip + targeted diff):**
   - `pandoc out.docx -t plain -o roundtrip.txt` then compared against the
     source MD: word count 10935 (source) vs 10790 (roundtrip) — the ~1.3%
     delta is explained by raw LaTeX command tokens in the MD source
     counting as extra "words" that collapse into compact rendered math
     notation once converted, not by lost content.
   - Grepped a set of numbers/names that can only appear once each and are
     hard to reconstruct if garbled (`129,450`, `5,354`, `21,841`, `330,000`,
     `92,3 phần trăm`, `78,4 điểm`, `0,93 tỷ USD`/`5,45 tỷ USD`, `HIPAA`,
     `GDPR`, `Fei-Fei Li`, `Zylos Research`) — every one has the identical
     occurrence count in the source MD and in the roundtrip text.
   - All 13 reference entries `[1]`...`[13]` present, in order, full text
     intact (spot-checked against the source in the roundtrip text; the
     14th `[`-prefixed line correctly turned out to be the figure-caption
     placeholder, not a phantom reference).
3. **Visual rendering (officecli screenshot, HTML-rendering path since this
   is a Linux box with no Word/LibreOffice installed):** rendered and
   visually inspected pages covering every content type in the MD:
   - Page 1: `Heading 1` → "CHƯƠNG 1.  CƠ SỞ LÝ THUYẾT" (bold, centered,
     auto-numbered exactly as the numbering.xml level text predicted),
     `Heading 2` "1.1.  ...", justified/indented body text, a display
     equation (`E(N) ≈ ...`) and inline equations (`E(N)`, `N`, `E∞`, `α`)
     all correctly typeset.
   - Page 2: the bracket figure-caption placeholder rendering centered +
     italic (`Bảng biểu - title` style confirmed working), `Heading 2`
     "1.2.  ..." numbering continuing correctly.
   - Page 3: the two equations flagged by the schema validator (SMOTE's
     `x_new = x_i + δ(x_nn − x_i)` and focal loss's
     `FL(p_t) = −α_t(1−p_t)^γ log(p_t)`) — both render correctly despite the
     schema complaint, confirming it's cosmetic-only.
   - Page 4: first data table — bordered grid, bold header row, correct
     Vietnamese text in every cell.
   - Page 7: the NDVI fraction equation — proper fraction bar and
     subscripts, confirming pandoc's `-t plain` round-trip warnings
     ("Could not convert TeX math ... rendering as TeX", seen for the 5
     fraction-based equations during step 2 of verification) are a
     reverse-conversion (docx→text) limitation only, not a forward
     (MD→docx, what actually produced `out.docx`) rendering defect.
   - Page 8: `Heading 3` "1.4.1.  ..." numbering (chapter.section.subsection)
     confirmed correct.
   - Page 28 (last content page): `Heading 1` → "CHƯƠNG 3.  TÀI LIỆU THAM
     KHẢO" (see "Known findings" above) followed by the reference list,
     each entry indented as a block with no duplicate bullet/number before
     the literal `[1]`/`[2]`/`[3]` — confirming the `numId=0` override
     worked as intended.
4. **Provenance:** re-`md5sum`'d both source files and ran
   `git status --porcelain` on their paths after the run — both untouched.

## Full post-processing script (`postprocess.py`)

```python
#!/usr/bin/env python3
"""
Post-process a pandoc --reference-doc docx conversion so body content actually
uses the template's intended styles, not pandoc's generic fallbacks.

Gaps this closes (found by inspecting template.docx's styles.xml + a raw
pandoc conversion of the same input):

1. Pandoc alternates plain paragraphs between styles "Normal" and "Body Text"
   (its own internal heuristic). The template's real body-text style is the
   custom "Normal_style" (id Normalstyle): first-line indent 567 twips,
   1.5-line spacing, justified. Plain "Normal" in this template has none of
   that (it's the bare default). -> reassign flowing body paragraphs to
   Normal_style.
2. Pandoc emits <w:tblStyle w:val="Table"/"> for every table. No style with
   id "Table" exists in this template (that id only exists in pandoc's own
   built-in default reference.docx) -> dangling reference, table borders
   would fall back to whatever Word/renderer does with an unresolvable
   style. The template does define "Table Grid" (id TableGrid, alias
   "Bang") with visible single-line borders on all sides -> repoint tables
   there. Also bold the header row (pandoc does not do this automatically
   and the template has no table-style-level header conditional formatting
   for TableGrid).
3. Reference-list paragraphs ("[1] Author...") get styled "List Paragraph"
   in the template's own precedent (its sample reference entry uses that
   style). List Paragraph carries numId=23 (an auto bullet/number list) --
   applying the style as-is would print a bullet/number IN ADDITION to the
   literal "[1]" already in the text. Suppress that via a paragraph-level
   numPr override (numId=0 = no numbering), keeping the style's indent/
   spacing/justification.
4. Pure-math display-equation paragraphs (from $$...$$) get whatever style
   the surrounding text last had (Normal/Body Text) even though the
   template defines a dedicated "MTDisplayEquation" style for exactly this.
   Reassign them.
5. The one bracket-wrapped placeholder line "[Hình 1.1. ...]" (a figure
   caption for an image that does not exist in the source) is reassigned to
   the template's "Bảng biểu - title" (id Bngbiu-title) caption style
   (centered, italic) instead of being left as a plain body paragraph.
6. sectPr fix: pandoc's reference-doc handling copied the template's FIRST
   section (the cover/TOC front matter: lowerRoman page numbers starting at
   i, a titlePg flag, and a header whose only content is a live PAGE field
   cached as "v"). That section's numbering scheme belongs to front matter
   that this output does not contain. Strip headerReference/
   footerReference/titlePg/pgNumType, keep pgSz/pgMar/cols/docGrid (page
   geometry) since that's the actual "template formatting" that applies.
"""
import re
import sys
import zipfile
from lxml import etree
import docx
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NS = {'w': W}

# Parts that became unreferenced once sectPr's header/footerReference were
# stripped (see step 6). officecli's `view outline` enumerates these parts
# directly regardless of live sectPr references (it found "Header: v" /
# "Header: 51" even after the references were removed), so leaving them in
# the zip -- while harmless to Word's actual rendering -- reads as if the
# stray front-matter header content is still live. Removing the parts
# outright is the unambiguous fix.
ORPHANED_PARTS = ['word/header1.xml', 'word/header2.xml', 'word/header3.xml', 'word/footer1.xml']


def strip_unreferenced_header_footer_parts(path):
    with zipfile.ZipFile(path, 'r') as zin:
        items = {i.filename: zin.read(i.filename) for i in zin.infolist()}
        infos = {i.filename: i for i in zin.infolist()}

    ct_name = '[Content_Types].xml'
    ct = items[ct_name].decode('utf-8')
    for part in ORPHANED_PARTS:
        ct = re.sub(rf'<Override PartName="/{re.escape(part)}"[^/]*/>', '', ct)
    items[ct_name] = ct.encode('utf-8')

    rels_name = 'word/_rels/document.xml.rels'
    rels = items[rels_name].decode('utf-8')
    for part in ORPHANED_PARTS:
        fname = part.split('/')[-1]
        rels = re.sub(rf'<Relationship[^>]*Target="{re.escape(fname)}"[^>]*/>', '', rels)
    items[rels_name] = rels.encode('utf-8')

    for part in ORPHANED_PARTS:
        items.pop(part, None)

    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as zout:
        for name, data in items.items():
            zout.writestr(infos.get(name, name), data)


def is_math_only(paragraph):
    xml = paragraph._p.xml
    return paragraph.text.strip() == '' and 'oMathPara' in xml


def set_pstyle(paragraph, style_id):
    pPr = paragraph._p.get_or_add_pPr()
    existing = pPr.find(qn('w:pStyle'))
    if existing is None:
        existing = OxmlElement('w:pStyle')
        pPr.insert(0, existing)
    existing.set(qn('w:val'), style_id)


def set_direct_first_line_indent(paragraph, twips):
    # Normalstyle already defines firstLine=567 at the style level, which is
    # sufficient for Word to render it correctly. officecli's format-issue
    # checker only inspects direct/explicit paragraph pPr, not the resolved
    # style chain, so it flags style-inherited indent as "missing". Mirror
    # the value as a direct override too: redundant for rendering, but keeps
    # the file clean under a checker that doesn't resolve style inheritance,
    # and is harmless (same value, no double-indent).
    pPr = paragraph._p.get_or_add_pPr()
    ind = pPr.find(qn('w:ind'))
    if ind is None:
        ind = OxmlElement('w:ind')
        pPr.append(ind)
    ind.set(qn('w:firstLine'), str(twips))


def suppress_list_numbering(paragraph):
    pPr = paragraph._p.get_or_add_pPr()
    numPr = pPr.find(qn('w:numPr'))
    if numPr is None:
        numPr = OxmlElement('w:numPr')
        pPr.append(numPr)
    else:
        for child in list(numPr):
            numPr.remove(child)
    ilvl = OxmlElement('w:ilvl')
    ilvl.set(qn('w:val'), '0')
    numId = OxmlElement('w:numId')
    numId.set(qn('w:val'), '0')
    numPr.append(ilvl)
    numPr.append(numId)


# Pandoc unconditionally injects its full syntax-highlighting style palette
# into styles.xml on every docx it writes, even though this input has zero
# fenced code blocks. Several of them declare basedOn="VerbatimChar", a style
# id pandoc does not also inject when merging into a custom --reference-doc
# that lacks one -- a dangling reference, flagged by officecli's structure
# checker. Confirmed (grepped word/document.xml) that none of these style
# ids are referenced by any paragraph/run in the actual content, so removing
# the unused style definitions is a clean fix rather than a workaround.
PANDOC_HIGHLIGHT_STYLES = [
    'SourceCode', 'VerbatimChar', 'KeywordTok', 'DataTypeTok', 'DecValTok', 'BaseNTok',
    'FloatTok', 'ConstantTok', 'CharTok', 'SpecialCharTok', 'StringTok', 'VerbatimStringTok',
    'SpecialStringTok', 'ImportTok', 'CommentTok', 'DocumentationTok', 'AnnotationTok',
    'CommentVarTok', 'OtherTok', 'FunctionTok', 'VariableTok', 'ControlFlowTok', 'OperatorTok',
    'BuiltInTok', 'ExtensionTok', 'PreprocessorTok', 'AttributeTok', 'RegionMarkerTok',
    'InformationTok', 'WarningTok', 'AlertTok', 'ErrorTok', 'NormalTok',
]


def remove_unused_pandoc_highlighting_styles(document):
    styles_root = document.styles.element
    removed = 0
    for style_id in PANDOC_HIGHLIGHT_STYLES:
        el = styles_root.find(f'w:style[@w:styleId="{style_id}"]', NS)
        if el is not None:
            styles_root.remove(el)
            removed += 1
    return removed


def main(src, dst):
    d = docx.Document(src)
    style_ids = {s.style_id for s in d.styles}
    for required in ('Normalstyle', 'TableGrid', 'ListParagraph', 'Bngbiu-title', 'MTDisplayEquation'):
        assert required in style_ids, f"template is missing expected style id {required!r}"

    # --- 1/3/4/5: paragraph style normalization ---
    in_references = False
    caption_hits = 0
    body_reassigned = 0
    refs_reassigned = 0
    eqn_reassigned = 0

    for p in d.paragraphs:
        style_name = p.style.name if p.style else ''
        text = p.text.strip()

        if style_name == 'Heading 1' and text == 'TÀI LIỆU THAM KHẢO':
            in_references = True
            continue
        if style_name in ('Heading 1', 'Heading 2', 'Heading 3'):
            continue

        if text.startswith('[') and text.endswith(']') and 'Hình' in text:
            set_pstyle(p, 'Bngbiu-title')
            caption_hits += 1
            continue

        if is_math_only(p):
            set_pstyle(p, 'MTDisplayEquation')
            eqn_reassigned += 1
            continue

        if style_name in ('Normal', 'Body Text'):
            if in_references and text:
                set_pstyle(p, 'ListParagraph')
                suppress_list_numbering(p)
                refs_reassigned += 1
            elif text:
                set_pstyle(p, 'Normalstyle')
                set_direct_first_line_indent(p, 567)
                body_reassigned += 1

    print(f"body paragraphs -> Normal_style: {body_reassigned}")
    print(f"reference entries -> List Paragraph (numbering suppressed): {refs_reassigned}")
    print(f"display equations -> MTDisplayEquation: {eqn_reassigned}")
    print(f"figure-caption placeholder -> Bang bieu - title: {caption_hits}")
    assert caption_hits == 1, f"expected exactly 1 bracketed figure placeholder, found {caption_hits}"

    # --- 2: table style + header row bold ---
    table_grid_style = d.styles['Table Grid']
    for t in d.tables:
        t.style = table_grid_style
        header_row = t.rows[0]
        for cell in header_row.cells:
            for para in cell.paragraphs:
                for run in para.runs:
                    run.bold = True
    print(f"tables repointed to Table Grid, header row bolded: {len(d.tables)}")

    # --- 6: sectPr cleanup ---
    body = d.element.body
    sectPrs = body.findall(qn('w:sectPr'))
    assert len(sectPrs) == 1, f"expected exactly one sectPr, found {len(sectPrs)}"
    sectPr = sectPrs[0]
    removed = []
    for tag in ('headerReference', 'footerReference', 'titlePg', 'pgNumType'):
        for el in sectPr.findall(qn(f'w:{tag}')):
            sectPr.remove(el)
            removed.append(tag)
    print(f"sectPr elements removed: {removed}")
    remaining = [etree.QName(c).localname for c in sectPr]
    print(f"sectPr remaining children: {remaining}")

    n_removed = remove_unused_pandoc_highlighting_styles(d)
    print(f"unused pandoc syntax-highlighting styles removed: {n_removed}")

    d.save(dst)
    strip_unreferenced_header_footer_parts(dst)
    print(f"saved -> {dst} (orphaned header/footer parts stripped)")


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
```

## Tooling versions

- `pandoc 3.8`
- `officecli 1.0.143`
- `python3 3.13.12`, `python-docx 1.2.0`, `lxml` (conda base env)
- No Word/LibreOffice/`soffice` available on this machine (WSL2, no GPU, no
  Windows Word) — visual verification used `officecli view ... screenshot`,
  which auto-falls-back to an HTML rendering path in that situation.
