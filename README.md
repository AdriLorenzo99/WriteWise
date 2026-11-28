# WriteWise – Pemeriksa Ejaan & Tanda Baca

**Write Better, Write Correctly.**

WriteWise adalah aplikasi web untuk memeriksa ejaan dan tanda baca pada tulisan akademik berbahasa Indonesia, seperti makalah, laporan, dan skripsi. Ejaan mengacu pada KBBI V.

## Apa yang bisa dilakukan?
- Menandai kata tidak baku, salah ketik, dan kesalahan tanda baca langsung di dalam teks.
- Memberi skor kebenaran tulisan (ejaan, tanda baca, dan keseluruhan), lengkap dengan perubahannya dari pemeriksaan sebelumnya.
- Menampilkan daftar kesalahan beserta penjelasan dan petunjuk perbaikannya.
- Membuka dokumen Word (`.docx`) atau PDF digital (maks. 10 MB).
- Mengunduh hasil tulisan sebagai Word atau PDF, serta mengonversi Word ↔ PDF.

> Saran yang diberikan hanya petunjuk. WriteWise tidak pernah mengubah tulisan Anda secara otomatis.

## Cara menjalankan

### Yang perlu dipasang dulu
- **Python 3.10 atau lebih baru:** https://www.python.org/downloads
- **Node.js (versi LTS):** https://nodejs.org
- **LibreOffice** (hanya untuk fitur unduh PDF dan konversi): https://www.libreoffice.org

### Langkah 1: Jalankan backend
Buka terminal (di VS Code: **Terminal → New Terminal**), lalu ketik satu per satu:

```
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --port 8000
```

Tunggu sampai muncul tulisan `Uvicorn running on http://127.0.0.1:8000`. Biarkan terminal ini tetap terbuka selama aplikasi dipakai.

### Langkah 2: Siapkan tampilan
Buka terminal **baru** (klik tombol **+** di panel terminal), lalu ketik:

```
cd frontend
npm install
npm run build
```

### Langkah 3: Buka aplikasi
Buka browser dan kunjungi:

**http://localhost:8000**

### Menjalankan lagi di lain waktu
Langkah 2 tidak perlu diulang. Cukup:

```
cd backend
.venv\Scripts\activate
python -m uvicorn app.main:app --port 8000
```

lalu buka http://localhost:8000.

## Cara memakai
1. **Tulis atau tempel** tulisan Anda di kotak editor. Atau klik **Unggah Berkas** untuk membuka dokumen `.docx`/`.pdf`. Mau mencoba dulu? Klik **Contoh Tulisan**.
2. Tekan **Cek Ulang** untuk memeriksa. Kata bergaris **merah bergelombang** adalah kesalahan ejaan, dan yang bergaris **oranye putus-putus** adalah kesalahan tanda baca.
3. Lihat daftar kesalahan di sisi kanan. Gunakan tab **Semua / Ejaan / Tanda Baca** untuk menyaring.
4. Klik **Lihat di teks** untuk melompat ke kata yang bermasalah, atau klik kata bermarka langsung di editor. Klik **Lihat koreksi** untuk melihat petunjuk perbaikannya.
5. **Ketik perbaikannya sendiri** di editor, lalu tekan **Cek Ulang** lagi. Skor akan ikut diperbarui.
6. Setelah selesai, klik **Unduh Word** atau **Simpan PDF**.

**Pintasan:** tekan **Alt + ↑ / ↓** untuk pindah antar-kesalahan.

## Masalah yang sering muncul

| Masalah | Solusi |
|---|---|
| Muncul `No module named uvicorn` | Aktifkan dulu lingkungan Python: jalankan `.venv\Scripts\activate` di folder `backend`. |
| Muncul `npm is not recognized` | Node.js belum terpasang. Pasang dari nodejs.org, lalu tutup dan buka ulang VS Code. |
| Muncul "Layanan pemeriksa tidak tersedia" | Backend belum jalan. Jalankan langkah 1 dan biarkan terminalnya terbuka. |
| Tampilan berantas atau tidak berubah | Refresh dengan **Ctrl + Shift + R**. |
| Tampilan jadi satu kolom panjang | Jendela terlalu sempit atau browser di-zoom. Tekan **Ctrl + 0**, atau lebarkan jendela. |
| Unduh PDF atau konversi gagal | LibreOffice belum terpasang. |

## Batasan yang perlu diketahui
- Nama orang di tengah kalimat, angka, alamat web, dan singkatan huruf kapital tidak ditandai.
- Istilah baru atau istilah khusus bidang tertentu mungkin tidak dikenali kamus.
- Kesalahan ketik yang kebetulan membentuk kata lain yang valid bisa terlewat.
- PDF hasil scan (berupa gambar) tidak didukung.
- Konversi Word ↔ PDF dapat mengubah tata letak tabel, kolom, dan gambar. Periksa hasilnya.
- Skor bukan penilaian resmi, hanya gambaran: token benar ÷ token dicek × 100%.

## Privasi
Berkas dikirim ke server hanya untuk diproses sementara dan dihapus setelah analisis. Isi tulisan Anda tidak disimpan.

## Lisensi data
Kamus bersumber dari dataset KBBI V milik Badan Bahasa Kemendikbudristek, untuk **penggunaan nonkomersial saja**.

---
*Proyek Kelompok 12.*