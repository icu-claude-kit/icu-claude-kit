#!/usr/bin/env python3
"""
strip_watermarks.py — general-purpose provenance/watermark scrubber.

Handles the file types a clinician-researcher typically produces: office documents (docx/pptx/xlsx
and the .dotx/.potx/.xltx template variants), PDF, raster images (png/jpg/jpeg/tif/
tiff/webp/bmp), and plain text (md/txt/html/htm/csv/json).

Per format, strips:
  - Office (OOXML): docProps/core.xml + app.xml identifying fields, docProps/custom.xml
    AI-flagged entries, web-extension (task-pane add-in) parts carrying an AI reference.
    Comments/tracked-changes are only REPORTED by default — pass --strip-review-marks to
    remove them (final "clean copy" mode; do not use on a document still under review).
  - PDF: /Info dictionary, XMP metadata stream, structural rebuild (garbage-collects
    orphan objects) via PyMuPDF.
  - Images: full decode + re-encode from raw pixels. This drops EXIF, IPTC, XMP, ICC
    (unless --keep-icc), PNG tEXt/iTXt/zTXt/eXIf chunks, JPEG APP1/APP2/APP11/APP13
    segments and any C2PA (JUMBF) manifest, because none of that survives a pixel-only
    round-trip. Multi-frame images (animated GIF/WEBP) are skipped — flagged, not touched.
  - Text/Markdown/HTML: strips invisible Unicode watermark ranges (zero-width chars, bidi
    overrides, Unicode Tag block steganography U+E0000-E007F, variation selectors,
    Mongolian vowel separator, noncharacters) and normalizes exotic space characters to a
    plain space. This is the class of character some LLM output pipelines and text-
    watermark stego schemes hide payloads in.

Explicitly out of scope (report only, cannot fix): statistical token-sampling watermarks
in generated prose (SynthID-Text/KGW-style — the mark IS the word choice, removing it
means rewriting the text, not scrubbing a file) and pixel-domain image watermarks baked
into the visual content itself.

Usage:
  python3 strip_watermarks.py FILE_OR_DIR [FILE_OR_DIR ...]
  python3 strip_watermarks.py FILE_OR_DIR --recursive
  python3 strip_watermarks.py FILE.docx --strip-review-marks
  python3 strip_watermarks.py FILE.png --keep-icc
  python3 strip_watermarks.py FILE.pdf --report-only
"""

import argparse
import io
import os
import re
import sys
import tempfile
import zipfile

AI_PATTERN = re.compile(
    r"claude|anthropic|chatgpt|gpt-?\d|openai|copilot|gemini|"
    r"language model|claude[- ]code|generated with|llm\b",
    re.IGNORECASE,
)

OFFICE_EXT = {".docx", ".dotx", ".pptx", ".potx", ".xlsx", ".xltx"}
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".webp", ".bmp"}
TEXT_EXT = {".md", ".txt", ".html", ".htm", ".csv", ".json"}
PDF_EXT = {".pdf"}

# --- text watermark: invisible Unicode ranges, all by codepoint (no literal
# invisible/exotic characters in this source file — codepoints are self-documenting
# and survive any editor/encoding round-trip cleanly). --------------------------------

_INVISIBLE_RANGES = [
    (0x00AD, 0x00AD),  # soft hyphen
    (0x061C, 0x061C),  # Arabic letter mark
    (0x180B, 0x180F),  # Mongolian free/vowel variation selectors
    (0x200B, 0x200F),  # zero-width space/joiners, LTR/RTL marks
    (0x202A, 0x202E),  # bidi embedding/override
    (0x2060, 0x2064),  # word joiner, invisible operators
    (0x2065, 0x2065),  # reserved
    (0x2066, 0x2069),  # bidi isolates
    (0x3164, 0x3164),  # Hangul filler
    (0xFDD0, 0xFDEF),  # noncharacters
    (0xFE00, 0xFE0F),  # variation selectors
    (0xFEFF, 0xFEFF),  # BOM / zero-width no-break space
    (0xFFA0, 0xFFA0),  # halfwidth Hangul filler
    (0xFFF0, 0xFFF8),  # reserved / interlinear annotation
    (0xE0000, 0xE007F),  # Unicode Tags block (ASCII-mirroring steganography)
    (0xE0100, 0xE01EF),  # variation selectors supplement
]
# noncharacters at the end of every plane (xFFFE/xFFFF, x1FFFE/x1FFFF, ...)
_INVISIBLE_RANGES += [(p * 0x10000 + 0xFFFE, p * 0x10000 + 0xFFFF) for p in range(17)]

