import re
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from app.api.deps import current_admin

router = APIRouter(prefix="/admin/uploads", tags=["uploads"])

UPLOAD_ROOT = Path(__file__).resolve().parents[3] / "uploads"
ALLOWED_EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg"}


@router.post("")
async def upload_file(
    file: UploadFile = File(...),
    folder: str = Form("general"),
    _: dict = Depends(current_admin),
):
    safe_folder = re.sub(r"[^a-zA-Z0-9_-]+", "", folder or "general") or "general"
    name = file.filename or "upload.bin"
    ext = Path(name).suffix.lower()
    if ext not in ALLOWED_EXT:
        raise HTTPException(status_code=400, detail="tipo de archivo no permitido")
    target_dir = UPLOAD_ROOT / safe_folder
    target_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid4().hex}{ext}"
    path = target_dir / filename
    data = await file.read()
    path.write_bytes(data)
    url = f"/media/uploads/{safe_folder}/{filename}"
    return {"url": url, "path": url}
