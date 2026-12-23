"""
Build script for V-17.0-Магістерська_робота_122.docx.

Produces a clean final-submission release based on V-16.6 with ALL editing
history, comments, and tracked changes completely removed:
- Removes all w:commentRangeStart, w:commentRangeEnd, w:commentReference.
- Unwraps (accepts) all w:ins tracked-change elements and removes any w:del.
- Strips word/comments*.xml from the .docx archive and cleans
  word/_rels/document.xml.rels and [Content_Types].xml.
"""

from pathlib import Path
import shutil
import sys
import zipfile
import xml.etree.ElementTree as ET
import docx
from docx.oxml.ns import qn

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_v16_6 as v166
import build_v16_1 as v161

RELEASE_DIR = v161.RELEASE_DIR
OUT_DOCX = RELEASE_DIR / "V-17.0-Магістерська_робота_122.docx"
TMP_DOCX = RELEASE_DIR / "_tmp_v17_0.docx"

COMMENT_PARTS = {
    "word/comments.xml",
    "word/commentsIds.xml",
    "word/commentsExtensible.xml",
    "word/commentsExtended.xml",
}


def strip_comments_and_revisions(src_docx: Path, dst_docx: Path):
    doc = docx.Document(str(src_docx))
    body = doc.element.body

    # 1. Remove commentRangeStart, commentRangeEnd, commentReference
    for tag in ("w:commentRangeStart", "w:commentRangeEnd", "w:commentReference"):
        for el in list(body.findall(".//" + qn(tag))):
            parent = el.getparent()
            if parent is not None:
                # If commentReference is the only child inside a <w:r>, remove the empty run
                if tag == "w:commentReference" and parent.tag == qn("w:r"):
                    other = [c for c in parent if c is not el and c.tag != qn("w:rPr")]
                    if not other:
                        r_parent = parent.getparent()
                        if r_parent is not None:
                            r_parent.remove(parent)
                        continue
                parent.remove(el)

    # 2. Unwrap (accept) all <w:ins> elements and remove any <w:del>
    for ins_el in list(body.findall(".//" + qn("w:ins"))):
        parent = ins_el.getparent()
        if parent is None:
            continue
        idx = list(parent).index(ins_el)
        for offset, child in enumerate(list(ins_el)):
            ins_el.remove(child)
            parent.insert(idx + offset, child)
        parent.remove(ins_el)

    for del_el in list(body.findall(".//" + qn("w:del"))):
        parent = del_el.getparent()
        if parent is not None:
            parent.remove(del_el)

    tmp_clean = RELEASE_DIR / "_tmp_v17_0_clean.docx"
    doc.save(str(tmp_clean))

    # 3. Rebuild ZIP without word/comments*.xml and clean rels / [Content_Types].xml
    with zipfile.ZipFile(tmp_clean, "r") as zin, zipfile.ZipFile(dst_docx, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            if item.filename in COMMENT_PARTS:
                continue
            data = zin.read(item.filename)

            if item.filename == "word/_rels/document.xml.rels":
                root = ET.fromstring(data)
                for rel in list(root):
                    target = rel.attrib.get("Target", "")
                    if "comments" in target.lower():
                        root.remove(rel)
                data = ET.tostring(root, encoding="utf-8", xml_declaration=True)
            elif item.filename == "[Content_Types].xml":
                root = ET.fromstring(data)
                for ov in list(root):
                    part = ov.attrib.get("PartName", "")
                    if "comments" in part.lower():
                        root.remove(ov)
                data = ET.tostring(root, encoding="utf-8", xml_declaration=True)

            zout.writestr(item, data)

    tmp_clean.unlink(missing_ok=True)


def build():
    v166.OUT_DOCX = TMP_DOCX
    v166.build()
    strip_comments_and_revisions(TMP_DOCX, OUT_DOCX)
    TMP_DOCX.unlink(missing_ok=True)
    print(f"Saved clean {OUT_DOCX}")


if __name__ == "__main__":
    build()
