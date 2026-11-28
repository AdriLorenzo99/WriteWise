import re

ABBR = {"dr","prof","dll","dsb","dst","yg","mis","hlm","no","dkk","tgl","sdr","ir","jl","tsb","dsbnya","spt","drs","hj","kg","dng","mr","sdri"}
URLR = re.compile(r"https?://\S+|www\.\S+|\S+@\S+\.\S+")

def _err(rule, start, end, text, cat, msg, sug=""):
    return dict(type="punctuation", rule_id=rule, start=start, end=end, original=text[start:end] or " ", category=cat, message=msg, suggestion=sug)

def check_punctuation(text):
    urls = [(m.start(), m.end()) for m in URLR.finditer(text)]
    iu = lambda i: any(a <= i < b for a, b in urls)
    errs, units, off = [], 0, 0
    for line in text.split("\n"):
        if line.strip():
            nw = len(re.findall(r"[A-Za-zÀ-ÿ]+", line))
            for a in re.finditer(r"(^\s*)|([.!?]+[\"”)]*\s+)", line):
                if a.group(2):
                    prev = re.search(r"([A-Za-z]+)$", line[:a.start()])
                    if prev and prev.group(1).lower() in ABBR: continue
                st = a.end(); rest = line[st:]
                if a.group(2) and re.match(r"\d", rest): continue
                c = re.match(r"[\"“(]*([A-Za-zÀ-ÿ])([A-Za-zÀ-ÿ]*)", rest)
                if c and nw >= 3:
                    units += 1
                    s0 = off + st + rest.index(c.group(1))
                    if c.group(1).islower() and not iu(s0):
                        word = c.group(1) + c.group(2)
                        errs.append(_err("PUNCT_CAPITAL", s0, s0 + len(word), text, "Huruf kapital", "Kalimat sebaiknya diawali huruf kapital.", word[0].upper() + word[1:]))
            if nw >= 5:
                units += 1
                tr = line.rstrip()
                if not re.search(r"[.!?:;\"”)’']$", tr) and not re.search(r"(https?://|www\.)\S*$", tr):
                    lw = re.search(r"\S+$", tr).group()
                    s0 = off + len(tr) - len(lw)
                    errs.append(_err("PUNCT_NO_END", s0, s0 + len(lw), text, "Akhir kalimat", "Kalimat belum diakhiri tanda baca.", lw + "."))
        off += len(line) + 1
    for m in re.finditer(r"[ \t]+(?=[,.;:])", text):
        if iu(m.start()) or m.start() == 0 or text[m.start() - 1] == "\n": continue
        errs.append(_err("PUNCT_SPACE_BEFORE", m.start(), m.end() + 1, text, "Spasi sebelum tanda baca", f"Tidak perlu spasi sebelum “{text[m.end()]}”.", "Hapus spasi sebelum tanda baca."))
    for m in re.finditer(r"[,;:](?=[A-Za-zÀ-ÿ])", text):
        if iu(m.start()): continue
        if m.group() == ":" and (re.match(r"\d", text[m.start() - 1:m.start()]) or text[m.start() - 4:m.start()].lower() in ("http", "ps")): continue
        errs.append(_err("PUNCT_NO_SPACE_AFTER", m.start(), m.end(), text, "Spasi setelah tanda baca", f"Tambahkan spasi setelah “{m.group()}”.", m.group() + " "))
    for m in re.finditer(r",{2,}|;{2,}|!{2,}|\?{2,}|(?<![.])\.\.(?![.])", text):
        if iu(m.start()): continue
        errs.append(_err("PUNCT_DOUBLE", m.start(), m.end(), text, "Tanda baca ganda", "Tanda baca muncul berulang.", m.group()[0]))
    stack, q = [], []
    for i, c in enumerate(text):
        if c == "(": stack.append(i)
        elif c == ")":
            if stack: stack.pop()
            else: errs.append(_err("PUNCT_PAREN", i, i + 1, text, "Kurung tidak berpasangan", "Kurung tutup tidak memiliki kurung buka."))
        elif c == "“": q.append(i)
        elif c == "”":
            if q: q.pop()
            else: errs.append(_err("PUNCT_QUOTE", i, i + 1, text, "Tanda petik tidak berpasangan", "Tanda petik tutup tidak memiliki pembuka."))
    for i in stack: errs.append(_err("PUNCT_PAREN", i, i + 1, text, "Kurung tidak berpasangan", "Kurung buka belum ditutup.", ")"))
    for i in q: errs.append(_err("PUNCT_QUOTE", i, i + 1, text, "Tanda petik tidak berpasangan", "Tanda petik buka belum ditutup.", "”"))
    sd = [m.start() for m in re.finditer('"', text)]
    if len(sd) % 2: errs.append(_err("PUNCT_QUOTE", sd[-1], sd[-1] + 1, text, "Tanda petik tidak berpasangan", "Jumlah tanda petik ganjil."))
    units += len(re.findall(r"[,;:]", text)) + len(re.findall(r"[(“]", text)) + len(sd) // 2
    return errs, units
