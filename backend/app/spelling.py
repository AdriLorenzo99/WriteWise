import re
from .dictionary import get_dictionary

WORD = re.compile(r"[A-Za-zÀ-ÿ]+(?:[-'’][A-Za-zÀ-ÿ]+)*")
URL = re.compile(r"https?://\S+|www\.\S+|\S+@\S+\.\S+")
CLITIC = re.compile(r"(?:nya|lah|kah|pun)$")
SENT_END = re.compile(r"[.!?]\s*[\"”)]*\s*$")

def _match_case(orig, sug):
    return sug[0].upper() + sug[1:] if orig[:1].isupper() and sug[:1].islower() else sug

def check_spelling(text, d=None):
    d = d or get_dictionary()
    urls = [(m.start(), m.end()) for m in URL.finditer(text)]
    errors, checked = [], 0
    for m in WORD.finditer(text):
        w, s, e = m.group(), m.start(), m.end()
        if any(a <= s < b for a, b in urls): continue
        if (s > 0 and text[s - 1].isdigit()) or (e < len(text) and text[e].isdigit()): continue
        if len(w) > 1 and w.isupper(): continue          # singkatan/akronim
        if len(w) < 3 or "'" in w or "’" in w: continue
        checked += 1
        lw = w.lower()
        # nama diri: huruf kapital di tengah kalimat tidak langsung dianggap salah
        before = text[:s].rstrip()
        mid_sentence = bool(before) and not SENT_END.search(before) and not before.endswith("\n")
        if w[0].isupper() and mid_sentence and lw not in d.nonstd: continue
        if lw in d.nonstd:
            sug = _match_case(w, d.nonstd[lw])
            errors.append(dict(type="spelling", rule_id="SPELL_NONSTANDARD", start=s, end=e, original=w,
                category="Ejaan tidak baku", message=f"Bentuk baku menurut KBBI adalah “{sug}”.", suggestion=sug, candidates=[sug]))
            continue
        if d.known(lw): continue
        if "-" in lw:
            parts = lw.split("-")
            if all(p in d.words or d.valid_by_stem(p) or not p for p in parts): continue
        base = CLITIC.sub("", lw)
        if base != lw and (base in d.words or d.valid_by_stem(base)): continue
        if d.valid_by_stem(lw): continue
        if w[0].isupper() and len(w) > 3 and not mid_sentence and d.stem(lw) == lw and False: continue
        cands = d.candidates(lw)
        errors.append(dict(type="spelling", rule_id="SPELL_UNKNOWN", start=s, end=e, original=w,
            category="Kata tidak ditemukan",
            message="Kata ini tidak ditemukan di kamus KBBI V. Jika ini nama diri atau istilah khusus, abaikan saja.",
            suggestion=("Mungkin maksud Anda: " + ", ".join(cands)) if cands else "", candidates=cands))
    return errors, checked
