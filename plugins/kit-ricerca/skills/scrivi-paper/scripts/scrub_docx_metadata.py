#!/usr/bin/env python3
"""
scrub_docx_metadata.py — No-AI-Trace gate for scrivi-paper.

Cleans a submission DOCX so it carries no evidence of AI authorship:
  - sets creator / lastModifiedBy to the author (docProps/core.xml)
  - neutralizes Application / Company / Manager (docProps/app.xml)
  - clears AI strings from core.xml descriptive fields
  - scans every word/*.xml and docProps/*.xml for AI-identifying strings
  - detects comments and ALL tracked-change / revision types (via the w:author attribute,
    so format revisions like tblPrExChange are caught, not only w:ins / w:del)
  - strips invisible Unicode watermark characters (zero-width chars, bidi overrides, the
    Unicode Tag block U+E0000-E007F used for ASCII-mirroring steganography, variation
    selectors, noncharacters) from every word/*.xml part — this is the class of character
    an LLM-drafted paragraph pasted into the manuscript can carry without any visible trace
  - strips EXIF/IPTC/XMP/ICC/C2PA metadata from every embedded image under word/media/ by
    fully decoding and re-encoding each one from raw pixels, so a figure that passed through
    an AI tool leaves no metadata trace inside the submitted package

Exit code 0 = clean. Non-zero = an AI string, comment, or tracked change was found
(or, without --report-only, a scrub was needed but the file could not be rewritten).
A non-zero exit must HALT the build. Invisible-Unicode and embedded-image metadata are
auto-fixed like core/app metadata, not gate failures — there is never a legitimate reason
to keep them, so no rebuild-from-markdown is needed to clear them.

Usage:
  python3 scrub_docx_metadata.py path/to/manuscript_final.docx --author "Your Name"
  python3 scrub_docx_metadata.py path/to/manuscript_final.docx --report-only
"""

import argparse
import io
import re
import sys
import zipfile

AI_PATTERN = re.compile(
    r"claude|anthropic|chatgpt|gpt-?\d|openai|copilot|gemini|"
    r"language model|claude[- ]code|generated with|llm\b",
    re.IGNORECASE,
)

# Invisible/steganographic Unicode watermark ranges. Same table used by the general
# strip-watermarks skill; duplicated here (not imported) so this gate stays self-contained
# and does not depend on another skill's script existing.
_INVISIBLE_RANGES = [
    (0x00AD, 0x00AD), (0x061C, 0x061C), (0x180B, 0x180F), (0x200B, 0x200F),
    (0x202A, 0x202E), (0x2060, 0x2064), (0x2065, 0x2065), (0x2066, 0x2069),
    (0x3164, 0x3164), (0xFDD0, 0xFDEF), (0xFE00, 0xFE0F), (0xFEFF, 0xFEFF),
    (0xFFA0, 0xFFA0), (0xFFF0, 0xFFF8), (0xE0000, 0xE007F), (0xE0100, 0xE01EF),
]
_INVISIBLE_RANGES += [(p * 0x10000 + 0xFFFE, p * 0x10000 + 0xFFFF) for p in range(17)]
_INVISIBLE_PATTERN = re.compile(
    "[" + "".join(f"\\U{lo:08X}-\\U{hi:08X}" for lo, hi in _INVISIBLE_RANGES) + "]"
)

_IMAGE_EXT = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".webp", ".bmp"}


def strip_invisible_unicode(data, names):
    """Remove invisible watermark chars from every word/*.xml text part. Returns
    (n_chars_removed, n_parts_touched); mutates `data` in place."""
    total = 0
    touched = 0
    for n in names:
        if not (n.startswith("word/") and n.endswith(".xml")):
            continue
        xml = data[n].decode("utf-8", "ignore")
        cleaned, count = _INVISIBLE_PATTERN.subn("", xml)
        if count:
            data[n] = cleaned.encode("utf-8")
            total += count
            touched += 1
    return total, touched


def strip_embedded_image_metadata(data, names):
    """Re-encode every raster image under word/media/ from raw pixels, dropping
    EXIF/IPTC/XMP/ICC/C2PA. Returns n_images_cleaned; mutates `data` in place."""
    from PIL import Image

    n_cleaned = 0
    for n in names:
        if not n.startswith("word/media/"):
            continue
        ext = "." + n.rsplit(".", 1)[-1].lower() if "." in n else ""
        if ext not in _IMAGE_EXT:
            continue
        try:
            img = Image.open(io.BytesIO(data[n]))
            fmt = img.format
            if getattr(img, "n_frames", 1) > 1:
                continue  # animated — skip, don't risk corrupting it
            if not img.info and not len(img.getexif()):
                continue  # nothing to strip
            img.load()
            clean = Image.frombytes(img.mode, img.size, img.tobytes())
            buf = io.BytesIO()
            save_kwargs = {"quality": 95} if fmt == "JPEG" else {}
            clean.save(buf, format=fmt, **save_kwargs)
            data[n] = buf.getvalue()
            n_cleaned += 1
        except Exception:
            continue  # not a real raster image (e.g. mislabeled EMF/WMF) — leave untouched
    return n_cleaned


