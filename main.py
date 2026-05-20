import os
import re
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from database import get_evidence, init_db, list_evidence, save_evidence
from services.analyzer import analyze_log_text, make_preview
from services.openai_service import generate_ai_analysis
from utils.hashing import calculate_sha256

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

MAX_UPLOAD_SIZE_MB = int(os.getenv("MAX_UPLOAD_SIZE_MB", "2"))
MAX_UPLOAD_SIZE = MAX_UPLOAD_SIZE_MB * 1024 * 1024
ALLOWED_EXTENSIONS = {".log", ".txt", ".csv", ".json"}

app = FastAPI(title="CyberForensic AI Platform", version="1.0.0")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


@app.on_event("startup")
def startup_event() -> None:
    init_db()


def read_text_file(file_path: Path) -> str:
    for encoding in ("utf-8", "utf-8-sig", "latin-1", "cp1251"):
        try:
            return file_path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    return file_path.read_text(errors="ignore")


def safe_filename(filename: str) -> str:
    name = Path(filename).name
    name = re.sub(r"[^A-Za-z0-9А-Яа-яЁёЎўҚқҒғҲҳ._-]+", "_", name)
    return name or "uploaded.log"


def validate_upload(file: UploadFile, content: bytes) -> None:
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        allowed = ", ".join(sorted(ALLOWED_EXTENSIONS))
        raise HTTPException(status_code=400, detail=f"Фақат {allowed} файллар қабул қилинади.")
    if len(content) > MAX_UPLOAD_SIZE:
        raise HTTPException(status_code=400, detail=f"Файл ҳажми {MAX_UPLOAD_SIZE_MB} MB дан ошмаслиги керак.")
    if not content:
        raise HTTPException(status_code=400, detail="Бўш файл қабул қилинмайди.")


@app.get("/", response_class=HTMLResponse)
async def home(request: Request) -> HTMLResponse:
    recent_items = list_evidence(limit=5)
    return templates.TemplateResponse("index.html", {"request": request, "recent_items": recent_items})


@app.post("/analyze", response_class=HTMLResponse)
async def analyze_file(request: Request, file: UploadFile = File(...)) -> HTMLResponse:
    content = await file.read()
    validate_upload(file, content)

    original_filename = safe_filename(file.filename or "uploaded.log")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    stored_filename = f"{timestamp}_{original_filename}"
    saved_path = UPLOAD_DIR / stored_filename
    saved_path.write_bytes(content)

    file_hash = calculate_sha256(saved_path)
    log_text = read_text_file(saved_path)
    risk_result = analyze_log_text(log_text)
    ai_analysis = generate_ai_analysis(
        log_text=log_text,
        risk_result=risk_result,
        file_hash=file_hash,
        filename=original_filename,
    )

    upload_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    record = {
        "filename": original_filename,
        "stored_filename": stored_filename,
        "file_hash": file_hash,
        "file_size": len(content),
        "file_type": Path(original_filename).suffix.lower(),
        "upload_time": upload_time,
        "risk_score": risk_result["risk_score"],
        "risk_level": risk_result["risk_level"],
        "indicators": risk_result["indicators"],
        "parsed_preview": make_preview(log_text),
        "ai_analysis": ai_analysis,
    }
    evidence_id = save_evidence(record)
    record["id"] = evidence_id

    return templates.TemplateResponse("result.html", {"request": request, "result": record})


@app.get("/history", response_class=HTMLResponse)
async def history(request: Request) -> HTMLResponse:
    items = list_evidence(limit=100)
    return templates.TemplateResponse("history.html", {"request": request, "items": items})


@app.get("/evidence/{evidence_id}", response_class=HTMLResponse)
async def evidence_detail(request: Request, evidence_id: int) -> HTMLResponse:
    evidence = get_evidence(evidence_id)
    if evidence is None:
        raise HTTPException(status_code=404, detail="Далил топилмади.")
    return templates.TemplateResponse("detail.html", {"request": request, "result": evidence})


@app.get("/report/{evidence_id}")
async def download_report(request: Request, evidence_id: int) -> Response:
    evidence = get_evidence(evidence_id)
    if evidence is None:
        raise HTTPException(status_code=404, detail="Далил топилмади.")

    html = templates.TemplateResponse("report.html", {"request": request, "result": evidence}).body.decode("utf-8")
    filename = f"forensic_report_{evidence_id}.html"
    return Response(
        content=html,
        media_type="text/html; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "CyberForensic AI Platform"}
