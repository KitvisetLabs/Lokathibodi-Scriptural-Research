#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R149_SANKILITTHATTIKA_OPENING.json").read_text(encoding="utf-8"))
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
x=sources["T6"]; c=p["comparison"]
def row(i): return x[f"patthana1.6:{i}.1"]
words={"nava":9,"tīṇi":3,"pañca":5,"dve":2,"cha":6,"satta":7,"ekaṁ":1}
def table(i):
    s=re.sub(r"^(?:Hetupaccayā|Nahetupaccayā) ","",row(i))
    return [[k,words[v]] for k,v in re.findall(r"(?:^|, |…pe… )([^\W\d_]+) ([^\W\d_]+)(?=,| …pe…|\.|$)",s)]
a,b,m,n=map(table,(10,15,16,17))
assert a==c["positive"] and b==c["negative"] and m==c["mixed"] and n==c["inverse"]
assert [len(z) for z in (a,b,m,n)]==[18,16,11,4]
assert all(dict(b)[k]==v for k,v in m) and c["mixed_equal_neg"]==11
assert all(dict(a)[k]!=v for k,v in n) and c["inverse_changed"]==4
assert row(10).count("…pe…")==row(15).count("…pe…")==2
ids={"saṅkiliṭṭhasaṅkilesik":"A","asaṅkiliṭṭhasaṅkilesik":"B","asaṅkiliṭṭhaasaṅkilesik":"C"}
def sig(i,clause):
    head=row(i).split(clause)[0].lower()
    return "".join(ids[k] for k in re.findall(r"asaṅkiliṭṭhaasaṅkilesik|asaṅkiliṭṭhasaṅkilesik|saṅkiliṭṭhasaṅkilesik",head))
a=[sig(i,"hetupaccayā") for i in range(1,10)]; b=[sig(i,"nahetupaccayā") for i in (12,13)]; n=[sig(i,"hetupaccayena") for i in range(20,27)]
assert a==c["paṭicca_root"]==["AA","AB","AAB","BB","CC","CB","CBC","BCB","ABB"]
assert b==c["paṭicca_negative"]==["AA","BB"] and n==c["pañha_root"]==a[:7]
assert row(c["closure"]).strip()=="Paṭiccavāro." and "vitthāretabbo" in row(19)
assert all(c[k] is None for k in ("full_expansion_proven","empirical_causality"))
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R149: Saṅkiliṭṭhattika opening, explicit partial count and lexical signature scope.")