def scan_embedded_image_metadata(data, names):
    """Report-only counterpart: count images under word/media/ that carry metadata,
    without modifying anything."""
    from PIL import Image

    n_with_meta = 0
    for n in names:
        if not n.startswith("word/media/"):
            continue
        ext = "." + n.rsplit(".", 1)[-1].lower() if "." in n else ""
        if ext not in _IMAGE_EXT:
            continue
        try:
            img = Image.open(io.BytesIO(data[n]))
            if img.info or len(img.getexif()):
                n_with_meta += 1
        except Exception:
            continue
    return n_with_meta


# Surgical, namespace-preserving edits. We do NOT round-trip the XML through an
# XML library: ElementTree re-serialization re-maps undeclared namespace prefixes
# (e.g. dcterms -> ns2) and rewrites the declaration, which leaves QNames such as
# xsi:type="dcterms:W3CDTF" pointing at an undeclared prefix. Word then reports
# "unreadable content". Editing only the target element text on the raw string
# keeps every namespace, the XML declaration, and child order byte-for-byte intact.

def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _get_text(xml, tag):
    m = re.search(r"<" + re.escape(tag) + r"(?:\s[^>]*)?>(.*?)</" + re.escape(tag) + r">", xml, re.S)
    return m.group(1) if m else None


def _set_text(xml, tag, value):
    """Set the text of <tag>…</tag> or expand <tag/>; return (xml, changed)."""
    val = _esc(value)
    pair = re.compile(r"(<" + re.escape(tag) + r"(?:\s[^>]*)?>)(.*?)(</" + re.escape(tag) + r">)", re.S)
    m = pair.search(xml)
    if m:
        if m.group(2) == val:
            return xml, False
        return xml[:m.start()] + m.group(1) + val + m.group(3) + xml[m.end():], True
    selfc = re.compile(r"<" + re.escape(tag) + r"(\s[^>]*)?/>")
    m = selfc.search(xml)
    if m:
        return xml[:m.start()] + "<" + tag + (m.group(1) or "") + ">" + val + "</" + tag + ">" + xml[m.end():], True
    return xml, False


def scrub_core(xml_bytes, author):
    xml = xml_bytes.decode("utf-8")
    changed = False
    for tag in ("dc:creator", "cp:lastModifiedBy"):
        xml, c = _set_text(xml, tag, author)
        changed = changed or c
    # clear AI strings from descriptive fields only when present
    for tag in ("dc:description", "cp:keywords", "dc:subject", "cp:category"):
        cur = _get_text(xml, tag)
        if cur and AI_PATTERN.search(cur):
            xml, c = _set_text(xml, tag, "")
            changed = changed or c
    return xml.encode("utf-8"), changed


def scrub_app(xml_bytes):
    xml = xml_bytes.decode("utf-8")
    changed = False
    for tag, value in (("Application", "Microsoft Office Word"), ("Company", ""), ("Manager", "")):
        if _get_text(xml, tag) is not None or re.search(r"<" + tag + r"(\s[^>]*)?/>", xml):
            xml, c = _set_text(xml, tag, value)
            changed = changed or c
    return xml.encode("utf-8"), changed


