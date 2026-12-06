from pathlib import Path as path
import shutil

from pypdf import PdfWriter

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