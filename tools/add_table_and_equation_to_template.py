"""Add sample table and Office Math equation to a DOCX template."""

from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt


SOURCE = Path("inputs/templates/test_format_template.docx")
OUTPUT = Path("outputs/test_format_template_with_table_equation.docx")


def insert_after(paragraph, element):
    paragraph._p.addnext(element)


def styled_paragraph(document, text, style_name, alignment=None):
    paragraph = document.add_paragraph(style=style_name)
    paragraph.add_run(text)
    if alignment is not None:
        paragraph.alignment = alignment
    return paragraph


def math_run(text):
    run = OxmlElement("m:r")
    run.append(OxmlElement("m:rPr"))
    text_element = OxmlElement("m:t")
    text_element.text = text
    run.append(text_element)
    return run


def sample_equation():
    """Return genuine OMML for E = mc², displayed as an Office Math equation."""
    math_paragraph = OxmlElement("m:oMathPara")
    math = OxmlElement("m:oMath")
    math.append(math_run("E = m"))

    # m:sSup is the Office Math superscript construct, unlike a regular text run
    # formatted with vertical alignment.
    superscript = OxmlElement("m:sSup")
    base = OxmlElement("m:e")
    base.append(math_run("c"))
    exponent = OxmlElement("m:sup")
    exponent.append(math_run("2"))
    superscript.append(base)
    superscript.append(exponent)
    math.append(superscript)
    math_paragraph.append(math)
    return math_paragraph


def main():
    document = Document(SOURCE)

    # Use the final body-content placeholder, immediately before "KẾT LUẬN".
    anchor = next(
        paragraph
        for paragraph in document.paragraphs
        if paragraph.text.strip() == "Nội dung" and paragraph.style.name == "Normal_style"
    )

    intro = styled_paragraph(
        document,
        "Ví dụ bảng và công thức để kiểm thử định dạng:",
        "Normal_style",
    )
    caption = styled_paragraph(
        document,
        "Bảng 1. Dữ liệu kiểm thử mẫu",
        "Bảng biểu - title",
        WD_ALIGN_PARAGRAPH.CENTER,
    )
    table = document.add_table(rows=4, cols=3)
    table.style = "Normal Table"
    headers = ("STT", "Hạng mục", "Giá trị")
    values = (
        ("1", "Mẫu A", "12"),
        ("2", "Mẫu B", "24"),
        ("3", "Mẫu C", "36"),
    )
    for cell, value in zip(table.rows[0].cells, headers):
        cell.text = value
        for run in cell.paragraphs[0].runs:
            run.bold = True
            run.font.size = Pt(12)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for row, values_row in zip(table.rows[1:], values):
        for index, (cell, value) in enumerate(zip(row.cells, values_row)):
            cell.text = value
            cell.paragraphs[0].alignment = (
                WD_ALIGN_PARAGRAPH.CENTER if index != 1 else WD_ALIGN_PARAGRAPH.LEFT
            )
            for run in cell.paragraphs[0].runs:
                run.font.size = Pt(12)

    equation_label = styled_paragraph(
        document,
        "Công thức (1):",
        "Normal_style",
    )
    equation = document.add_paragraph()
    equation.alignment = WD_ALIGN_PARAGRAPH.CENTER
    equation._p.append(sample_equation())

    # Move the newly-created elements into the template at the selected location.
    insertion_order = (intro._p, caption._p, table._tbl, equation_label._p, equation._p)
    current = anchor._p
    for element in insertion_order:
        current.addnext(element)
        current = element

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    document.save(OUTPUT)


if __name__ == "__main__":
    main()
