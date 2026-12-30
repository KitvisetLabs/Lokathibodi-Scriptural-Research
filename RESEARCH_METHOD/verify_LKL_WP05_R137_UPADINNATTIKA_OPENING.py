#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R137_UPADINNATTIKA_OPENING.json").read_text(encoding="utf-8"))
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
import re
import sys
sources={r["id"]:json.loads(read(r["url"],r["blob"])) for r in p["primary_sources"]}
for r in p["pinned_rows"]: assert all(v in sources[r["source"]][r["segment"]] for v in r["tokens"])
x=sources["T5"]; c=p["comparison"]
def row(i): return x[f"patthana1.5:{i}.1"]
a=[row(i).split(" hetupaccayā")[0] for i in range(1,10)]
b=[row(i).split(" nahetupaccayā")[0] for i in range(39,44)]
assert len(set(a))==c["positive_root_headers"]==9 and len(set(b))==c["negative_root_headers"]==5
assert [a.index(v)+1 for v in b]==c["exact_negative_header_matches"]==[1,2,3,4,9]
assert [i+1 for i,v in enumerate(a) if v not in b]==c["positive_headers_not_displayed_negative"]==[5,6,7,8]
words={"nava":9,"tīṇi":3,"pañca":5,"dve":2}
table=[[z.rstrip(".").split()[-2],words[z.rstrip(".").split()[-1]]] for z in row(35).strip().split(", ")]
assert table==c["positive_table"] and len(table)==c["positive_table_count"]==23 and table[0]==["Hetuyā",9]
assert ("pacchājāte" in dict(table))==c["post_nascence_displayed"]==False
assert all(c[k] is None for k in ("non_display_means_impossible","full_expansion_proven","empirical_causality"))
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R137: new triad, 9 positive and 5 exact negative header matches, 23 count entries.")
