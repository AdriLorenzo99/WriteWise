"""Bangun data kamus dari dataset kbbi-dataset-kbbi-v (JSON). Dapat dijalankan ulang.
Pemakaian: python scripts/build_dictionary.py PATH/KE/kbbi-dataset-kbbi-v/json"""
import json, re, sys, glob, os
src = sys.argv[1] if len(sys.argv) > 1 else "ds/json"
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
W = re.compile(r"^[a-zà-ÿ]+(?:-[a-zà-ÿ]+)*$")
def clean(s):
    s = re.sub(r"\s*\(\d+\)\s*$", "", s or "").replace(".", "").strip().lower()
    return s if W.match(s) else None
kamus, explicit, redirects, entries = set(), {}, {}, 0
files = sorted(glob.glob(os.path.join(src, "kbbi_v_part*.json")))
for f in files:
    for key, v in json.load(open(f, encoding="utf-8")).items():
        entries += 1
        base = clean(key)
        for e in (v.get("data") or {}).get("entri", []):
            if base:
                for tb in e.get("bentuk_tidak_baku") or []:  # pasangan eksplisit dari KBBI: dapat dipertanggungjawabkan
                    t = clean(tb)
                    if t and t != base: explicit.setdefault(t, base)
            subs = [m for mk in e.get("makna") or [] for m in mk.get("submakna") or []]
            if base and len(subs) == 1 and subs[0].strip().startswith("\u2192"):
                redirects[base] = clean(subs[0].strip().lstrip("\u2192").strip().split(",")[0].split(";")[0])
            forms = [base, clean(e.get("nama"))] + [clean(x) for x in (e.get("varian") or []) + (e.get("kata_turunan") or [])]
            kamus.update(x for x in forms if x)
# Entri rujukan "→" yang juga tercantum eksplisit sebagai bentuk tidak baku dihitung tidak baku.
# Rujukan lain (mis. "tugas → tukas") hanya referensi silang, bukan tanda tidak baku, sehingga tetap dianggap kata sah.
pairs = {k: v for k, v in explicit.items() if redirects.get(k) == v or k not in kamus}  # entri mandiri (mis. 'tugas') tidak dianggap tidak baku
kamus -= set(pairs)
pairs = {k: v for k, v in pairs.items() if v in kamus}
open(os.path.join(out, "kamus_kbbi.txt"), "w", encoding="utf-8").write("\n".join(sorted(kamus)))
json.dump(dict(sorted(pairs.items())), open(os.path.join(out, "kata_tidak_baku.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(f"entri sumber: {entries}, kata kamus: {len(kamus)}, pasangan tidak baku: {len(pairs)}")
