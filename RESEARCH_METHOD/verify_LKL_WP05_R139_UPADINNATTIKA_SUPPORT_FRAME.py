#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R139_UPADINNATTIKA_SUPPORT_FRAME.json").read_text(encoding="utf-8"))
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
words={"nava":9,"tīṇi":3,"pañca":5,"dve":2,"cha":6,"satta":7,"ekādasa":11}
def table(i): return [[z.rstrip(".").split()[-2],words[z.rstrip(".").split()[-1]]] for z in row(i).strip().split(", ")]
a,b=table(35),table(113)
assert a==c["dependent_count_table"] and b==c["support_count_table"] and len(a)==len(b)==23
assert [k for k,v in a]==[k for k,v in b]
assert sum(v!=w for (_,v),(_,w) in zip(a,b))==c["changed_pairs"]==23
assert a[0][1]==c["dependent_root"]==9 and b[0][1]==c["support_root"]==11
pos=[row(i).split(" hetupaccayā")[0].replace(" paṭicca "," paccayā ") for i in range(1,10)]
mapping=[]
for i in range(88,97):
    head=row(i).split(" hetupaccayā")[0]
    mapping.append([i,pos.index(head)+1 if head in pos else 0])
assert mapping==c["displayed_support_root_header_mapping"] and len(mapping)==c["displayed_support_root_rows"]==9
assert [i for i,v in mapping if v==0]==c["novel_displayed_headers"]==[90,94]
assert all("…" in row(i) for i in c["abbreviated_rows"])
assert all(c[k] is None for k in ("full_expansion_proven","empirical_causality"))
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R139: 23 changed labels and 9 displayed support-root rows vs stated 11.")
