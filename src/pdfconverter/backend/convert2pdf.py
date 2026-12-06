from pathlib import Path as path
import shutil

from xml.sax.saxutils import escape
import mammoth
from pypdf import PdfWriter
from xhtml2pdf import pisa

import dxpdf

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".gif"}
OFFICE_EXTS = {".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx"}
MAX_UPLOAD_BYTES = 25 * 1024 * 1024  # 25 MB

def image_to_pdf(image_path: path, out: path) -> None:
    try:
        import img2pdf
    except ImportError:
        raise RuntimeError("img2pdf is not installed. Run: pip install img2pdf")
    with open(out, "wb") as f:
        f.write(img2pdf.convert(str(image_path)))


import re

STYLE_MAP = "p[style-name='Title'] => h1.title:fresh"

def _docx_to_pdf(in_path: path, out_path: path) -> None:
    with open(in_path, "rb") as f:
        body = mammoth.convert_to_html(f, style_map=STYLE_MAP).value

    def shade_header(m):
        return m.group(1) + m.group(2).replace("<td", '<td class="hdr"') + m.group(3)
    body = re.sub(r"(<table>\s*<tr>)(.*?)(</tr>)", shade_header, body, flags=re.S)

    html = f"""
    <html><head><meta charset="utf-8">
    <style>
      @page {{ size: A4; margin: 2cm; }}
      body {{ font-family: Helvetica; font-size: 11pt; }}
      h1 {{ font-size: 18pt; margin-top: 16pt; margin-bottom: 6pt; }}
      h1.title {{ font-size: 24pt; margin-top: 0; }}
      h2 {{ font-size: 13pt; margin-top: 10pt; margin-bottom: 5pt; }}
      table {{ border-collapse: collapse; }}
      td {{ border: 1px solid #999999; padding: 4px; }}
      td.hdr {{ background-color: #D9E2F3; font-weight: bold; }}
      img {{ max-width: 100%; }}
    </style></head><body>{body}</body></html>
    """
    with open(out_path, "wb") as out:
        result = pisa.CreatePDF(html, dest=out, encoding="utf-8")
    if result.err:
        raise ValueError("Could not convert this document")

def convert_to_pdf(input_path: path, output_path: path) -> None:
    ext = input_path.suffix.lower()
    if ext in IMAGE_EXTS:
        image_to_pdf(input_path, output_path)
    elif ext in OFFICE_EXTS:
        dxpdf.convert_file(str(input_path), str(output_path))
    elif ext == ".pdf":
        shutil.copy(input_path, output_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")

def merge_pdf(pdfs_path: list[path], output_path: path) -> None:
    with PdfWriter() as writer:
        for pdf_path in pdfs_path:
            writer.append(str(pdf_path))
        writer.write(str(output_path))