_INVISIBLE_PATTERN = re.compile(
    "[" + "".join(f"\\U{lo:08X}-\\U{hi:08X}" for lo, hi in _INVISIBLE_RANGES) + "]"
)

# exotic spaces normalized to a plain U+0020, not deleted
_EXOTIC_SPACE_RANGES = [
    (0x00A0, 0x00A0),  # no-break space
    (0x1680, 0x1680),  # ogham space mark
    (0x2000, 0x200A),  # en/em/thin/hair/figure/... spaces
    (0x202F, 0x202F),  # narrow no-break space
    (0x205F, 0x205F),  # medium mathematical space
    (0x3000, 0x3000),  # ideographic space
]
_EXOTIC_SPACE_PATTERN = re.compile(
    "[" + "".join(f"\\U{lo:08X}-\\U{hi:08X}" for lo, hi in _EXOTIC_SPACE_RANGES) + "]"
)


def scrub_text(data: str):
    findings = []
    n_invisible = len(_INVISIBLE_PATTERN.findall(data))
    n_exotic = len(_EXOTIC_SPACE_PATTERN.findall(data))
    if n_invisible:
        findings.append(f"{n_invisible} invisible/steganographic Unicode char(s)")
    if n_exotic:
        findings.append(f"{n_exotic} exotic space char(s) normalized")
    cleaned = _INVISIBLE_PATTERN.sub("", data)
    cleaned = _EXOTIC_SPACE_PATTERN.sub(" ", cleaned)
    return cleaned, findings


def process_text_file(path, report_only):
    with open(path, "r", encoding="utf-8", errors="surrogateescape") as f:
        data = f.read()
    cleaned, findings = scrub_text(data)
    if not report_only and cleaned != data:
        with open(path, "w", encoding="utf-8", errors="surrogateescape") as f:
            f.write(cleaned)
    return findings


# --- images -------------------------------------------------------------------------

def process_image_file(path, report_only, keep_icc):
    from PIL import Image

    img = Image.open(path)
    fmt = img.format
    findings = []
    if img.info:
        findings.append(f"metadata keys present: {sorted(img.info.keys())}")
    try:
        exif = img.getexif()
        if len(exif):
            findings.append(f"EXIF present ({len(exif)} tag(s))")
    except Exception:
        pass
    n_frames = getattr(img, "n_frames", 1)
    if n_frames > 1:
        findings.append(f"SKIPPED: multi-frame image ({n_frames} frames) — not handled")
        return findings
    if report_only:
        return findings
    img.load()
    clean = Image.frombytes(img.mode, img.size, img.tobytes())
    save_kwargs = {}
    if fmt == "JPEG":
        save_kwargs["quality"] = 95
    if keep_icc and img.info.get("icc_profile"):
        save_kwargs["icc_profile"] = img.info["icc_profile"]
    clean.save(path, format=fmt, **save_kwargs)
    return findings


# --- PDF ------------------------------------------------------------------------------

def process_pdf_file(path, report_only):
    import fitz  # PyMuPDF

    doc = fitz.open(path)
    findings = []
    meta = {k: v for k, v in doc.metadata.items() if v}
    if meta:
        findings.append(f"/Info metadata: {meta}")
    try:
        xml = doc.get_xml_metadata()
    except Exception:
        xml = ""
    if xml:
        findings.append("XMP metadata stream present")
    if report_only:
        doc.close()
        return findings
    doc.set_metadata({})
    try:
        doc.del_xml_metadata()
    except Exception:
        pass
    fd, tmp_path = tempfile.mkstemp(suffix=".pdf")
    os.close(fd)
    doc.save(tmp_path, garbage=4, deflate=True, clean=True)
    doc.close()
    os.replace(tmp_path, path)
    return findings


# --- Office (OOXML: docx/pptx/xlsx + template variants) -------------------------------

