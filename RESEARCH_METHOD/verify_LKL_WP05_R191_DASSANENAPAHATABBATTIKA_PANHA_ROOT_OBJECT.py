#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R191_DASSANENAPAHATABBATTIKA_PANHA_ROOT_OBJECT.json").read_text(encoding="utf-8"))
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
x=sources["T9"]; m=p["comparison"]
def row(i): return x[f"patthana1.9:{i}.1"]
def tok(s):
    ids={"dassanena":"D","bhāvanāya":"B","N":"N"}; return "".join(ids[k] for k in re.findall(r"dassanena|bhāvanāya|N",s.lower().replace("nevadassanena nabhāvanāya","N")))
def sig(i):
    a,b=re.split(r" dhammo | dhammā ",row(i),maxsplit=1); return tok(a)+">"+tok(re.split(r" dhammassa| …pe…",b)[0])
def group(a,b): return [[i,sig(i)] for i in range(a,b+1)]
a=group(151,157); b=group(158,165); c=group(166,175)
assert [a,b,c]==[m[k] for k in ("root","object","predominance")]
assert len(a)==m["root_visible"]==7 and sum(not s.endswith(">") for _,s in a)==m["root_explicit_complete"]==6 and [i for i,s in a if s.endswith(">")]==m["root_abbreviated_outcome"]==[154]
assert len(b)==m["object_visible"]==8 and len(c)==m["predominance_visible"]==10 and {s for _,s in b}<{s for _,s in c}
tags=[[i,re.findall(r"<b>(.*?)</b>",row(i))] for i,_ in c]; assert tags==m["bold_tags"]
assert sum(len(v)==2 for _,v in tags)==m["predominance_dual_tags"]==3 and sum(v==["Sahajātādhipati"] for _,v in tags)==m["predominance_coarising_only"]==4 and sum(v==["Ārammaṇādhipati"] for _,v in tags)==m["predominance_object_only"]==3
assert [i for i in range(158,166) if "cetopariyañāṇena" in row(i).lower()]==m["extraordinary_cognition_rows"]==[159,162,163]
assert "dibbena cakkhunā" in row(163) and "dibbāya sotadhātuyā" in row(163) and m["physical_detection_verified"] is None and m["spirit_communication_verified"] is None
assert m["full_expansion_proven"] is None and m["empirical_causality"] is None and not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None and {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R191: root seven six complete, object eight, predominance ten, doctrinal cognition only.")
