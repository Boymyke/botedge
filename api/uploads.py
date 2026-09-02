import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse
from pathlib import Path
import subprocess

from config import settings

router = APIRouter(prefix="/api/uploads", tags=["Uploads"])


@router.get("/open", response_class=HTMLResponse)
async def open_file_locally(path: str, reveal: bool = False):
    p = Path(path)
    if not p.is_absolute():
        resolved_path = settings.upload_path / p
        if not resolved_path.exists():
            resolved_path = Path(__file__).resolve().parent.parent.parent / "workspace" / p
            if not resolved_path.exists():
                resolved_path = Path(__file__).resolve().parent.parent / p
    else:
        resolved_path = p

    if not resolved_path.exists():
        raise HTTPException(status_code=404, detail=f"File not found: {path}")

    cmd = ["open", "-R", str(resolved_path)] if reveal else ["open", str(resolved_path)]
    try:
        subprocess.run(cmd, check=True)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to open file: {e}")

    return """
    <html>
    <head>
      <title>Opening File</title>
      <style>
        body {
          font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
          text-align: center;
          padding-top: 80px;
          background: #0b0f19;
          color: #f1f5f9;
        }
        h2 { font-weight: 600; color: #1576FF; }
        p { color: #94a3b8; font-size: 14px; }
      </style>
    </head>
    <body>
      <h2>Opening File on Host</h2>
      <p>Successfully triggered file opening. You can close this tab now.</p>
      <script>setTimeout(function() { window.close(); }, 1200);</script>
    </body>
    </html>
    """


@router.post("")
async def upload_file(file: UploadFile = File(...)):
    file_id = f"file-{uuid.uuid4()}"
    original_filename = file.filename or "file"
    file_extension = Path(original_filename).suffix
    saved_filename = f"{file_id}{file_extension}"

    upload_path = settings.upload_path / saved_filename

    content = await file.read()
    file_size = len(content)

    with open(upload_path, "wb") as f:
        f.write(content)

    preview_url = f"/static/uploads/{saved_filename}"

    return {
        "id": file_id,
        "name": original_filename,
        "size": file_size,
        "type": file.content_type,
        "previewUrl": preview_url,
    }
