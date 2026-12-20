#!/usr/bin/env python3
"""Generic house-style post-processor for a pandoc-built DOCX (Critical Care defaults).
Applies the parts pandoc + reference template cannot: full-bordered tables (all gridlines,
single 0.5 pt black, no shading — the standard clinical-journal style) with consistent
column widths, continuous line numbers, and an inline page break before every major (Heading 1)
section.

Does NOT build the title page (paper-specific: author list, corresponding-author block) —
that stays a per-paper step. Run after pandoc, before scrub_docx_metadata.py.

Usage: apply_house_style.py <docx>

NOTE: pandoc tables reference the "Table" and "Compact" styles. The reference template MUST
define both, or LibreOffice/Word collapse the columns (each cell stacks). The shipped
house_style_template.docx defines them; if you swap templates, add those two styles.
"""
import sys
from docx import Document
from docx.shared import Twips
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

def _bd(tag, val, sz="6"):
    e=OxmlElement("w:"+tag); e.set(qn("w:val"),val)
    if val!="nil":
        e.set(qn("w:sz"),sz); e.set(qn("w:space"),"0"); e.set(qn("w:color"),"auto")
    return e

def bordered_tables(doc):
    _AFTERW=("w:jc","w:tblCellSpacing","w:tblInd","w:tblBorders","w:shd","w:tblLayout","w:tblCellMar","w:tblLook","w:tblPrChange")
    _AFTERB=("w:shd","w:tblLayout","w:tblCellMar","w:tblLook","w:tblPrChange")
    sect=doc.sections[0]
    usable=int((sect.page_width - sect.left_margin - sect.right_margin)/635)
    for t in doc.tables:
        tbl=t._tbl; tblPr=tbl.tblPr; ncol=len(t.columns)
        first=int(usable*0.34); rest=(usable-first)//(ncol-1) if ncol>1 else usable
        widths=[first]+[rest]*(ncol-1); widths[-1]=usable-sum(widths[:-1])
        t.autofit=False; t.allow_autofit=False
        for old in tblPr.findall(qn("w:tblW")): tblPr.remove(old)
        tblW=OxmlElement("w:tblW"); tblW.set(qn("w:w"),str(usable)); tblW.set(qn("w:type"),"dxa")
        aw=next((c for c in tblPr if c.tag in [qn(x) for x in _AFTERW]), None)
        (aw.addprevious(tblW) if aw is not None else tblPr.append(tblW))  # keep after tblStyle
        grid=tbl.find(qn("w:tblGrid"))
        if grid is not None:
            for gc,wd in zip(grid.findall(qn("w:gridCol")),widths): gc.set(qn("w:w"),str(wd))
        for row in t.rows:
            for i,cell in enumerate(row.cells):
                cell.width=Twips(widths[i] if i<len(widths) else rest)
        for old in tblPr.findall(qn("w:tblBorders")): tblPr.remove(old)
        tb=OxmlElement("w:tblBorders")
        for tag in ("top","left","bottom","right","insideH","insideV"):         # full gridlines (standard clinical-journal style)
            tb.append(_bd(tag,"single",sz="4"))                                  # 0.5 pt black
        ab=next((c for c in tblPr if c.tag in [qn(x) for x in _AFTERB]), None)
        (ab.addprevious(tb) if ab is not None else tblPr.append(tb))
        for row in t.rows:
            for cell in row.cells:
                tcPr=cell._tc.get_or_add_tcPr()
                for shd in tcPr.findall(qn("w:shd")): tcPr.remove(shd)          # no shading
                for old in tcPr.findall(qn("w:tcBorders")): tcPr.remove(old)    # table-level gridlines govern

TITLE_PAGE_HEADINGS={"authors","author information","affiliations","title page"}

def section_page_breaks(doc):
    heads=[p for p in doc.paragraphs if p.style is not None and p.style.name in ("Heading 1","Heading 2")]
    # Title-as-H1 layout: a single H1 holds the title and the major sections sit at H2.
    n_h1=sum(p.style.name=="Heading 1" for p in heads)
    level="Heading 2" if n_h1<=1 and len(heads)>n_h1 else "Heading 1"
    for p in heads:
        if p.style.name==level and p.text.strip().lower() not in TITLE_PAGE_HEADINGS:
            ppr=p._p.find(qn("w:pPr"))
            if ppr is None: ppr=OxmlElement("w:pPr"); p._p.insert(0,ppr)
            if ppr.find(qn("w:pageBreakBefore")) is None:
                ppr.insert(0, OxmlElement("w:pageBreakBefore"))

def line_numbers(doc):
    sectPr=doc.sections[0]._sectPr
    if sectPr.find(qn("w:lnNumType")) is None:
        ln=OxmlElement("w:lnNumType"); ln.set(qn("w:countBy"),"1"); ln.set(qn("w:restart"),"continuous"); ln.set(qn("w:distance"),"360")
        pgMar=sectPr.find(qn("w:pgMar")); (pgMar.addnext(ln) if pgMar is not None else sectPr.append(ln))

def main():
    path=sys.argv[1]; doc=Document(path)
    bordered_tables(doc); section_page_breaks(doc); line_numbers(doc)
    doc.save(path); print(f"house style applied: {len(doc.tables)} full-bordered tables, line numbers, section breaks")

if __name__=="__main__": main()
