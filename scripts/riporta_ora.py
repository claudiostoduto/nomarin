import subprocess, notion_blog as n
from pathlib import Path
ff = subprocess.run(["git","diff","--name-only","45ad333","origin/main","--","_posts"],check=True,capture_output=True,text=True).stdout.split()
ff += [str(f) for k in ("2023-10-24","2023-04-11","2023-10-16","2024-08-21-come-iniziare") for f in Path("_posts").glob(k+"*")]
gia = {n.testo(p,"File"): p for p in n.pagine()}
tag = {t["name"].casefold(): t["name"] for p in gia.values() for t in p["properties"]["Tag"]["multi_select"]}
for f in ff: n.riporta(gia[f], Path(f), tag)
