import uuid
from pathlib import Path

from fastapi import APIRouter, File, Request, UploadFile
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from app.config import settings
from app.pipeline.review_pipeline import ReviewPipeline
from app.storage.repository import ReviewRecord, ReviewRepository

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/")
async def upload_page(request: Request):
    return templates.TemplateResponse(
        request,
        "upload.html",
        {"request": request, "llm_enabled": settings.llm_enabled},
    )


@router.post("/upload")
async def upload_document(request: Request, file: UploadFile = File(...)):
    repository = ReviewRepository()
    repository.ensure_dirs()

    if not file.filename or not file.filename.lower().endswith(".docx"):
        return templates.TemplateResponse(
            request,
            "upload.html",
            {
                "request": request,
                "error": "请上传 .docx 格式的 Word 文档。",
                "llm_enabled": settings.llm_enabled,
            },
            status_code=400,
        )

    review_id = str(uuid.uuid4())
    upload_path = settings.uploads_dir / f"{review_id}_{file.filename}"
    content = await file.read()
    upload_path.write_bytes(content)

    record = ReviewRecord(
        id=review_id,
        filename=file.filename,
        upload_path=str(upload_path),
    )
    repository.save(record)

    pipeline = ReviewPipeline(repository=repository)
    pipeline.run(record)

    return RedirectResponse(url=f"/review/{review_id}", status_code=303)
