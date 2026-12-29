#!/usr/bin/env python3
"""Check all 24 relation definition headings and paired lexical context."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R52_RELATION_DEFINITION_PAIRS.json").read_text(encoding="utf-8"))
def read(url,blob):
    url=url.replace("https://github.com/","https://raw.githubusercontent.com/").replace("/blob/","/")
    for attempt in range(5):
        try:
            with urlopen(url,timeout=30) as f: raw=f.read()
            break
        except HTTPError as e:
            if e.code not in (429,500,502,503,504) or attempt==4: raise
        except (URLError,TimeoutError):
            if attempt==4: raise
        sleep(2**attempt)
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==blob,url
    return raw.decode("utf-8")
sources={r["id"]:json.loads(read(r["url"],r["blob"])) for r in p["primary_sources"]}
assert len(sources)==1 and len(p["pinned_rows"])==57
for r in p["pinned_rows"]: assert all(t in sources[r["source"]][r["segment"]] for t in r["tokens"]),r["segment"]
import re
d=sources["P"]
ls=d["patthana1.1:2.1"].strip().rstrip(".").split(", ")
assert ls==p["global_labels"] and len(ls)==len(p["headings"])==24
assert [x["label"].casefold() for x in p["headings"]]==[x.casefold().removesuffix("ti") for x in ls]
assert len(p["paired"])==13
for r in p["paired"]:
    left,right=d[r["left"]],d[r["right"]]
    def rename(m):
        to=r["to"]; return (to.capitalize() if m.group()[0].isupper() else to)+"paccay"
    renamed=re.sub(r["from"]+"paccay",rename,left,flags=re.I)
    if r["extra"]:
        assert renamed!=right and renamed.replace("dhammānaṁ anantarā","dhammānaṁ samanantarā")==right
    else: assert renamed==right
assert len(p["maps"])==len(p["cases"])==10
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R52: 24 definition headings exact order after case/ending normalization; thirteen paired clauses, one additional lexical difference, ten anchors.")
