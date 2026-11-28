function deltaText(s, has) {
  if (!has) return ['Belum ada pemeriksaan. Gunakan contoh tulisan atau tekan Cek Ulang.', '']
  if (!s || s.overall == null) return ['Tidak ada teks yang dapat diperiksa.', '']
  if (s.delta == null) return ['Pemeriksaan selesai. Skor dihitung dari teks saat ini.', '']
  if (s.delta > 0) return [`Naik ${s.delta} poin dari pemeriksaan sebelumnya (${s.previous}%)`, 'up']
  if (s.delta < 0) return [`Turun ${-s.delta} poin dari pemeriksaan sebelumnya (${s.previous}%)`, '']
  return ['Skor belum berubah', '']
}
const P = (v) => (v == null ? '—' : v + '%')
export default function ScoreCard({ scores, hasResult, busy }) {
  const s = hasResult ? scores : null
  const [msg, cls] = busy ? ['Memeriksa ejaan dan tanda baca…', ''] : deltaText(s, hasResult)
  return (
    <div className="card">
      <h2>Skor Kebenaran Tulisan</h2>
      <div className="sc">
        <div className="ring" style={{ '--p': s?.overall || 0 }}><div aria-live="polite">{P(s?.overall)}</div></div>
        <div className="rows">
          <div><div className="l"><span>Kebenaran Ejaan</span><span>{P(s?.spelling)}</span></div><div className="trk"><i style={{ width: (s?.spelling || 0) + '%' }} /></div></div>
          <div><div className="l"><span>Ketepatan Tanda Baca</span><span>{P(s?.punctuation)}</span></div><div className="trk"><i style={{ width: (s?.punctuation || 0) + '%' }} /></div></div>
        </div>
      </div>
      <div className={'delta ' + cls} aria-live="polite">{msg}</div>
    </div>
  )
}