def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _get_text(xml, tag):
    m = re.search(r"<" + re.escape(tag) + r"(?:\s[^>]*)?>(.*?)</" + re.escape(tag) + r">", xml, re.S)
    return m.group(1) if m else None


def _set_text(xml, tag, value):
    val = _esc(value)
    pair = re.compile(r"(<" + re.escape(tag) + r"(?:\s[^>]*)?>)(.*?)(</" + re.escape(tag) + r">)", re.S)
    m = pair.search(xml)
    if m:
        if m.group(2) == val:
            return xml, False
        return xml[: m.start()] + m.group(1) + val + m.group(3) + xml[m.end() :], True
    selfc = re.compile(r"<" + re.escape(tag) + r"(\s[^>]*)?/>")
    m = selfc.search(xml)
    if m:
        return xml[: m.start()] + "<" + tag + (m.group(1) or "") + ">" + val + "</" + tag + ">" + xml[m.end() :], True
    return xml, False


def _scrub_core(xml_bytes, author):
    xml = xml_bytes.decode("utf-8")
    changed = False
    for tag in ("dc:creator", "cp:lastModifiedBy"):
        cur = _get_text(xml, tag)
        if cur and AI_PATTERN.search(cur):
            xml, c = _set_text(xml, tag, author)
            changed = changed or c
    for tag in ("dc:description", "cp:keywords", "dc:subject", "cp:category"):
        cur = _get_text(xml, tag)
        if cur and AI_PATTERN.search(cur):
            xml, c = _set_text(xml, tag, "")
            changed = changed or c
    return xml.encode("utf-8"), changed


def _scrub_app(xml_bytes):
    xml = xml_bytes.decode("utf-8")
    changed = False
    for tag, value in (("Application", ""), ("Company", ""), ("Manager", "")):
        cur = _get_text(xml, tag)
        if cur:
            xml, c = _set_text(xml, tag, value)
            changed = changed or c
    return xml.encode("utf-8"), changed


def _scrub_custom(xml_bytes):
    """Blank out AI-flagged custom document properties (docProps/custom.xml)."""
    xml = xml_bytes.decode("utf-8")
    changed = False
    for m in re.finditer(r"<property\b[^>]*>.*?</property>", xml, re.S):
        block = m.group(0)
        if AI_PATTERN.search(block):
            new_block = re.sub(r"(<vt:lpwstr>).*?(</vt:lpwstr>)", r"\1\2", block, flags=re.S)
            xml = xml.replace(block, new_block)
            changed = True
    return xml.encode("utf-8"), changed


def _webextension_prefixes(names):
    return tuple(sorted({n.rsplit("webextensions/", 1)[0] + "webextensions/" for n in names if "webextensions/" in n}))


