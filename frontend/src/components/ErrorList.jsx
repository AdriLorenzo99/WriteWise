import { useEffect, useRef } from 'react'

export default function ErrorList({
  errors,
  filter,
  active,
  stale,
  hasResult,
  shown,
  onSelect,
  onFix,
  onReport,
}) {
  const wrap = useRef(null)

  // Saat kesalahan dipilih (mis. klik kata di editor), gulir daftar ke item itu
  useEffect(() => {
    const w = wrap.current
    const el = w && w.querySelector('.item.on')
    if (!el) return
    const a = el.getBoundingClientRect()
    const b = w.getBoundingClientRect()
    if (a.top < b.top || a.bottom > b.bottom) {
      w.scrollTo({ top: w.scrollTop + a.top - b.top - 12, behavior: 'smooth' })
    }
  }, [active])

  const items = errors.filter((e) => filter === 'all' || e.type === filter)

  let body
  if (!hasResult) {
    body = (
      <div className="empty">
        Belum ada dokumen yang diperiksa. Unggah berkas atau gunakan contoh tulisan.
      </div>
    )
  } else if (!errors.length) {
    body = (
      <div className="empty">
        {filter === 'all'
          ? 'Tidak ada kesalahan yang terdeteksi. Hasil tetap perlu Anda periksa kembali.'
          : 'Tidak ada kesalahan pada kategori ini.'}
      </div>
    )
  } else if (!items.length) {
    body = <div className="empty">Tidak ada kesalahan pada kategori ini.</div>
  } else {
    body = items.map((e) => {
      const pn = e.type === 'punctuation'
      const n = errors.indexOf(e) + 1
      return (
        <div
          key={e.id}
          role="listitem"
          className={'item' + (e.id === active ? ' on' : '') + (stale ? ' old' : '')}
        >
          <div className="top">
            <span className={'n' + (pn ? ' pn' : '')} aria-hidden="true">
              {n}
            </span>
            <span className={'cat' + (pn ? ' pn' : '')}>
              {pn ? 'Tanda baca' : 'Ejaan'} · {e.category}
            </span>
          </div>
          <div className="w">{e.original.trim() || '(spasi)'}</div>
          <p>{e.message}</p>
          {shown[e.id] && e.suggestion && (
            <div className="fix">
              Petunjuk: <b>{e.suggestion}</b>
            </div>
          )}
          <button className="lk" onClick={() => onSelect(e.id)}>
            Lihat di teks
          </button>
          <button className="lk" onClick={() => onFix(e.id)}>
            Lihat koreksi
          </button>
          <button className="lk" onClick={() => onReport(e)}>
            Laporkan
          </button>
        </div>
      )
    })
  }

  return (
    <div className="list-wrap" ref={wrap}>
      <div className="list" role="list">
        {body}
      </div>
    </div>
  )
}