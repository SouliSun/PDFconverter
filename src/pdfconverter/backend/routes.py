from fastapi import APIRouter, BackgroundTasks, File, UploadFile, HTTPException
from pathlib import Path
import tempfile
import shutil
from .convert2pdf import convert_to_pdf, IMAGE_EXTS, OFFICE_EXTS, MAX_UPLOAD_BYTES
import subprocess
from fastapi.responses import FileResponse

router = APIRouter()

@router.post("/convert")
async def convert_file(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded")

    safe_name = Path(file.filename).name
    ext = Path(safe_name).suffix.lower()
    if ext not in IMAGE_EXTS and ext not in OFFICE_EXTS and ext != ".pdf":
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {ext}")

    workdir = Path(tempfile.mkdtemp(prefix="convert_"))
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