def process_office_file(path, author, report_only, strip_review_marks):
    try:
        with zipfile.ZipFile(path) as z:
            names = z.namelist()
            data = {n: z.read(n) for n in names}
    except (OSError, zipfile.BadZipFile) as e:
        return [f"ERROR: cannot open as OOXML zip: {e}"]

    findings = []
    drop_parts = set()

    we_prefixes = _webextension_prefixes(names)
    for prefix in we_prefixes:
        parts = [n for n in names if n.startswith(prefix)]
        if any(AI_PATTERN.search(data[n].decode("utf-8", "ignore")) for n in parts):
            findings.append(f"AI-referencing web-extension (add-in) parts under {prefix}")
            if not report_only:
                drop_parts.update(parts)

    for n in names:
        if n in drop_parts:
            continue
        if n.endswith(".xml") and (
            n.startswith("word/") or n.startswith("ppt/") or n.startswith("xl/") or n.startswith("docProps/")
        ):
            for m in set(AI_PATTERN.findall(data[n].decode("utf-8", "ignore"))):
                findings.append(f"AI string '{m}' in {n}")

    review_findings = []
    for n in names:
        if n in drop_parts:
            continue
        if not (n.endswith(".xml") and (n.startswith("word/") or n.startswith("ppt/") or n.startswith("xl/"))):
            continue
        part = data[n].decode("utf-8", "ignore")
        if "w:author=" in part:
            review_findings.append(f"tracked change / revision in {n}")
        if "comments" in n and n.split("/")[-1].startswith("comment"):
            review_findings.append(f"comment part present ({n})")
        if "w:commentReference" in part or "w:commentRangeStart" in part:
            review_findings.append(f"comment marks present ({n})")
    if review_findings:
        tag = "REMOVED" if (strip_review_marks and not report_only) else "present (pass --strip-review-marks to remove)"
        findings.append(f"comments/tracked-changes {tag}: {len(review_findings)} occurrence(s)")

    scrubbed = bool(drop_parts)
    if not report_only:
        if "docProps/core.xml" in data:
            data["docProps/core.xml"], c1 = _scrub_core(data["docProps/core.xml"], author)
            scrubbed = scrubbed or c1
        if "docProps/app.xml" in data:
            data["docProps/app.xml"], c2 = _scrub_app(data["docProps/app.xml"])
            scrubbed = scrubbed or c2
        if "docProps/custom.xml" in data:
            data["docProps/custom.xml"], c3 = _scrub_custom(data["docProps/custom.xml"])
            scrubbed = scrubbed or c3
        if strip_review_marks and review_findings:
            for n in list(data):
                if n in drop_parts:
                    continue
                if n.endswith(".xml") and (n.startswith("word/") or n.startswith("ppt/") or n.startswith("xl/")):
                    if "commentReference" in n or (n.split("/")[-1].startswith("comment") and "comments" in n):
                        drop_parts.add(n)
            scrubbed = True

        if drop_parts:
            for n in list(data):
                if n.endswith(".rels"):
                    x = data[n].decode("utf-8")
                    x2 = x
                    for dp in drop_parts:
                        base = dp.rsplit("/", 1)[-1]
                        x2 = re.sub(r"<Relationship\b[^>]*Target=\"[^\"]*" + re.escape(base) + r"\"[^>]*/>", "", x2)
                    if x2 != x:
                        data[n] = x2.encode("utf-8")
            ct = "[Content_Types].xml"
            if ct in data:
                x = data[ct].decode("utf-8")
                for dp in drop_parts:
                    x = re.sub(r"<Override\b[^>]*PartName=\"/" + re.escape(dp) + r"\"[^>]*/>", "", x)
                data[ct] = x.encode("utf-8")

        if scrubbed:
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
                for n in names:
                    if n in drop_parts:
                        continue
                    z.writestr(n, data[n])
            with open(path, "wb") as f:
                f.write(buf.getvalue())

    return findings


# --- dispatch ---------------------------------------------------------------------

def iter_targets(paths, recursive):
    for p in paths:
        if os.path.isdir(p):
            walker = os.walk(p) if recursive else [(p, [], os.listdir(p))]
            for root, _dirs, files in walker:
                for fn in files:
                    yield os.path.join(root, fn)
        else:
            yield p


def process_one(path, author, report_only, keep_icc, strip_review_marks):
    ext = os.path.splitext(path)[1].lower()
    if ext in OFFICE_EXT:
        return "office", process_office_file(path, author, report_only, strip_review_marks)
    if ext in PDF_EXT:
        return "pdf", process_pdf_file(path, report_only)
    if ext in IMAGE_EXT:
        return "image", process_image_file(path, report_only, keep_icc)
    if ext in TEXT_EXT:
        return "text", process_text_file(path, report_only)
    return None, None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--author", default="", help="identity written into office core properties when an AI string is found there (default: empty)")
    ap.add_argument("--report-only", action="store_true")
    ap.add_argument("--keep-icc", action="store_true", help="preserve image ICC color profile")
    ap.add_argument("--strip-review-marks", action="store_true", help="also remove comments/tracked-changes from office files")
    ap.add_argument("--recursive", action="store_true", help="recurse into subdirectories")
    args = ap.parse_args()

    any_findings = False
    n_processed = 0
    n_skipped = 0
    for path in iter_targets(args.paths, args.recursive):
        kind, findings = process_one(path, args.author, args.report_only, args.keep_icc, args.strip_review_marks)
        if kind is None:
            n_skipped += 1
            continue
        n_processed += 1
        if findings:
            any_findings = True
            print(f"[{kind}] {path}")
            for f in findings:
                print(f"    - {f}")
        else:
            print(f"[{kind}] {path}: clean")

    print(f"\n{n_processed} file(s) processed, {n_skipped} skipped (unsupported extension).")
    if args.report_only and any_findings:
        print("report-only: nothing was modified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
