"""Skor = token benar / token dicek x 100%.
Ejaan: token = kata yang diperiksa. Tanda baca: unit = awal kalimat + akhir baris + koma/titik dua/titik koma + pasangan kurung/petik.
Skor keseluruhan = (token benar ejaan + unit benar tanda baca) / (token ejaan + unit tanda baca). Kosong -> None."""
def _pct(correct, total):
    return None if total <= 0 else round(max(0, correct) / total * 100)

def compute_scores(words, units, sp_err, pn_err):
    sp_ok, pn_ok = max(0, words - sp_err), max(0, units - pn_err)
    return dict(overall=_pct(sp_ok + pn_ok, words + units), spelling=_pct(sp_ok, words), punctuation=_pct(pn_ok, units))
