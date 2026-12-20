#!/usr/bin/env python3
"""Regression check for qc_numbers.py: a 'k/n (pct)' table cell is checked against its own n."""
import os, subprocess, sys, tempfile
from docx import Document
d = Document(); t = d.add_table(rows=3, cols=3)
for row, vals in zip(t.rows, [["x", "A (n=10)", "B (n=20)"], ["ok row", "3/9 (33.3)", "5/18 (27.8)"], ["bad", "3/9 (40.0)", "5/18 (27.8)"]]):
    for c, v in zip(row.cells, vals): c.text = v
d.add_paragraph("References"); d.add_paragraph("1. X"); d.add_paragraph("text [1]")
f = os.path.join(tempfile.mkdtemp(), "t.docx"); d.save(f)
out = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "qc_numbers.py"), f], capture_output=True, text=True).stdout
assert "'bad' col1" in out and "ok row" not in out, out
print("check ok")
