from fastapi import APIRouter, BackgroundTasks, File, UploadFile, HTTPException
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
import tempfile
import shutil
from .convert2pdf import convert_to_pdf, IMAGE_EXTS, OFFICE_EXTS, MAX_UPLOAD_BYTES, merge_pdf
import subprocess
from fastapi.responses import FileResponse

MAX_FILES = 20
ALLOWED_EXTS = IMAGE_EXTS | OFFICE_EXTS | {".pdf"}
MAX_TOTAL_BYTES = 60 * 1024 * 1024

router = APIRouter()

@contextmanager
def _cleanup_workdir_on_error(workdir: Path) -> Iterator[None]:
    completed = False
    try:
        yield
        completed = True
    finally:
        if not completed:
            shutil.rmtree(workdir, ignore_errors=True)

@router.post("/convert")
async def convert_file(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded")

    safe_name = Path(file.filename).name
    ext = Path(safe_name).suffix.lower()
    if ext not in IMAGE_EXTS and ext not in OFFICE_EXTS and ext != ".pdf":
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {ext}")

    workdir = Path(tempfile.mkdtemp(prefix="convert_"))
    with _cleanup_workdir_on_error(workdir):
        background_tasks.add_task(shutil.rmtree, workdir, ignore_errors=True)

        in_path = workdir / safe_name
        out_path = workdir / (Path(safe_name).stem + ".pdf")

        size = 0
        with open(in_path, "wb") as f:
            while chunk := file.file.read(1024 * 1024):
                size += len(chunk)
                if size > MAX_UPLOAD_BYTES:
                    raise HTTPException(status_code=400, detail="File too large")
                f.write(chunk)

        try:
            convert_to_pdf(in_path, out_path)
        except subprocess.TimeoutExpired:
            raise HTTPException(status_code=504, detail="Conversion timed out")
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

        return FileResponse(out_path, media_type="application/pdf", filename=out_path.name)

@router.post("/merge")
async def merge_files(background_tasks: BackgroundTasks, files: list[UploadFile] = File(...)):
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")
    if len(files) > MAX_FILES:
        raise HTTPException(status_code=400, detail=f"Too many files. Maximum allowed is {MAX_FILES}")

    workdir = Path(tempfile.mkdtemp(prefix="merge_"))
    with _cleanup_workdir_on_error(workdir):
        background_tasks.add_task(shutil.rmtree, workdir, ignore_errors=True)

        pdf_paths, total = [], 0
        for i, file in enumerate(files):
            name = Path(file.filename).name
            ext = Path(name).suffix.lower()
            if ext not in ALLOWED_EXTS:
                raise HTTPException(status_code=400, detail=f"Unsupported file type: {ext}")

            in_path = workdir / f"{i:02d}_{name}"
            out_path = workdir / f"{i:02d}_out.pdf"

            size = 0
            with open(in_path, "wb") as f:
                while chunk := file.file.read(1024 * 1024):
                    size += len(chunk)
                    total += len(chunk)
                    if size > MAX_UPLOAD_BYTES or total > MAX_TOTAL_BYTES:
                        raise HTTPException(status_code=400, detail=f"File too large: {name}")
                    f.write(chunk)

            try:
                convert_to_pdf(in_path, out_path)
            except Exception:
                raise HTTPException(status_code=500, detail=f"Error converting file: {name}")
            pdf_paths.append(out_path)

        merged_path = workdir / "merged.pdf"
        try:
            merge_pdf(pdf_paths, merged_path)
        except Exception:
            raise HTTPException(status_code=400, detail="Error merging PDF files")
        return FileResponse(merged_path, media_type="application/pdf", filename="merged.pdf")