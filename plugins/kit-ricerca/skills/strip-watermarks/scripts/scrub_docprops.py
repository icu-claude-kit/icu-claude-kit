#!/usr/bin/env python3
"""Normalizza docProps/core.xml e docProps/app.xml di un DOCX.

Toglie titoli ereditati da altri documenti, descrizioni di tool, percorsi di
template di terzi e nomi di autore estranei, lasciando intatto tutto il resto
del pacchetto (ogni altra entry dello zip viene ricopiata invariata).

Usage: scrub_docprops.py <file.docx> [<file.docx> ...] --author "Nome Cognome"
"""
import re
import shutil
import sys
import tempfile
import zipfile

AUTHOR = ""  # set with --author "Name Surname"; empty = blank creator/lastModifiedBy


def scrub_core(xml: str) -> tuple[str, list[str]]:
    changes = []

    def empty_tag(x, tag):
        nonlocal changes
        m = re.search(rf"<{tag}>(.*?)</{tag}>", x, re.S)
        if m and m.group(1).strip():
            changes.append(f"{tag}: rimosso «{m.group(1)[:60]}»")
            x = re.sub(rf"<{tag}>.*?</{tag}>", f"<{tag}/>", x, flags=re.S)
        return x

    for tag in ("dc:title", "dc:subject", "dc:description", "cp:keywords", "cp:category"):
        xml = empty_tag(xml, tag)

    for tag in ("dc:creator", "cp:lastModifiedBy"):
        m = re.search(rf"<{tag}>(.*?)</{tag}>", xml, re.S)
        cur = m.group(1) if m else ""
        if cur != AUTHOR:
            changes.append(f"{tag}: «{cur}» -> «{AUTHOR}»")
            if m:
                xml = re.sub(rf"<{tag}>.*?</{tag}>", f"<{tag}>{AUTHOR}</{tag}>", xml, flags=re.S)
            else:
                xml = xml.replace(f"<{tag}/>", f"<{tag}>{AUTHOR}</{tag}>")

    if "<cp:lastPrinted>" in xml:
        changes.append("cp:lastPrinted: rimosso")
        xml = re.sub(r"<cp:lastPrinted>.*?</cp:lastPrinted>", "", xml, flags=re.S)

    return xml, changes


def scrub_app(xml: str) -> tuple[str, list[str]]:
    changes = []

    m = re.search(r"<Template>(.*?)</Template>", xml, re.S)
    if m and m.group(1) != "Normal.dotm":
        changes.append(f"Template: «{m.group(1)[:70]}» -> Normal.dotm")
        xml = re.sub(r"<Template>.*?</Template>", "<Template>Normal.dotm</Template>", xml, flags=re.S)

    m = re.search(r"<TitlesOfParts>.*?</TitlesOfParts>", xml, re.S)
    if m and re.search(r"<vt:lpstr>[^<]+</vt:lpstr>", m.group(0)):
        titles = re.findall(r"<vt:lpstr>([^<]+)</vt:lpstr>", m.group(0))
        changes.append(f"TitlesOfParts: rimossi {len(titles)} titolo/i («{titles[0][:60]}»)")
        n = len(re.findall(r"<vt:lpstr", m.group(0)))
        vuoto = ('<TitlesOfParts><vt:vector size="%d" baseType="lpstr">' % n
                 + "<vt:lpstr></vt:lpstr>" * n + "</vt:vector></TitlesOfParts>")
        xml = xml.replace(m.group(0), vuoto)

    m = re.search(r"<Company>(.*?)</Company>", xml, re.S)
    if m and m.group(1).strip():
        changes.append(f"Company: rimosso «{m.group(1)[:40]}»")
        xml = re.sub(r"<Company>.*?</Company>", "<Company></Company>", xml, flags=re.S)

    m = re.search(r"<Manager>(.*?)</Manager>", xml, re.S)
    if m and m.group(1).strip():
        changes.append(f"Manager: rimosso «{m.group(1)[:40]}»")
        xml = re.sub(r"<Manager>.*?</Manager>", "<Manager></Manager>", xml, flags=re.S)

    return xml, changes


def scrub(path: str) -> list[str]:
    all_changes = []
    tmp = tempfile.NamedTemporaryFile(suffix=".docx", delete=False).name
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename.startswith("docProps/thumbnail."):
                # 04/12/2026: first-page preview frozen from an older document (stale title, old journal)
                all_changes.append(f"{item.filename}: anteprima rimossa")
                continue
            if item.filename == "_rels/.rels":
                data = re.sub(rb'<Relationship [^>]*Target="/?docProps/thumbnail\.[a-z]+"[^>]*/>', b"", data)
            elif item.filename == "docProps/core.xml":
                new, ch = scrub_core(data.decode("utf-8"))
                data = new.encode("utf-8")
                all_changes += [f"core.xml {c}" for c in ch]
            elif item.filename == "docProps/app.xml":
                new, ch = scrub_app(data.decode("utf-8"))
                data = new.encode("utf-8")
                all_changes += [f"app.xml  {c}" for c in ch]
            elif item.filename == "docProps/custom.xml":
                # 04/12/2026: inherited template carried a third party's _AuthorEmail / _EmailSubject here
                names = re.findall(r'<property [^>]*name="([^"]+)"', data.decode("utf-8"))
                if names:
                    all_changes.append(f"custom.xml: rimosse {len(names)} proprietà ({', '.join(names)})")
                    data = re.sub(rb"<property .*?</property>", b"", data, flags=re.S)
            zout.writestr(item, data)
    shutil.move(tmp, path)
    return all_changes


args = sys.argv[1:]
if "--author" in args:
    i = args.index("--author")
    AUTHOR = args[i + 1]
    del args[i : i + 2]

for f in args:
    print(f"=== {f.split('/')[-1]}")
    ch = scrub(f)
    print("\n".join("    " + c for c in ch) if ch else "    niente da togliere")
