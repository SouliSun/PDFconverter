from pathlib import Path as path
import shutil
import tempfile
import subprocess
import argparse
import sys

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


def find_office() -> str | None:

    for name in ("soffice", "libreoffice"):
        found = shutil.which(name)
        if found:
            return found
    for candidate in (
        "/Applications/LibreOffice.app/Contents/MacOS/soffice",
        r"C:\Program Files\LibreOffice\program\soffice.exe",
        r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
    ):
        if path(candidate).exists():
            return candidate
    return None


def office_to_pdf(office_path: path, out: path) -> None:
    soffice = find_office()
    if not soffice:
        raise RuntimeError("LibreOffice is not installed or not found in PATH.")

    with tempfile.TemporaryDirectory() as tmpdir, tempfile.TemporaryDirectory() as profile:
        result = subprocess.run(
            [
                soffice,
                f"-env:UserInstallation={path(profile).as_uri()}",
                "--headless",
                "--convert-to", "pdf",
                "--outdir", tmpdir,
                str(office_path),
            ],
            capture_output=True, text=True, timeout=180,
        )
        produced = path(tmpdir) / (office_path.stem + ".pdf")
        if not produced.exists():
            raise RuntimeError(f"LibreOffice failed: {result.stdout} {result.stderr}")
        shutil.move(str(produced), str(out))

def convert_to_pdf(input_path: path, output_path: path) -> None:
    ext = input_path.suffix.lower()
    if ext in IMAGE_EXTS:
        image_to_pdf(input_path, output_path)
    elif ext in OFFICE_EXTS:
        office_to_pdf(input_path, output_path)
    elif ext == ".pdf":
        shutil.copy(input_path, output_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")

def unique(path: path) -> path:
    if not path.exists():
        return path
    i = 1
    while True:
        new_path = path.with_name(f"{path.stem}_{i}{path.suffix}")
        if not new_path.exists():
            return new_path
        i += 1

def main():
    p  = argparse.ArgumentParser(description="Convert images and office documents to PDF.")
    p.add_argument("files", nargs="+", type=path ,help="Input files to convert.")
    p.add_argument("--outdir", type=path, default=path("outputs"), help="Output directory for converted PDF files (default: outputs).")

    args = p.parse_args()

    if args.outdir:
        args.outdir.mkdir(parents=True, exist_ok=True)

    produced, failures = [], 0

    with tempfile.TemporaryDirectory() as tmpdir:
        for file in args.files:
            if not file.is_file():
                print(f"Skipping {file}: not a valid file.")
                failures += 1
                continue

            else:
                out = unique(args.outdir / f"{file.stem}.pdf")

            try:
                convert_to_pdf(file, out)
                produced.append(out)
            except Exception as e:
                print(f"FAILED {file}: {e}")
                failures += 1

    return 1 if failures else 0

if __name__ == "__main__":
    sys.exit(main())