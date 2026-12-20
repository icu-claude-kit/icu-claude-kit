#!/usr/bin/env python3
"""
accept_changes.py — accept every tracked change and delete every comment in a DOCX.

Use this to clean a co-author-returned DOCX (Word edits leave tracked changes + comments)
before the No-AI-Trace gate (scrub_docx_metadata.py), which only *detects* them and halts.

What it does, across every word/*.xml part:
  - w:ins / w:moveTo / customXmlInsRangeStart  -> unwrap (keep the content)
  - w:del / w:moveFrom                          -> remove element + content
  - every *Change format-revision              -> remove (accept current formatting):
        rPrChange, pPrChange, tblPrChange, tblPrExChange, tcPrChange, trPrChange,
        sectPrChange, tblGridChange, numberingChange, cellIns, cellDel, cellMerge
  - comment / move range markers               -> remove
  - empty runs styled as a comment reference    -> remove
  - word/comments*.xml + word/people.xml parts  -> dropped, with their rels + content-type overrides
Verifies 0 w:author remain, then rewrites the file in place.

Uses lxml (ships with python-docx). Metadata scrubbing stays in scrub_docx_metadata.py.

Usage:
  python3 accept_changes.py path/to/manuscript.docx
"""

import sys
import zipfile
from lxml import etree

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
UNWRAP = {"ins", "moveTo", "customXmlInsRangeStart"}
DROP_EL = {"del", "moveFrom"}
DROP_RANGE = {
    "commentRangeStart", "commentRangeEnd", "commentReference",
    "moveFromRangeStart", "moveFromRangeEnd", "moveToRangeStart", "moveToRangeEnd",
    "customXmlInsRangeEnd", "customXmlDelRangeStart", "customXmlDelRangeEnd",
}
CHANGE = {
    "rPrChange", "pPrChange", "tblPrChange", "tblPrExChange", "tcPrChange", "trPrChange",
    "sectPrChange", "tblGridChange", "numberingChange", "cellIns", "cellDel", "cellMerge",
}
COMMENT_STYLES = {"marquedecommentaire", "commentreference", "annotationreference",
                  "marquedecommentaire1", "textedecommentaire"}
DROP_PARTS = {"word/comments.xml", "word/commentsExtended.xml", "word/commentsIds.xml",
              "word/commentsExtensible.xml", "word/people.xml"}


def _ln(el):
    return etree.QName(el).localname


def clean_xml(data):
    root = etree.fromstring(data)
    for _ in range(6):  # repeat to resolve nesting
        changed = False
        for el in list(root.iter()):
            par = el.getparent()
            if par is None:
                continue
            ln = _ln(el)
            if ln in DROP_EL or ln in DROP_RANGE or ln in CHANGE:
                par.remove(el); changed = True
            elif ln in UNWRAP:
                idx = par.index(el)
                for ch in list(el):
                    par.insert(idx, ch); idx += 1
                par.remove(el); changed = True
        if not changed:
            break
    # drop empty runs whose only styling is a comment-reference style
    for r in list(root.iter(f"{W}r")):
        rpr = r.find(f"{W}rPr")
        rstyle = rpr.find(f"{W}rStyle") if rpr is not None else None
        if rstyle is not None and rstyle.get(f"{W}val", "").lower() in COMMENT_STYLES:
            if not [c for c in r if _ln(c) != "rPr"]:
                r.getparent().remove(r)
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def main():
    if len(sys.argv) != 2:
        print(__doc__.strip().splitlines()[-1], file=sys.stderr)
        return 2
    path = sys.argv[1]
    with zipfile.ZipFile(path) as z:
        members = {n: z.read(n) for n in z.namelist()}

    # 1. clean the XML content of every word/*.xml part
    for n in list(members):
        if n.endswith(".xml") and n.startswith("word/") and n not in DROP_PARTS:
            if any(k in members[n] for k in (b"Change", b"w:author", b"omment",
                                             b"<w:ins", b"<w:del", b"moveFrom", b"moveTo")):
                members[n] = clean_xml(members[n])

    # 2. drop comment / people relationships + content-type overrides + the parts
    rels_name = "word/_rels/document.xml.rels"
    if rels_name in members:
        rels = etree.fromstring(members[rels_name])
        for rel in list(rels):
            tgt = rel.get("Target", "").split("/")[-1]
            if any(p.endswith(tgt) for p in DROP_PARTS):
                rels.remove(rel)
        members[rels_name] = etree.tostring(rels, xml_declaration=True, encoding="UTF-8", standalone=True)
    ct_name = "[Content_Types].xml"
    if ct_name in members:
        ct = etree.fromstring(members[ct_name])
        C = "{http://schemas.openxmlformats.org/package/2006/content-types}"
        for ov in list(ct):
            if ov.tag == f"{C}Override" and ov.get("PartName", "").lstrip("/") in DROP_PARTS:
                ct.remove(ov)
        members[ct_name] = etree.tostring(ct, xml_declaration=True, encoding="UTF-8", standalone=True)

    # 3. verify + write
    remaining = sum(members[n].count(b"w:author") for n in members
                    if n.endswith(".xml") and n not in DROP_PARTS)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for n, d in members.items():
            if n in DROP_PARTS:
                continue
            z.writestr(n, d)

    print(f"accept_changes: {path}")
    print(f"  revisions accepted + comments stripped; residual w:author = {remaining}")
    if remaining:
        print("  WARNING: some w:author attributes remain — inspect manually.")
        return 1
    print("  clean: 0 tracked changes, 0 comments.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
