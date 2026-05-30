from pathlib import Path

from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app.modification.applier import ModificationApplier
from app.storage.repository import ReviewRepository, ReviewStatus

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


def _get_record(review_id: str):
    record = ReviewRepository().get(review_id)
    if record is None:
        raise HTTPException(status_code=404, detail="审查记录不存在")
    return record


@router.get("/review/{review_id}")
async def review_page(request: Request, review_id: str):
    record = _get_record(review_id)
    return templates.TemplateResponse(
        request,
        "review.html",
        {
            "request": request,
            "record": record,
            "status_label": {
                ReviewStatus.PENDING: "处理中",
                ReviewStatus.COMPLETED: "已完成",
                ReviewStatus.FAILED: "失败",
            }.get(record.status, record.status.value),
        },
    )


@router.post("/review/{review_id}/decide")
async def decide_suggestion(
    review_id: str,
    suggestion_id: str = Form(...),
    decision: str = Form(...),
):
    if decision not in {"accepted", "rejected"}:
        raise HTTPException(status_code=400, detail="无效的决定")
    repository = ReviewRepository()
    record = _get_record(review_id)
    if suggestion_id not in {s.id for s in record.suggestions}:
        raise HTTPException(status_code=404, detail="建议不存在")
    repository.update_decision(review_id, suggestion_id, decision)
    return RedirectResponse(url=f"/review/{review_id}", status_code=303)


@router.post("/review/{review_id}/apply")
async def apply_modifications(review_id: str):
    record = _get_record(review_id)
    if record.status != ReviewStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="审查尚未完成")
    ModificationApplier().apply(record)
    return RedirectResponse(url=f"/review/{review_id}", status_code=303)


@router.get("/review/{review_id}/download")
async def download_revised(review_id: str):
    record = _get_record(review_id)
    if not record.output_path or not Path(record.output_path).exists():
        raise HTTPException(status_code=404, detail="尚未生成修改后的文档，请先应用修改")
    filename = f"revised_{record.filename}"
    return FileResponse(
        path=record.output_path,
        filename=filename,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )
