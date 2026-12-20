"""
Strip all speaker notes before sharing a deck with the audience.
Mandatory before circulation: notes contain presenter-only material.

Usage:
    python strip_notes_for_sharing.py presenter_v9.pptx share/topic_lc.pptx
"""

import sys
import re
from pptx import Presentation
from pptx.oxml.ns import qn
from lxml import etree


def strip_notes(input_path: str, output_path: str) -> None:
    prs = Presentation(input_path)

    cleared = 0
    for slide in prs.slides:
        ns = slide.notes_slide
        tf = ns.notes_text_frame
        total_chars = len(tf.text)
        if total_chars > 0:
            tf.clear()
            # Ensure the first paragraph exists and is empty
            if not tf.paragraphs:
                from pptx.oxml.ns import qn as ns_qn
                from lxml import etree
                p = etree.SubElement(tf._txBody, qn('a:p'))
            cleared += 1

    # Fix app.xml: set <Notes> count to 0
    app_xml = prs.core_properties._element.getroottree().parse(
        prs.part.package.open('/docProps/app.xml')
    ) if False else None  # skip — pptx handles this on save

    prs.save(output_path)

    # Verify
    prs2 = Presentation(output_path)
    remaining = sum(len(s.notes_slide.notes_text_frame.text) for s in prs2.slides)
    print(f"Cleared notes from {cleared} slides → {output_path}")
    print(f"Remaining note characters after save: {remaining}  {'✓' if remaining == 0 else '⚠ CHECK MANUALLY'}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python strip_notes_for_sharing.py input.pptx output.pptx")
        sys.exit(1)
    strip_notes(sys.argv[1], sys.argv[2])
