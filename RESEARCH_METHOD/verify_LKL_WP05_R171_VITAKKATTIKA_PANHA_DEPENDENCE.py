#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R171_VITAKKATTIKA_PANHA_DEPENDENCE.json").read_text(encoding="utf-8"))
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
x=sources["T7"]; m=p["comparison"]
ids={"savitakkasavicār":"A","avitakkavicāramatt":"B","avitakkaavicār":"C"}
def row(i): return x[f"patthana1.7:{i}.1"]
def tokens(s): return "".join(ids[k] for k in re.findall(r"savitakkasavicār|avitakkavicāramatt|avitakkaavicār",s.lower()))
def heads(a,b,condition):
    z=[]
    for i in range(a,b+1):
        s=re.split(r" dhammo | dhammā ",row(i),maxsplit=1)
        assert condition in s[1]
        z.append([i,tokens(s[0])+">"+tokens(s[1].split(condition)[0])])
    return z
a=heads(410,424,"nissayapaccayena"); b=heads(352,381,"sahajātapaccayena")
assert a==m["dependence_heads"] and b==m["coarising_heads"] and len(a)==m["full_condition_heads"]==15
g=[]
for i in (425,426):
    s=re.split(r" dhammo | dhammā ",row(i),maxsplit=1)
    z=[tokens(v) for v in s[1].split("…pe…") if tokens(v)]
    g.append([i,[tokens(s[0])+">"+v for v in z]])
assert g==m["grouped_outcomes"] and sum(len(z) for _,z in g)==m["visible_group_outcomes"]==5
assert "satta" in row(410) and "pañca" in row(411) and "tīṇi" in row(425) and "Dve vārā vitthāretabbā." in row(426)
assert m["stated_group_counts"]==[7,5,3,2] and m["ungrouped_rows"]==13
assert sum(m["stated_group_counts"])+m["ungrouped_rows"]==m["conditional_expanded_count"]==len(b)==30
visible={z[1] for z in a}|{s for _,z in g for s in z}
assert len(visible)==20 and visible < {z[1] for z in b} and m["not_independently_displayed"]==10
assert len(a)+len(g)==m["displayed_rows"]==17 and x["patthana1.7:427.0"].strip()=="Upanissaya"
assert m["full_expansion_proven"] is None and m["empirical_causality"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R171: dependence 17 rows, 20 visible signatures, conditional group sum 30.")
