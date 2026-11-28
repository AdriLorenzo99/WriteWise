export default function Header({ onUpload, onTheme }) {
  return (
    <header>
      <div className="brand">
        <div className="logo" aria-hidden="true"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/><path d="m9 14 2 2 4-4"/></svg></div>
        <div><b>WriteWise</b><small>Pemeriksa Ejaan &amp; Tanda Baca</small></div>
      </div>
      <div style={{ display: 'flex', gap: 8 }}>
        <button className="btn" onClick={onTheme} aria-label="Ganti tema terang atau gelap" title="Ganti tema">◐</button>
        <button className="btn" onClick={onUpload} aria-label="Unggah berkas Word atau PDF">
          <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m17 8-5-5-5 5"/><path d="M12 3v12"/></svg>Unggah Berkas
        </button>
      </div>
    </header>
  )
}
