const TABS = [['all', 'Semua'], ['spelling', 'Ejaan'], ['punctuation', 'Tanda Baca']]
export default function ErrorTabs({ errors, filter, onFilter }) {
  const n = (t) => errors.filter((e) => t === 'all' || e.type === t).length
  return (
    <div className="tabs" role="tablist" aria-label="Filter kesalahan">
      {TABS.map(([k, label]) => <button key={k} className="tab" role="tab" aria-selected={filter === k} onClick={() => onFilter(k)}>{label} ({n(k)})</button>)}
    </div>
  )
}
