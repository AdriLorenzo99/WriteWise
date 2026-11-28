import { Extension } from '@tiptap/core'
import { Plugin, PluginKey } from '@tiptap/pm/state'
import { Decoration, DecorationSet } from '@tiptap/pm/view'

export const marksKey = new PluginKey('errorMarks')

// Peta indeks karakter backend (paragraf dipisah "\n") <-> posisi ProseMirror.
export function blockMap(doc) {
  const b = []; let o = 0
  doc.forEach((n, pos) => { b.push({ pos, o, len: n.textContent.length }); o += n.textContent.length + 1 })
  return b
}
export function toPos(b, off) {
  for (let i = b.length - 1; i >= 0; i--) if (off >= b[i].o) return b[i].pos + 1 + Math.min(off - b[i].o, b[i].len)
  return 1
}
export function getText(doc) { const a = []; doc.forEach((n) => a.push(n.textContent)); return a.join('\n') }
const esc = (s) => s.replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]))
export const textToHtml = (t) => t.split('\n').map((l) => `<p>${esc(l)}</p>`).join('')

export const ErrorMarks = Extension.create({
  name: 'errorMarks',
  addOptions() { return { onPick: () => {} } },
  addProseMirrorPlugins() {
    const onPick = this.options.onPick
    return [new Plugin({
      key: marksKey,
      state: { init: () => ({ errs: [], active: null, show: false }), apply: (tr, v) => { const m = tr.getMeta(marksKey); return m ? { ...v, ...m } : v } },
      props: {
        decorations(state) {
          const v = marksKey.getState(state)
          if (!v.show) return DecorationSet.empty
          const b = blockMap(state.doc)
          const ds = []
          v.errs.forEach((e) => {
            const from = toPos(b, e.start), to = toPos(b, Math.max(e.start, e.end - 1)) + 1
            if (to > from) ds.push(Decoration.inline(from, to, { class: (e.type === 'spelling' ? 'mk-sp' : 'mk-pn') + (e.id === v.active ? ' mk-on' : ''), 'data-eid': e.id }))
          })
          return DecorationSet.create(state.doc, ds)
        },
        handleDOMEvents: { click: (_v, ev) => { const el = ev.target.closest?.('[data-eid]'); if (el) onPick(el.dataset.eid); return false } },
      },
    })]
  },
})
