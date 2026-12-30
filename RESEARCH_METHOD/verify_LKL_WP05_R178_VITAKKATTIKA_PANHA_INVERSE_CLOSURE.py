#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R178_VITAKKATTIKA_PANHA_INVERSE_CLOSURE.json").read_text(encoding="utf-8"))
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
a=[]
for i in range(594,629):
    s=re.split(r" dhammo | dhammā ",row(i),maxsplit=1)
    a.append([i,tokens(s[0])+">"+tokens(s[1].split(" dhammassa")[0])])
assert a==m["inverse_heads"] and len({z[1] for z in a})==35
words={"ekādasa":11,"ekavīsa":21,"tevīsa":23,"pañcavīsa":25,"tiṁsa":30,"aṭṭhavīsa":28,"pañca":5,"soḷasa":16,"nava":9}
def pairs(i): return [[k,words[v]] for k,v in re.findall(r"([^ ,]+) (ekādasa|ekavīsa|tevīsa|pañcavīsa|tiṁsa|aṭṭhavīsa|pañca|soḷasa|nava)(?=[ ,.]|$)",row(i))]
assert pairs(591)==m["positive_summary"] and pairs(636)==m["negative_root_positive"]==pairs(591)[1:] and len(pairs(636))==23
assert row(630).strip()==m["negative_groups"] and row(633).strip()==m["mixed_groups"]
assert m["positive_negative_examples"]=={"root":[11,35],"object":[21,35],"coarising":[30,29],"presence":[30,27]}
assert len({sum(z) for z in m["positive_negative_examples"].values()})==4 and m["formal_complement_proven"] is None
assert row(629).strip()=="Paccanīyuddhāro." and row(639).strip()=="Vitakkattikaṁ niṭṭhitaṁ."
assert m["full_expansion_proven"] is None and m["empirical_causality"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R178: 35 inverse heads, positive/negative nonconstant sum and closure.")
