"""Add the Link to Patrol layout and the centred last photo to the annex template.

    python scripts/add_patrol_layout.py [TEMPLATE]   (default: resources/templates/photo_records_annex_template.docx)

The template file is the source of truth (its cover stats strip was added after
build_photo_records_template.py), so this patches it in place and refuses to run twice.
Adds, using the context from ecoscope_workflows_ext_wd's generate_photo_records_report:

- r.band (Link to Patrol, a patrol block's first record): a band at the top of the record's
  page, the width of the record table: kicker, title, optional legs line, and four facts
  (r.band.facts[i].label / .value). r.band.linked false: a grey band with the title only.
  The record heading then follows on the same page.
- r.tail: an odd last photo, centred on its own line under the 2-column grid.
"""

import copy
import sys
from pathlib import Path

import docx
from docx.enum.text import WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Twips

DEFAULT = Path(__file__).parent.parent / "resources" / "templates" / "photo_records_annex_template.docx"
GREEN, GREY, INK, LINE, TINT = "2F5D50", "6B7C76", "1F2933", "D9E2DC", "F4F8F6"
TEXT_WIDTH = 9638  # twips: A4 minus 20 mm margins, the record table's width


def ctrl(text: str):
    """A docxtpl control paragraph ({%p ... %})."""
    p, r, t = OxmlElement("w:p"), OxmlElement("w:r"), OxmlElement("w:t")
    t.text = text
    r.append(t)
    p.append(r)
    return p


def write(par, text, size, color, bold=False, space_after=0):
    par.text = ""
    run = par.add_run(text)
    run.font.size, run.font.bold, run.font.color.rgb = Pt(size), bold, RGBColor.from_string(color)
    par.paragraph_format.space_before = Pt(0)
    par.paragraph_format.space_after = Pt(space_after)
    return par


def hairline(par, after_pt=0):
    """An empty paragraph that takes (almost) no height."""
    pf = par.paragraph_format
    pf.space_before, pf.space_after = Pt(0), Pt(after_pt)
    pf.line_spacing_rule, pf.line_spacing = WD_LINE_SPACING.EXACTLY, Pt(1)
    return par


def shade(cell, fill):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), fill)
    cell._tc.get_or_add_tcPr().append(shd)


def box(table, left_color, top=70):
    """Record-table geometry: fixed layout, full text width, left aligned, outer border only."""
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:val"), "nil" if side.startswith("inside") else "single")
        el.set(qn("w:sz"), "24" if side == "left" else "4")
        el.set(qn("w:color"), left_color if side == "left" else LINE)
        borders.append(el)
    tblPr.append(borders)
    mar = OxmlElement("w:tblCellMar")
    for side, v in (("top", top), ("left", 108), ("bottom", top), ("right", 108)):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:w"), str(v))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tblPr.append(mar)
    table.autofit = False
    for tag, attrs in (("w:tblW", {"w:type": "dxa", "w:w": str(TEXT_WIDTH)}), ("w:jc", {"w:val": "left"}),
                       ("w:tblLayout", {"w:type": "fixed"})):
        el = tblPr.find(qn(tag))
        if el is None:
            el = OxmlElement(tag)
            tblPr.append(el)
        for k, v in attrs.items():
            el.set(qn(k), v)
    cols = len(table.columns)
    widths = [TEXT_WIDTH // cols + (1 if i < TEXT_WIDTH % cols else 0) for i in range(cols)]
    for gc, w in zip(table._tbl.tblGrid.iter(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(w))
    for row in table.rows:
        for cell in row.cells:
            span = cell._tc.grid_span
            cell.width = Twips(sum(widths[:span]))
            shade(cell, TINT)


def patrol_band(d):
    t = d.add_table(rows=2, cols=4)
    top = t.rows[0].cells[0].merge(t.rows[0].cells[3])
    kicker = write(top.paragraphs[0], "{{ r.band.kicker }}", 8.5, GREEN, bold=True, space_after=1)
    kicker._p.addprevious(ctrl("{%p if r.band.kicker %}"))
    kicker._p.addnext(ctrl("{%p endif %}"))
    write(top.add_paragraph(), "{{ r.band.title }}", 15, GREEN, bold=True, space_after=2)
    legs = write(top.add_paragraph(), "{{ r.band.legs }}", 9, GREY, space_after=2)
    legs._p.addprevious(ctrl("{%p if r.band.legs %}"))
    legs._p.addnext(ctrl("{%p endif %}"))
    for i, cell in enumerate(t.rows[1].cells):
        write(cell.paragraphs[0], "{{ r.band.facts[%d].label }}" % i, 8.5, GREY)
        write(cell.add_paragraph(), "{{ r.band.facts[%d].value }}" % i, 10, INK, bold=True, space_after=2)
    box(t, GREEN)
    return t


def title_band(d):
    t = d.add_table(rows=1, cols=1)
    write(t.rows[0].cells[0].paragraphs[0], "{{ r.band.title }}", 15, GREY, bold=True)
    box(t, GREY, top=90)
    return t


def main(path: Path) -> None:
    d = docx.Document(path)
    text = "".join(p.text for p in d.paragraphs)
    if "r.band" in text or any("r.band" in c.text for t in d.tables for row in t.rows for c in row.cells):
        sys.exit(f"{path} already has the patrol layout")
    head = next(p for p in d.paragraphs if "{{ r.heading }}" in p.text)

    # {%p if r.band %} <page break> band  heading(no break) {%p else %} heading {%p endif %}
    breaker = hairline(d.add_paragraph())
    breaker.paragraph_format.page_break_before = True
    spacer = hairline(d.add_paragraph(), after_pt=14)
    same_page = copy.deepcopy(head._p)
    same_page.pPr.remove(same_page.pPr.find(qn("w:pageBreakBefore")))
    green, grey = patrol_band(d), title_band(d)
    for el in (ctrl("{%p if r.band %}"), breaker._p, ctrl("{%p if r.band.linked %}"), green._tbl,
               ctrl("{%p else %}"), grey._tbl, ctrl("{%p endif %}"), spacer._p, same_page, ctrl("{%p else %}")):
        head._p.addprevious(el)
    head._p.addnext(ctrl("{%p endif %}"))

    # r.tail: the template's centred single-photo paragraphs, after the 2-column grid
    single_img = next(p for p in d.paragraphs if "{{ r.images[0].image }}" in p.text)
    single_cap = next(p for p in d.paragraphs if "{{ r.images[0].figure }}" in p.text)
    grid_end = single_cap._p.getnext()
    while not (grid_end.tag == qn("w:p") and "".join(t.text or "" for t in grid_end.iter(qn("w:t"))).strip() == "{%p endif %}"):
        grid_end = grid_end.getnext()
    tail_img, tail_cap = copy.deepcopy(single_img._p), copy.deepcopy(single_cap._p)
    for el in (tail_img, tail_cap):
        for t in el.iter(qn("w:t")):
            t.text = t.text.replace("r.images[0]", "r.tail")
    for el in (ctrl("{%p if r.tail %}"), tail_img, tail_cap, ctrl("{%p endif %}")):
        grid_end.addprevious(el)

    d.save(path)
    print("patched", path)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT)
