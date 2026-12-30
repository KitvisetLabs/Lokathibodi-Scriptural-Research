#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R141_UPADINNATTIKA_OBJECT_PREDOMINANCE.json").read_text(encoding="utf-8"))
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
a,b,d=headers(170,176,"hetupaccayena"),headers(177,182,"ārammaṇapaccayena"),headers(183,187,"adhipatipaccayena")
assert len(set(a))==c["root_rows"]==7 and len(set(b))==c["object_rows"]==6 and len(set(d))==c["predominance_rows"]==5
assert [a.index(v)+1 if v in a else 0 for v in b]==c["object_root_mapping"]==[1,2,4,0,5,6]
assert [a.index(v)+1 if v in a else 0 for v in d]==c["predominance_root_mapping"]==[2,4,5,6,7]
assert [i for i,v in enumerate(b,177) if v not in a]==[c["novel_object_header_row"]]==[180]
tags=[[i,re.findall(r"<b>([^<]+)</b>",row(i))] for i in range(183,188)]
assert tags==c["predominance_format_tags"]
for field,expected in [("object_only",["Ārammaṇādhipati"]),("both",["Ārammaṇādhipati","Sahajātādhipati"]),("coarising_only",["Sahajātādhipati"])]:
    assert [i for i,t in tags if t==expected]==c[field]
assert all(c[k] is None for k in ("measured_mental_state","extraordinary_claim_verified","full_expansion_proven","empirical_causality"))
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R141: seven root, six object and five predominance headers with explicit subtype tags.")
