from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from pdfconverter.backend import routes

app = FastAPI()

app.include_router(routes.router, prefix="/api")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

frontend_dist = Path(__file__).resolve().parents[1] / "frontend" / "dist"
if frontend_dist.is_dir():
    frontend_root = frontend_dist.resolve()

    @app.get("/{path:path}", include_in_schema=False)
    async def serve_frontend(path: str):
        if path == "api" or path.startswith("api/"):
            raise HTTPException(status_code=404, detail="Not found")

        requested_path = (frontend_root / path).resolve()
        if not requested_path.is_relative_to(frontend_root):
            raise HTTPException(status_code=404, detail="Not found")
        if requested_path.is_file():
            return FileResponse(requested_path)
        if Path(path).suffix:
            raise HTTPException(status_code=404, detail="Not found")
        return FileResponse(frontend_root / "index.html")