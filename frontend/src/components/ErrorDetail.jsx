export default function ErrorDetail({ error, shown, onFix, onReport, onClose }) {
  if (!error) return null
  const sp = error.type === 'spelling'
  return (
    <div className="detail on" role="region" aria-label="Detail kesalahan">
      <b style={{ color: sp ? 'var(--rose7)' : 'var(--amb)' }}>{sp ? 'Ejaan' : 'Tanda baca'} · {error.category}</b>
      <div className="w">{error.original.trim() || '(spasi)'}</div>
      <div>{error.message}</div>
      {shown && error.suggestion && <div className="fix">Petunjuk: <b>{error.suggestion}</b>. Ketik perbaikannya sendiri di editor.</div>}
      <div style={{ marginTop: 6 }}>
        <button className="lk" onClick={() => onFix(error.id)}>Lihat koreksi</button>
        <button className="lk" onClick={() => onReport(error)}>Laporkan</button>
        <button className="lk" onClick={onClose}>Tutup</button>
      </div>
    </div>
  )
}
