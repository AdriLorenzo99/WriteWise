import io, docx, fitz
from fastapi.testclient import TestClient
from app.main import app
from app.analysis import analyze_text
from app.punctuation import check_punctuation
from app.documents import make_docx

c = TestClient(app)
def sp(t): return {e["original"]: e for e in analyze_text(t)["errors"] if e["type"] == "spelling"}
def rules(t): return {e["rule_id"] for e in check_punctuation(t)[0]}

def test_dictionary_size():
    h = c.get("/api/health").json()
    assert h["status"] == "ok" and h["dictionary"]["words"] > 60000
def test_baku_lolos(): assert not sp("Mahasiswa mengerjakan tugas penelitian dengan risiko kecil dan aktivitas teratur.")
def test_tidak_baku(): assert sp("Aktifitas dan analisa")["Aktifitas"]["suggestion"] == "Aktivitas" and sp("analisa")["analisa"]["suggestion"] == "analisis"
def test_berimbuhan(): assert not sp("Pengerjaan pembelajaran diperhatikan terlaksana berkepentingan.")
def test_nama_diri_dan_singkatan(): assert not sp("Kemarin Budi pergi ke Surabaya bersama NASA dan ITB.")
def test_tidak_dikenal_ada_posisi():
    e = sp("Ini kata xyzabc saja")["xyzabc"]; assert e["start"] == 9 and e["end"] == 15
def test_angka_url_dilewati(): assert not sp("Lihat https://contohxyz.co.id/qwertyuiop dan angka 123abc.")
def test_tanda_baca_salah():
    r = rules("Mahasiswa menulis , lalu pergi,pulang.. apalah artinya (ini")
    assert {"PUNCT_SPACE_BEFORE", "PUNCT_NO_SPACE_AFTER", "PUNCT_DOUBLE", "PUNCT_PAREN"} <= r
def test_tanda_baca_benar():
    assert not rules("Dr. Budi membeli 3,5 kg beras di toko. Harganya (murah) dan “bagus”.")
def test_kapital_dan_akhir(): assert {"PUNCT_CAPITAL", "PUNCT_NO_END"} <= rules("Hari ini cerah. besok mungkin hujan deras sekali")
def test_posisi_tepat():
    t = "Kami belajar , lalu pulang."; e = analyze_text(t)["errors"][0]; assert t[e["start"]:e["end"]] == e["original"]
def test_skor_kosong(): assert analyze_text("")["scores"]["overall"] is None
def test_recheck_delta():
    a = c.post("/api/recheck", json={"text": "Aktifitas belajar mahasiswa sangat penting untuk masa depan bangsa kita."}).json()
    b = c.post("/api/recheck", json={"text": "Aktivitas belajar mahasiswa sangat penting untuk masa depan bangsa kita.", "previous_score": a["scores"]["overall"]}).json()
    assert b["scores"]["delta"] > 0 and not b["errors"]
def test_analyze_docx():
    r = c.post("/api/analyze", files={"file": ("a.docx", make_docx("Aktifitas mahasiswa sangat penting untuk bangsa.\nParagraf kedua ada di sini."), "application/octet-stream")})
    j = r.json(); assert r.status_code == 200 and j["document"]["source_type"] == "docx" and j["errors"][0]["original"] == "Aktifitas"
def _pdf(text=None):
    d = fitz.open(); p = d.new_page()
    if text: p.insert_text((72, 72), text)
    return d.tobytes()
def test_analyze_pdf(): assert c.post("/api/analyze", files={"file": ("a.pdf", _pdf("Aktifitas mahasiswa sangat penting."), "application/pdf")}).json()["document"]["page_count"] == 1
def test_pdf_scan_ditolak(): r = c.post("/api/analyze", files={"file": ("s.pdf", _pdf(), "application/pdf")}); assert r.status_code == 422 and r.json()["error"]["code"] == "SCANNED_PDF"
def test_format_salah(): assert c.post("/api/analyze", files={"file": ("a.exe", b"MZ", "application/octet-stream")}).status_code == 415
def test_file_rusak(): assert c.post("/api/analyze", files={"file": ("a.docx", b"PKxxxx", "application/octet-stream")}).status_code == 422
def test_terlalu_besar(): assert c.post("/api/analyze", files={"file": ("a.pdf", b"%PDF" + b"0" * (10 * 1024 * 1024 + 5), "application/pdf")}).status_code == 413
def test_export_docx():
    r = c.post("/api/export", json={"text": "Halo dunia\nBaris dua", "format": "docx"}); assert r.status_code == 200
    assert [p.text for p in docx.Document(io.BytesIO(r.content)).paragraphs] == ["Halo dunia", "Baris dua"]
def test_export_pdf():
    r = c.post("/api/export", json={"text": "Halo dunia", "format": "pdf"}); assert r.content.startswith(b"%PDF") and "Halo dunia" in fitz.open(stream=r.content, filetype="pdf")[0].get_text()
def test_convert_docx_pdf(): assert c.post("/api/convert", files={"file": ("a.docx", make_docx("Isi dokumen"), "application/octet-stream")}).content.startswith(b"%PDF")
def test_convert_pdf_docx():
    r = c.post("/api/convert", files={"file": ("a.pdf", _pdf("Isi dokumen pdf"), "application/pdf")}); assert r.status_code == 200 and r.content.startswith(b"PK")
def test_report():
    r = c.post("/api/report", json={"original": "kata", "category": "Ejaan tidak baku"}); assert r.status_code == 200 and r.json()["id"].startswith("R-")
def test_report_invalid(): assert c.post("/api/report", json={"category": "x"}).status_code == 422
