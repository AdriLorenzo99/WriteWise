"""Pemuat kamus: dimuat sekali ke memori saat server mulai."""
import json, os, re
from functools import lru_cache
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from rapidfuzz import process, fuzz

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")

class Dictionary:
    def __init__(self, data_dir=DATA):
        rd = lambda n: open(os.path.join(data_dir, n), encoding="utf-8").read()
        self.words = set(rd("kamus_kbbi.txt").split())
        self.extra = {l.strip().lower() for l in rd("kamus_tambahan.txt").splitlines() if l.strip() and not l.startswith("#")}
        self.nonstd = json.loads(rd("kata_tidak_baku.json"))
        extra_path = os.path.join(data_dir, "tidak_baku_tambahan.json")
        if os.path.exists(extra_path):
            self.nonstd.update(json.loads(open(extra_path, encoding="utf-8").read()))
        self.words |= self.extra
        ex_path = os.path.join(data_dir, "kata_baku_pengecualian.txt")
        if os.path.exists(ex_path):
            for l in open(ex_path, encoding="utf-8").read().splitlines():
                l = l.strip().lower()
                if l and not l.startswith("#"):
                    self.nonstd.pop(l, None); self.words.add(l)
        self._by_len = {}
        for w in self.words:
            self._by_len.setdefault(len(w), []).append(w)
        self._stemmer = StemmerFactory().create_stemmer()
        self.stem = lru_cache(maxsize=50000)(lambda w: self._stemmer.stem(w))

    def known(self, w):
        return w in self.words

    def valid_by_stem(self, w):
        s = self.stem(w)
        return s != w and s in self.words

    def candidates(self, w, n=3):
        pool = [x for l in range(len(w) - 2, len(w) + 3) for x in self._by_len.get(l, []) if x[:1] == w[:1] or x[-2:] == w[-2:]]
        res = process.extract(w, pool, scorer=fuzz.ratio, limit=n, score_cutoff=78)
        return [r[0] for r in res]

_d = None
def get_dictionary():
    global _d
    if _d is None:
        _d = Dictionary()
    return _d
