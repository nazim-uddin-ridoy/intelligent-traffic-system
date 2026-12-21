"""Web portal pages and downloadable documentation routes."""
import os
from fastapi import APIRouter
from fastapi.responses import FileResponse, HTMLResponse

from backend.config import BASE_DIR, FRONTEND_DIR

router = APIRouter(tags=["Web Portal"])


@router.get("/", response_class=HTMLResponse)
@router.get("/login", response_class=HTMLResponse)
@router.get("/admin", response_class=HTMLResponse)
@router.get("/dashboard", response_class=HTMLResponse)
@router.get("/citizen", response_class=HTMLResponse)
@router.get("/customer", response_class=HTMLResponse)
@router.get("/detector", response_class=HTMLResponse)
@router.get("/backend", response_class=HTMLResponse)
async def serve_dashboard():
    index_file = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_file):
        with open(index_file, "r", encoding="utf-8") as fh:
            return HTMLResponse(
                content=fh.read(),
                headers={"Cache-Control": "no-cache, no-store, must-revalidate, max-age=0"},
            )
    return HTMLResponse("<h1>Bangladesh Intelligent Traffic System API Running</h1>")


@router.get("/manual.pdf")
@router.get("/manual")
async def get_manual_pdf():
    pdf_path = os.path.join(BASE_DIR, "project_manual.pdf")
    if os.path.exists(pdf_path):
        return FileResponse(
            pdf_path,
            media_type="application/pdf",
            filename="Bangladesh_Traffic_System_Manual_EN_BN.pdf",
        )
    return HTMLResponse("<h1>Manual PDF not generated yet</h1>", status_code=404)


@router.get("/report.docx")
@router.get("/report")
@router.get("/doc")
async def get_report_docx():
    doc_path = os.path.join(BASE_DIR, "CSE_Final_Project_Report_And_Defense_Guide.docx")
    if os.path.exists(doc_path):
        return FileResponse(
            doc_path,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            filename="CSE_Final_Project_Report_And_Defense_Guide.docx",
        )
    return HTMLResponse("<h1>Project DOCX Report not generated yet</h1>", status_code=404)
