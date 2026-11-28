import hashlib
from .spelling import check_spelling
from .punctuation import check_punctuation
from .scoring import compute_scores

def analyze_text(text):
    sp, words = check_spelling(text)
    pn, units = check_punctuation(text)
    errs = sorted(sp + pn, key=lambda e: (e["start"], e["end"]))
    out, last = [], -1
    for e in errs:
        if e["start"] >= last:
            e["id"] = "e-" + hashlib.sha1(f'{e["rule_id"]}:{e["start"]}:{e["original"]}'.encode()).hexdigest()[:8]
            out.append(e); last = e["end"]
    ns = sum(e["type"] == "spelling" for e in out); npn = len(out) - ns
    return dict(text=text, statistics=dict(word_count=words, punctuation_units=units, spelling_errors=ns, punctuation_errors=npn, total_errors=len(out)),
                scores=compute_scores(words, units, ns, npn), errors=out)
