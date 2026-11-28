let onOffline = () => {}
export const setOfflineHandler = (f) => { onOffline = f }
async function req(path, opt) {
  let r
  try { r = await fetch(path, opt) }
  catch { onOffline(true); throw new Error('Layanan pemeriksa tidak tersedia. Pastikan server backend berjalan.') }
  onOffline(false)
  if (!r.ok) {
    let m = 'Terjadi kesalahan. Silakan coba lagi.'
    try { m = (await r.json()).error.message } catch { /* pesan umum */ }
    throw new Error(m)
  }
  return r
}
export const health = () => req('/api/health').then((r) => r.json())
export const postJson = (p, body) => req(p, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
export const postFile = (p, file) => { const fd = new FormData(); fd.append('file', file); return req(p, { method: 'POST', body: fd }) }
export function download(blob, name) {
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name
  document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 2000)
}
