import notion_blog as n
from pathlib import Path
import time, difflib
ok = ko = 0
pp = [p for p in n.pagine() if n.testo(p, "File")]
print("pagine con file", len(pp), "file distinti", len({n.testo(p, "File") for p in pp}))
from concurrent.futures import ThreadPoolExecutor
mds = list(ThreadPoolExecutor(4).map(lambda p: n.notion("GET", f"pages/{p['id']}/markdown?markdown_version=v2"), pp))
for p, r in zip(pp, mds):
    f = Path(n.testo(p, "File"))
    vecchio = n.dividi(f.read_text(encoding="utf-8"))[1]
    try:
        a = n.confrontabile(n.verso_sito(n.verso_notion(vecchio), str))
        b = n.confrontabile(n.verso_sito(r["markdown"], str))
    except n.DaCorreggere as e:
        ko += 1; print("ERR", f, e); continue
    if a == b and not r.get("truncated"):
        ok += 1
    else:
        ko += 1
        s = difflib.SequenceMatcher(None, a, b, autojunk=False)
        d = [(a[max(0,i-15):j+15][:90], b[max(0,k-15):l+15][:90]) for t, i, j, k, l in s.get_opcodes() if t != "equal"]
        print("DIFF", f.name, len(d), d[:3])
print("uguali", ok, "diversi", ko)
