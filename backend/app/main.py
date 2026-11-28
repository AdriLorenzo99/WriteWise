import json, os, shutil, time, uuid
from fastapi import FastAPI, File, UploadFile, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from .dictionary import get_dictionary
from .analysis import analyze_text
from . import documents as D

VERSION = "1.0.0"
MAX_TEXT = 300_000
app = FastAPI(title="WriteWise API", version=VERSION)
app.add_middleware(CORSMiddleware, allow_origins=os.getenv("WW_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173,http://localhost:8000,http://127.0.0.1:8000").split(","),
                   allow_methods=["GET", "POST"], allow_headers=["*"], expose_headers=["Content-Disposition"])
REPORTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "reports.jsonl")

@app.on_event("startup")
def _load(): get_dictionary()

def fail(code, msg, status): return JSONResponse(status_code=status, content=dict(error=dict(code=code, message=msg)))
@app.exception_handler(D.DocError)
async def _doc(_, e): return fail(e.code, e.message, e.status)
@app.exception_handler(RequestValidationError)
async def _val(_, e): return fail("INVALID_INPUT", "Data yang dikirim tidak valid.", 422)
@app.exception_handler(Exception)
async def _any(_, e): return fail("SERVER_ERROR", "Terjadi kesalahan pada server. Silakan coba lagi.", 500)

class TextIn(BaseModel):
    text: str = Field(max_length=MAX_TEXT)
    previous_score: int | None = None
class ExportIn(BaseModel):
    text: str = Field(max_length=MAX_TEXT)
    format: str = Field(pattern="^(docx|pdf)$")
class ReportIn(BaseModel):
    original: str = Field(min_length=1, max_length=200)
    category: str = Field(max_length=100)
    rule_id: str = Field(default="", max_length=60)
    context: str = Field(default="", max_length=500)
    reason: str = Field(default="", max_length=500)

def _with_delta(res, prev):
    cur = res["scores"]["overall"]
    res["scores"]["previous"] = prev
    res["scores"]["delta"] = None if (prev is None or cur is None) else cur - prev
    return res

@app.get("/api/health")
def health():
    d = get_dictionary()
    return dict(status="ok", version=VERSION, dictionary=dict(loaded=True, words=len(d.words), nonstandard_pairs=len(d.nonstd)),
                converter=dict(libreoffice=bool(shutil.which("soffice") or shutil.which("libreoffice"))))

@app.post("/api/analyze")
async def analyze(file: UploadFile = File(...)):
    data = await file.read(D.MAX_BYTES + 1)
    meta, text = D.extract(file.filename, data)
    res = analyze_text(text); res["document"] = meta
    return res

@app.post("/api/recheck")
def recheck(body: TextIn):
    return _with_delta(analyze_text(body.text), body.previous_score)

@app.post("/api/export")
def export(body: ExportIn):
    if not body.text.strip(): return fail("EMPTY_TEXT", "Editor masih kosong.", 400)
    data = D.make_docx(body.text)
    if body.format == "pdf": data = D.docx_to_pdf(data)
    mime = "application/pdf" if body.format == "pdf" else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    return Response(data, media_type=mime, headers={"Content-Disposition": f'attachment; filename="writewise-tulisan.{body.format}"'})

@app.post("/api/convert")
async def convert(file: UploadFile = File(...)):
    data = await file.read(D.MAX_BYTES + 1)
    kind = D.detect_kind(file.filename, data)
    out = D.docx_to_pdf(data) if kind == "docx" else D.pdf_to_docx(data)
    ext = "pdf" if kind == "docx" else "docx"
    mime = "application/pdf" if ext == "pdf" else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    return Response(out, media_type=mime, headers={"Content-Disposition": f'attachment; filename="writewise-konversi.{ext}"'})

@app.post("/api/report")
def report(body: ReportIn):
    rid = "R-" + uuid.uuid4().hex[:8].upper()
    os.makedirs(os.path.dirname(REPORTS), exist_ok=True)
    with open(REPORTS, "a", encoding="utf-8") as f:
        f.write(json.dumps(dict(id=rid, time=time.strftime("%Y-%m-%dT%H:%M:%S"), **body.model_dump()), ensure_ascii=False) + "\n")
    return dict(id=rid, status="received")

FRONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "frontend", "dist")
if os.path.isdir(FRONT): app.mount("/", StaticFiles(directory=FRONT, html=True), name="frontend")
