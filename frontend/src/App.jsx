import { useEffect, useRef, useState } from 'react'
import Header from './components/Header'
import EditorPanel from './components/EditorPanel'
import ScoreCard from './components/ScoreCard'
import ErrorTabs from './components/ErrorTabs'
import ErrorList from './components/ErrorList'
import { download, health, postFile, postJson, setOfflineHandler } from './services/api'
import { getText, textToHtml } from './editor/errorMarks'

const SAMPLE =
  'Aktifitas belajar mahasiswa di perpustakaan sangat penting untuk meningkatkan prestasi , terutama pada saat ujian. apalah artinya kuliah tanpa analisa yang baik. Setiap mahasiswa harus mengerjakan tugas dengan resiko yang sudah dipertimbangkan,karena hasilnya akan mempengaruhi nilai akhir.\n\nSelain itu, sistim penilaian di kampus kami menggunakan kwalitas tulisan sebagai acuan (lihat pedoman akademik. Dosen akan merubah nilai jika ditemukan kesalahan.. Hal ini diterapkan agar mahasiswa lebih berhati-hati dalam menulis'

const count = (t) => ({
  chars: t.length,
  words: t.trim() ? t.trim().split(/\s+/).length : 0,
})

export default function App() {
  const ed = useRef(null)
  const fileRef = useRef(null)
  const convRef = useRef(null)
  const toastT = useRef(null)

  const [errors, setErrors] = useState([])
  const [scores, setScores] = useState(null)
  const [hasResult, setHas] = useState(false)
  const [stale, setStale] = useState(false)
  const [active, setActive] = useState(null)
  const [filter, setFilter] = useState('all')
  const [shown, setShown] = useState({})
  const [busy, setBusy] = useState(false)
  const [offline, setOffline] = useState(false)
  const [toast, setToast] = useState('')
  const [tick, setTick] = useState(0)
  const [cnt, setCnt] = useState({ chars: 0, words: 0 })
  const [lastText, setLastText] = useState('')

  const flash = (m) => {
    setToast(m)
    clearTimeout(toastT.current)
    toastT.current = setTimeout(() => setToast(''), 4500)
  }

  useEffect(() => {
    setOfflineHandler(setOffline)
    health().catch(() => {})
  }, [])

  const apply = (r, text) => {
    setErrors(r.errors)
    setScores(r.scores)
    setHas(true)
    setStale(false)
    setActive(null)
    setShown({})
    setLastText(text)
  }

  async function check(fresh, label) {
    if (!ed.current) return
    const text = getText(ed.current.state.doc)
    setBusy(true)
    try {
      const r = await (
        await postJson('/api/recheck', {
          text,
          previous_score: fresh ? null : hasResult ? scores?.overall ?? null : null,
        })
      ).json()
      apply(r, text)
      if (label) flash(label)
    } catch (e) {
      flash(e.message)
    } finally {
      setBusy(false)
    }
  }

  const setText = (t) => {
    ed.current.commands.setContent(textToHtml(t))
    setCnt(count(t))
  }

  const sample = () => {
    setText(SAMPLE)
    check(true)
  }

  async function onFile(e) {
    const f = e.target.files[0]
    e.target.value = ''
    if (!f) return
    setBusy(true)
    try {
      const r = await (await postFile('/api/analyze', f)).json()
      setText(r.text)
      apply(r, r.text)
      flash('Dokumen dimuat: ' + f.name)
    } catch (err) {
      flash(err.message)
    } finally {
      setBusy(false)
    }
  }

  async function onConvert(e) {
    const f = e.target.files[0]
    e.target.value = ''
    if (!f) return
    flash('Mengonversi dokumen…')
    try {
      const r = await postFile('/api/convert', f)
      const toDocx = f.name.toLowerCase().endsWith('.pdf')
      download(await r.blob(), f.name.replace(/\.[^.]+$/, '') + (toDocx ? '.docx' : '.pdf'))
      flash('Konversi selesai. Tata letak tabel, kolom, dan gambar dapat berubah; periksa hasilnya.')
    } catch (err) {
      flash(err.message)
    }
  }

  async function exportAs(format) {
    const text = getText(ed.current.state.doc)
    if (!text.trim()) return flash('Editor masih kosong.')
    flash('Membuat berkas…')
    try {
      download(
        await (await postJson('/api/export', { text, format })).blob(),
        'writewise-tulisan.' + format,
      )
      flash('Berkas diunduh dari isi editor saat ini.')
    } catch (err) {
      flash(err.message)
    }
  }

  async function report(er) {
    try {
      const r = await (
        await postJson('/api/report', {
          original: er.original.trim() || ' ',
          category: er.category,
          rule_id: er.rule_id || '',
          context: lastText.slice(Math.max(0, er.start - 40), er.end + 40),
        })
      ).json()
      flash('Laporan diterima. ID laporan: ' + r.id)
    } catch (err) {
      flash(err.message)
    }
  }

  const select = (id) => {
    setActive(id)
    setTick((t) => t + 1)
  }

  const theme = () => {
    const r = document.documentElement
    const d = r.dataset.theme
      ? r.dataset.theme === 'dark'
      : matchMedia('(prefers-color-scheme:dark)').matches
    r.dataset.theme = d ? 'light' : 'dark'
  }

  // Alt + ↑/↓ untuk pindah antar-kesalahan
  useEffect(() => {
    const h = (e) => {
      if (!(e.altKey && (e.key === 'ArrowDown' || e.key === 'ArrowUp')) || !errors.length || stale) return
      e.preventDefault()
      const i = errors.findIndex((x) => x.id === active)
      const n = e.key === 'ArrowDown' ? (i + 1) % errors.length : i <= 0 ? errors.length - 1 : i - 1
      select(errors[n].id)
    }
    document.addEventListener('keydown', h)
    return () => document.removeEventListener('keydown', h)
  })

  const detail = !stale && hasResult ? errors.find((e) => e.id === active) : null

  const showFix = (id) => {
    setShown((s) => ({ ...s, [id]: true }))
    setActive(id)
  }

  return (
    <>
      <Header onUpload={() => fileRef.current.click()} onTheme={theme} />
      <input ref={fileRef} type="file" accept=".docx,.pdf" hidden onChange={onFile} />
      <input ref={convRef} type="file" accept=".docx,.pdf" hidden onChange={onConvert} />

      <main>
        <section className="col" aria-label="Editor tulisan">
          <div className="bar">
            <div className="hint">
              <h1>Write Better, Write Correctly.</h1>
              <p>
                Periksa ejaan dan tanda baca tulisan akademik dengan lebih cermat. Ketik perbaikan
                sendiri, lalu tekan <span className="tag">Cek Ulang</span>. Dokumen:{' '}
                <span className="tag">.docx</span> atau <span className="tag">.pdf</span> digital
                (maks. 10 MB). Alt + ↑/↓ untuk pindah antar-kesalahan.
              </p>
            </div>
            <div className="acts">
              <button
                className="btn pri"
                disabled={busy}
                onClick={() => check(false, 'Pemeriksaan selesai.')}
              >
                {busy ? 'Memeriksa…' : 'Cek Ulang'}
              </button>
              <button className="btn" onClick={() => exportAs('docx')}>
                Unduh Word
              </button>
              <button className="btn" onClick={() => exportAs('pdf')}>
                Simpan PDF
              </button>
              <button className="btn" onClick={sample}>
                Contoh Tulisan
              </button>
              <button
                className="btn"
                onClick={() => convRef.current.click()}
                title="Konversi Word ke PDF atau PDF ke Word"
              >
                Konversi
              </button>
            </div>
          </div>

          {offline && (
            <div className="stale on" role="alert">
              Layanan pemeriksa tidak tersedia. Pastikan server backend berjalan, lalu coba lagi.
            </div>
          )}
          {stale && hasResult && (
            <div className="stale on" role="status">
              Teks sudah diubah. Hasil di bawah belum mutakhir, tekan Cek Ulang untuk memperbarui.
            </div>
          )}

          <EditorPanel
            onReady={(e) => {
              ed.current = e
            }}
            onChange={(t) => {
              setCnt(count(t))
              if (hasResult) setStale(true)
            }}
            onPick={select}
            errors={errors}
            active={active}
            showMarks={hasResult && !stale}
            scrollTick={tick}
            detail={detail}
            shown={shown}
            onFix={showFix}
            onReport={report}
            onClose={() => setActive(null)}
            count={cnt}
          />
        </section>

        <aside className="side" aria-label="Hasil pemeriksaan">
          <ScoreCard scores={scores} hasResult={hasResult} busy={busy} />
          <ErrorTabs errors={errors} filter={filter} onFilter={setFilter} />
          <ErrorList
            errors={errors}
            filter={filter}
            active={active}
            stale={stale}
            hasResult={hasResult}
            shown={shown}
            onSelect={select}
            onFix={showFix}
            onReport={report}
          />

          <details className="card note">
            <summary>Privasi &amp; keterbatasan</summary>
            <b>Privasi.</b> Berkas dikirim ke server hanya untuk diproses sementara dan dihapus
            setelah analisis; isi tulisan tidak disimpan.
            <br />
            <b>Keterbatasan.</b>
            <ul>
              <li>
                Ejaan mengikuti dataset KBBI V dan daftar tambahan proyek; istilah baru, nama diri,
                dan istilah bidang bisa tidak dikenal.
              </li>
              <li>
                PDF hasil scan tidak didukung (OCR di luar cakupan). Konversi dapat mengubah tabel,
                kolom, dan gambar.
              </li>
              <li>
                Aturan tanda baca terbatas pada pola yang dirumuskan; salah ketik yang membentuk
                kata valid bisa terlewat.
              </li>
              <li>
                Saran hanya petunjuk, tidak mengganti teks otomatis. Skor = token benar ÷ token dicek
                × 100%. Bukan penilaian resmi.
              </li>
            </ul>
          </details>
        </aside>
      </main>

      <div className={'toast' + (toast ? ' on' : '')} role="status">
        {toast}
      </div>
    </>
  )
}