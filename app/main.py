from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from app.models import Deal, Results
from app.engine import analyze_deal
from app.email_intake import EmailInput, EmailPreview, parse_synthetic_email
app = FastAPI(
    title="OVO Resolve",
    version="1.0.0"
)
WEB_DIR = Path(__file__).resolve().parents[1] / "web"
@app.get("/api/health")
def health():
    return {"status": "running"}
@app.post("/api/analyze", response_model=Results)
def analyze(deal: Deal):
    return analyze_deal(deal)
@app.post("/api/import-email", response_model=EmailPreview)
def import_email(data: EmailInput):
    try:
        return parse_synthetic_email(data.raw_email)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
@app.get("/")
def home():
    return FileResponse(WEB_DIR / "index.html")
app.mount(
    "/static",
    StaticFiles(directory=WEB_DIR),
    name="static"
)