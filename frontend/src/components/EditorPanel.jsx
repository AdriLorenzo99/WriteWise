import { useEffect, useRef } from 'react'
import { EditorContent, useEditor } from '@tiptap/react'
import Document from '@tiptap/extension-document'
import Paragraph from '@tiptap/extension-paragraph'
import Text from '@tiptap/extension-text'
import History from '@tiptap/extension-history'
import Placeholder from '@tiptap/extension-placeholder'
import { ErrorMarks, marksKey, getText } from '../editor/errorMarks'
import ErrorDetail from './ErrorDetail'

export default function EditorPanel({ onReady, onChange, onPick, errors, active, showMarks, scrollTick, detail, shown, onFix, onReport, onClose, count }) {
  const pick = useRef(onPick); pick.current = onPick
  const editor = useEditor({
    extensions: [Document, Paragraph, Text, History, Placeholder.configure({ placeholder: 'Tulis atau tempel tulisan Anda di sini, atau gunakan Contoh Tulisan / Unggah Berkas.' }),
      ErrorMarks.configure({ onPick: (id) => pick.current(id) })],
    editorProps: { attributes: { 'aria-label': 'Editor tulisan akademik', role: 'textbox', 'aria-multiline': 'true', spellcheck: 'false' } },
    onUpdate: ({ editor }) => onChange(getText(editor.state.doc)),
  })
  useEffect(() => { if (editor) onReady(editor) }, [editor])
  useEffect(() => {
    if (!editor) return
    editor.view.dispatch(editor.state.tr.setMeta(marksKey, { errs: errors, active, show: showMarks }).setMeta('addToHistory', false))
  }, [editor, errors, active, showMarks])
  useEffect(() => {
    if (!editor || !scrollTick) return
    const el = editor.view.dom.querySelector('.mk-on'); if (el) el.scrollIntoView({ block: 'center', behavior: 'smooth' })
  }, [scrollTick])
  return (
    <>
      <div className="sheet"><EditorContent editor={editor} /></div>
      <div className="meta">
        <span>{count.chars.toLocaleString('id-ID')} karakter · {count.words.toLocaleString('id-ID')} kata</span>
        <span className="leg"><span><i className="sw" />Ejaan</span><span><i className="sw p" />Tanda baca</span></span>
      </div>
      {detail && <ErrorDetail error={detail} shown={shown[detail.id]} onFix={onFix} onReport={onReport} onClose={onClose} />}
    </>
  )
}