def strip_webextensions(data, names):
    """Drop Office web-extension (task-pane add-in) parts when they carry an AI reference
    (e.g. the "claude.fileId" property of the Claude for Office add-in). These parts are
    add-in cruft, never manuscript content, so removing them is safe and clears the AI trace.
    Returns (drop_parts:set, changed:bool); edits document rels + content types in place."""
    we_parts = [n for n in names if n.startswith("word/webextensions/")]
    if not any(AI_PATTERN.search(data[n].decode("utf-8", "ignore")) for n in we_parts):
        return set(), False
    drop = set(we_parts)
    # remove relationships to webextension parts from every .rels file (the task-panes
    # relationship lives in the package-root _rels/.rels, not word/_rels/document.xml.rels).
    for n in list(data):
        if n.endswith(".rels"):
            x = data[n].decode("utf-8")
            x2 = re.sub(r"<Relationship\b[^>]*Target=\"[^\"]*webextensions/[^\"]*\"[^>]*/>", "", x)
            if x2 != x:
                data[n] = x2.encode("utf-8")
    # remove the content-type overrides for the dropped parts
    ct = "[Content_Types].xml"
    if ct in data:
        x = data[ct].decode("utf-8")
        for p in drop:
            x = re.sub(r"<Override\b[^>]*PartName=\"/" + re.escape(p) + r"\"[^>]*/>", "", x)
        data[ct] = x.encode("utf-8")
    return drop, True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("docx")
    ap.add_argument("--author", default="")  # blank unless --author is given
    ap.add_argument("--report-only", action="store_true")
    args = ap.parse_args()

    try:
        with zipfile.ZipFile(args.docx) as z:
            names = z.namelist()
            data = {n: z.read(n) for n in names}
    except (OSError, zipfile.BadZipFile) as e:
        print(f"ERROR: cannot open {args.docx}: {e}", file=sys.stderr)
        return 2

    findings = []
    drop_parts = set()
    webext_removed = False
    if not args.report_only:
        drop_parts, webext_removed = strip_webextensions(data, names)

    # 1. AI-string scan over xml parts (skip parts being dropped)
    for n in names:
        if n in drop_parts:
            continue
        if n.endswith(".xml") and (n.startswith("word/") or n.startswith("docProps/")):
            for m in set(AI_PATTERN.findall(data[n].decode("utf-8", "ignore"))):
                findings.append(f"AI string '{m}' in {n}")

    # 2. comments / tracked changes — ALL types, every word/*.xml part.
    #    Every tracked change (insertion, deletion, move, AND format revisions:
    #    rPrChange / pPrChange / tblPrChange / tblPrExChange / tcPrChange / trPrChange / …)
    #    carries a w:author attribute, so one w:author scan catches them all. The old
    #    w:ins/w:del-only check on document.xml missed tblPrExChange marks.
    for n in names:
        if not (n.startswith("word/") and n.endswith(".xml")):
            continue
        part = data[n].decode("utf-8", "ignore")
        if "w:author=" in part:
            findings.append(f"tracked change / revision (w:author) in {n}")
        if n.startswith("word/comments") and n.endswith(".xml"):
            findings.append(f"comment part present ({n})")
        if "w:commentReference" in part or "w:commentRangeStart" in part:
            findings.append(f"comment marks present ({n})")

    # 2b/2c. invisible Unicode watermark chars + embedded image metadata — report-only:
    #     preview counts. Scrub mode: strip and report actual counts. Either way the
    #     lines are collected and printed together in the final report block below.
    extra_report_lines = []
    if args.report_only:
        n_invisible = 0
        for n in names:
            if n in drop_parts or not (n.startswith("word/") and n.endswith(".xml")):
                continue
            n_invisible += len(_INVISIBLE_PATTERN.findall(data[n].decode("utf-8", "ignore")))
        if n_invisible:
            extra_report_lines.append(f"invisible Unicode watermark char(s) found: {n_invisible}")
        n_images_with_meta = scan_embedded_image_metadata(data, names)
        if n_images_with_meta:
            extra_report_lines.append(f"embedded image(s) carrying metadata: {n_images_with_meta}")

    # 3. scrub metadata (unless report-only)
    scrubbed = webext_removed
    if not args.report_only:
        n_invisible_removed, n_parts = strip_invisible_unicode(data, names)
        if n_invisible_removed:
            extra_report_lines.append(f"invisible Unicode chars removed: {n_invisible_removed} (across {n_parts} part(s))")
            scrubbed = True
        n_images_cleaned = strip_embedded_image_metadata(data, names)
        if n_images_cleaned:
            extra_report_lines.append(f"embedded image metadata stripped: {n_images_cleaned} image(s)")
            scrubbed = True
        if "docProps/core.xml" in data:
            data["docProps/core.xml"], c1 = scrub_core(data["docProps/core.xml"], args.author)
            scrubbed = scrubbed or c1
        if "docProps/app.xml" in data:
            data["docProps/app.xml"], c2 = scrub_app(data["docProps/app.xml"])
            scrubbed = scrubbed or c2
        if scrubbed:
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
                for n in names:
                    if n in drop_parts:
                        continue
                    z.writestr(n, data[n])
            with open(args.docx, "wb") as f:
                f.write(buf.getvalue())

    # report
    print(f"scrub_docx_metadata: {args.docx}")
    print(f"  author set to: {args.author}" if not args.report_only else "  (report-only)")
    print(f"  metadata rewritten: {scrubbed}")
    if webext_removed:
        print(f"  removed web-extension add-in parts: {len(drop_parts)}")
    for line in extra_report_lines:
        print(f"  {line}")
    if findings:
        print("  FINDINGS (gate FAIL):")
        for f in findings:
            print(f"    - {f}")
        print("  -> rebuild the DOCX from clean markdown; do not ship this file.")
        return 1
    print("  clean: no AI strings, no comments, no tracked changes.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
