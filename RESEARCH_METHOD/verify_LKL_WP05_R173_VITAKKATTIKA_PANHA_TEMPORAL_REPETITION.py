#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R173_VITAKKATTIKA_PANHA_TEMPORAL_REPETITION.json").read_text(encoding="utf-8"))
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
a=heads(452,456,"purejātapaccayena"); b=heads(457,461,"pacchājātapaccayena")
c=heads(462,482,"āsevanapaccayena"); d=heads(427,451,"upanissayapaccayena")
assert a==m["prenascence"] and b==m["postnascence"] and c==m["repetition"] and d==m["support"]
aa={z[1] for z in a}; bb={z[1] for z in b}; cc={z[1] for z in c}; dd={z[1] for z in d}
assert len(aa)==len(bb)==5 and aa & bb==set(m["shared_pre_post"])=={"C>C"}
assert all(s.startswith("C>") for s in aa) and all(s.endswith(">C") for s in bb)
tags=[[i,re.findall(r"<b>(.*?)</b>",row(i))] for i,_ in a]
assert tags==m["pre_tags"] and sum(len(v)==2 for _,v in tags)==4 and [i for i,v in tags if v==["Vatthupurejātaṁ"]]==[455]
assert all("purejātassa imassa kāyassa" in row(i) for i,_ in b)
assert len(cc)==21 and len(dd)==25 and cc<dd
assert [z[1] for z in d if z[1] not in cc]==m["support_only"]==["C>A","C>AB","BC>A","BC>AB"]
assert [z[1] for z in c if z[1] not in dd]==m["repetition_only"]==[]
assert x["patthana1.7:483.0"].strip()=="Kamma"
assert m["full_expansion_proven"] is None and m["empirical_causality"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R173: pre/post 5/5 one shared; repetition 21 proper subset support 25.")
