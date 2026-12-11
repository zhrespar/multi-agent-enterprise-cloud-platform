"""python-docx helpers that keep the instructor template's styles (Title, Heading 1/2, Normal)."""
import re
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

NAVY = RGBColor(0x1F, 0x3A, 0x5F)
GRAY = RGBColor(0x6B, 0x72, 0x80)


def shade(cell, hex_):
    tcPr = cell._tc.get_or_add_tcPr()
    s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), hex_)
    tcPr.append(s)


def cell_margins(table, top=40, bottom=40, left=70, right=70):
    tblPr = table._tbl.tblPr
    m = OxmlElement("w:tblCellMar")
    for k, v in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        e = OxmlElement(f"w:{k}"); e.set(qn("w:w"), str(v)); e.set(qn("w:type"), "dxa"); m.append(e)
    tblPr.append(m)


def borders(table, color="B8C4D6"):
    tblPr = table._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for k in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{k}"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:color"), color); b.append(e)
    tblPr.append(b)


def repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    e = OxmlElement("w:tblHeader"); e.set(qn("w:val"), "true"); trPr.append(e)


def no_split(row):
    trPr = row._tr.get_or_add_trPr()
    e = OxmlElement("w:cantSplit"); e.set(qn("w:val"), "true"); trPr.append(e)


class Report:
    def __init__(self, template):
        self.d = Document(template)
        self.fig = 0; self.tab = 0
        self.body_font = 10

    # ------------------------------------------------------------- inline markup: **bold**, *italic*
    def _runs(self, p, text, size=None, color=None):
        for part in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text):
            if not part:
                continue
            if part.startswith("**"):
                r = p.add_run(part[2:-2]); r.bold = True
            elif part.startswith("*"):
                r = p.add_run(part[1:-1]); r.italic = True
            else:
                r = p.add_run(part)
            if size: r.font.size = Pt(size)
            if color: r.font.color.rgb = color
        return p

    def h1(self, t, page_break=False):
        p = self.d.add_paragraph(style="Heading 1")
        if page_break:
            p.paragraph_format.page_break_before = True
        p.add_run(t); return p

    def h2(self, t):
        p = self.d.add_paragraph(style="Heading 2"); p.add_run(t); return p

    def h3(self, t):
        p = self.d.add_paragraph(); r = p.add_run(t); r.bold = True; r.font.color.rgb = NAVY; r.font.size = Pt(10.5)
        p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(2); p.paragraph_format.keep_with_next = True
        return p

    def p(self, t, size=None, after=4, align=None, color=None):
        para = self.d.add_paragraph()
        self._runs(para, t, size or self.body_font, color)
        para.paragraph_format.space_after = Pt(after); para.paragraph_format.line_spacing = 1.08
        if align == "j":
            para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        elif align == "c":
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        return para

    def bullets(self, items, size=None):
        for it in items:
            para = self.d.add_paragraph(style="List Bullet") if "List Bullet" in [s.name for s in self.d.styles] else self.d.add_paragraph()
            if para.style.name != "List Bullet":
                it = "• " + it
            self._runs(para, it, size or self.body_font)
            para.paragraph_format.space_after = Pt(1.5); para.paragraph_format.line_spacing = 1.05

    def table(self, rows, widths=None, size=8, header=True, caption=None, zebra=True, bold_first_col=False):
        if caption:
            self.tab += 1
            c = self.d.add_paragraph(); r = c.add_run(f"Tablo {self.tab}. {caption}"); r.bold = True; r.font.size = Pt(8.5); r.font.color.rgb = NAVY
            c.paragraph_format.keep_with_next = True; c.paragraph_format.space_before = Pt(4); c.paragraph_format.space_after = Pt(2)
        t = self.d.add_table(rows=len(rows), cols=len(rows[0]))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER; borders(t); cell_margins(t)
        t.autofit = False
        for i, row in enumerate(rows):
            no_split(t.rows[i])
            for j, val in enumerate(row):
                cell = t.cell(i, j); cell.text = ""
                para = cell.paragraphs[0]; para.paragraph_format.space_after = Pt(0); para.paragraph_format.line_spacing = 1.0
                lines = str(val).split("\n")
                for k, ln in enumerate(lines):
                    if k:
                        para = cell.add_paragraph(); para.paragraph_format.space_after = Pt(0); para.paragraph_format.line_spacing = 1.0
                    self._runs(para, ln, size)
                if header and i == 0:
                    shade(cell, "1F3A5F")
                    for r in cell.paragraphs[0].runs:
                        r.bold = True; r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                elif zebra and i % 2 == 0:
                    shade(cell, "F3F7FB")
                if bold_first_col and j == 0 and i > 0:
                    for pp in cell.paragraphs:
                        for r in pp.runs: r.bold = True
                if widths:
                    cell.width = Cm(widths[j])
        if header:
            repeat_header(t.rows[0])
        sp = self.d.add_paragraph(); sp.paragraph_format.space_after = Pt(2)
        sp.paragraph_format.line_spacing = 0.6
        return t

    def figure(self, path, caption, width_cm=15.2):
        self.fig += 1
        p = self.d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True; p.paragraph_format.space_after = Pt(2)
        p.add_run().add_picture(path, width=Cm(width_cm))
        c = self.d.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = c.add_run(f"Şekil {self.fig}. "); r.bold = True; r.font.size = Pt(8.5); r.font.color.rgb = NAVY
        self._runs(c, caption, 8.5, GRAY)
        c.paragraph_format.space_after = Pt(6)
        return self.fig

    def figure_rotated(self, path, caption, max_h_cm=21.0, max_w_cm=15.0):
        """Full-page landscape figure: image rotated 90° so wide diagrams stay legible on portrait pages."""
        from PIL import Image
        import os
        im = Image.open(path); rp = os.path.splitext(path)[0] + "_rot.png"
        im.rotate(90, expand=True).save(rp)
        w, h = im.size  # rotated: page width ← h, page height ← w
        hh = min(max_h_cm, max_w_cm * w / h); 
        self.fig += 1
        p = self.d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.page_break_before = True
        p.paragraph_format.keep_with_next = True; p.paragraph_format.space_after = Pt(2)
        p.add_run().add_picture(rp, height=Cm(hh))
        c = self.d.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = c.add_run(f"Şekil {self.fig}. "); r.bold = True; r.font.size = Pt(8.5); r.font.color.rgb = NAVY
        self._runs(c, caption + " (yatay yerleşim)", 8.5, GRAY)
        nb = self.d.add_paragraph(); nb.paragraph_format.page_break_before = False
        nb.add_run().add_break(WD_BREAK.PAGE)
        return self.fig

    def page_break(self):
        self.d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    def page_number_footer(self):
        for s in self.d.sections:
            f = s.footer
            p = f.paragraphs[0]
            p.add_run("   |   Sayfa ")
            r = p.add_run()
            for tag, txt in (("begin", None), (None, "PAGE"), ("end", None)):
                if tag:
                    e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), tag); r._r.append(e)
                else:
                    e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt; r._r.append(e)
