from pathlib import Path as path
import shutil

from xml.sax.saxutils import escape
import mammoth
from xhtml2pdf import pisa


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


def _docx_to_pdf(in_path: path, out_path: path) -> None:
    with open(in_path, "rb") as f:
        body = mammoth.convert_to_html(f).value  

    html = f"""
    <html><head><meta charset="utf-8">
    <style>
      @page {{ size: A4; margin: 2cm; }}
      body {{ font-family: Helvetica; font-size: 11pt; }}
      table {{ border-collapse: collapse; }}
      td, th {{ border: 1px solid #999; padding: 4px; }}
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
        _docx_to_pdf(input_path, output_path)
    elif ext == ".pdf":
        shutil.copy(input_path, output_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")

