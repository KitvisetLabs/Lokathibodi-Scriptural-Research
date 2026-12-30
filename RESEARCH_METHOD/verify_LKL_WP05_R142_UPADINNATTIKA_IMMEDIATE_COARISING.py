#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R142_UPADINNATTIKA_IMMEDIATE_COARISING.json").read_text(encoding="utf-8"))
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
def headers(start,end,cond): return [row(i).split(" "+cond)[0] for i in range(start,end+1)]
a,b,d,m=headers(170,176,"hetupaccayena"),headers(188,194,"anantarapaccayena"),headers(196,204,"sahajātapaccayena"),headers(205,207,"aññamaññapaccayena")
assert [len(set(v)) for v in (a,b,d,m)]==[c["root_rows"],c["immediate_rows"],c["coarising_rows"],c["mutual_rows"]]==[7,7,9,3]
def mapping(u,v): return [u.index(x)+1 if x in u else 0 for x in v]
assert mapping(a,b)==c["immediate_vs_root"]==[1,2,4,0,0,5,0]
assert mapping(a,d)==c["coarising_vs_root"]==[1,2,3,4,5,6,7,0,0]
assert mapping(d,m)==c["mutual_vs_coarising"]==[1,4,5]
assert [i for i,v in enumerate(b,188) if v not in a]==c["new_immediate_rows"]
assert [i for i,v in enumerate(d,196) if v not in a]==c["new_coarising_rows"]
assert len([row(i) for i in range(208,217)])==c["support_displayed_rows"]==9
assert all("…" in row(i) for i in c["support_abbreviations"])
assert all(c[k] is None for k in ("full_expansion_proven","measured_temporal_interval","empirical_causality"))
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R142: seven immediate, nine coarising, three mutual headers and support abbreviation scope.")
