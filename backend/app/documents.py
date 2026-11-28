import io, os, subprocess, tempfile, uuid, shutil
import docx, fitz

class DocError(Exception):
    def __init__(self, code, message, status=422):
        self.code, self.message, self.status = code, message, status

MAX_BYTES = 10 * 1024 * 1024

def detect_kind(name, data):
    ext = (name or "").lower().rsplit(".", 1)[-1] if "." in (name or "") else ""
    if ext not in ("pdf", "docx"):
        raise DocError("UNSUPPORTED_FORMAT", "Format tidak didukung. Gunakan berkas .docx atau .pdf.", 415)
    if not data: raise DocError("EMPTY_FILE", "Berkas kosong.", 400)
    if len(data) > MAX_BYTES: raise DocError("FILE_TOO_LARGE", "Berkas terlalu besar. Batas ukuran 10 MB.", 413)
    if ext == "pdf" and not data.startswith(b"%PDF"): raise DocError("CORRUPT_FILE", "Berkas bukan PDF yang valid.", 422)
    if ext == "docx" and not data.startswith(b"PK"): raise DocError("CORRUPT_FILE", "Berkas bukan dokumen Word (.docx) yang valid.", 422)
    return ext

def extract(name, data):
    kind = detect_kind(name, data)
    if kind == "docx":
        try: d = docx.Document(io.BytesIO(data))
        except Exception: raise DocError("CORRUPT_FILE", "Dokumen Word rusak atau tidak dapat dibaca.")
        paras = [p.text for p in d.paragraphs]
        text = "\n".join(paras).strip("\n")
        if not text.strip(): raise DocError("NO_TEXT", "Tidak ada teks yang dapat dibaca dari dokumen ini.")
        return dict(filename=name, source_type="docx", page_count=None, paragraph_count=len(paras)), text
    try: pdf = fitz.open(stream=data, filetype="pdf")
    except Exception: raise DocError("CORRUPT_FILE", "PDF rusak atau tidak dapat dibaca.")
    pages = [pg.get_text("text").strip() for pg in pdf]
    if not "".join(pages).strip():
        raise DocError("SCANNED_PDF", "PDF ini tidak memiliki teks digital (kemungkinan hasil scan). OCR tidak termasuk cakupan WriteWise.")
    return dict(filename=name, source_type="pdf", page_count=len(pages)), "\n\n".join(pages)

def make_docx(text):
    d = docx.Document()
    for line in text.split("\n"): d.add_paragraph(line)
    b = io.BytesIO(); d.save(b); return b.getvalue()

def _soffice():
    exe = shutil.which("soffice") or shutil.which("libreoffice")
    if not exe: raise DocError("CONVERTER_UNAVAILABLE", "Konverter dokumen (LibreOffice) belum terpasang di server.", 503)
    return exe

def docx_to_pdf(data):
    exe = _soffice()
    with tempfile.TemporaryDirectory(prefix="ww_") as tmp:
        src = os.path.join(tmp, uuid.uuid4().hex + ".docx"); open(src, "wb").write(data)
        try:
            subprocess.run([exe, f"-env:UserInstallation=file://{tmp}/lo", "--headless", "--convert-to", "pdf", "--outdir", tmp, src],
                           check=True, capture_output=True, timeout=90)
            return open(src[:-5] + ".pdf", "rb").read()
        except Exception:
            raise DocError("CONVERSION_FAILED", "Konversi ke PDF gagal. Coba lagi atau gunakan berkas lain.", 500)

def pdf_to_docx(data):
    from pdf2docx import Converter
    with tempfile.TemporaryDirectory(prefix="ww_") as tmp:
        src, out = os.path.join(tmp, "in.pdf"), os.path.join(tmp, "out.docx")
        open(src, "wb").write(data)
        try:
            cv = Converter(src); cv.convert(out); cv.close()
            return open(out, "rb").read()
        except Exception:
            raise DocError("CONVERSION_FAILED", "Konversi PDF ke Word gagal. PDF mungkin berupa hasil scan atau rusak.", 500)
