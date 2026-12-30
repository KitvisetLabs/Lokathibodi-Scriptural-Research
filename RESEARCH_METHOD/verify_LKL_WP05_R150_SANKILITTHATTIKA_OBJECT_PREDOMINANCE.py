#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R150_SANKILITTHATTIKA_OBJECT_PREDOMINANCE.json").read_text(encoding="utf-8"))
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
ids={"saṅkiliṭṭhasaṅkilesik":"A","asaṅkiliṭṭhasaṅkilesik":"B","asaṅkiliṭṭhaasaṅkilesik":"C"}
def sig(i,clause):
    return "".join(ids[k] for k in re.findall(r"asaṅkiliṭṭhaasaṅkilesik|asaṅkiliṭṭhasaṅkilesik|saṅkiliṭṭhasaṅkilesik",row(i).split(clause)[0].lower()))
a=[[i,sig(i,"ārammaṇapaccayena")] for i in (27,29,30,31,32,33)]
b=[[i,sig(i,"adhipatipaccayena"),re.findall(r"<b>(.*?)</b>",row(i))] for i in range(34,42)]
assert a==c["object_headers"] and b==c["predominance_headers"]
assert [z[1] for z in a]==c["matching"]==["AA","AB","BB","BA","CC","CB"]
assert [z[1] for z in b if z[1] not in c["matching"]]==c["predominance_only"]==["AAB","CBC"] and c["object_only"]==[]
assert sum(len(z[2])==2 for z in b)==c["dual_labels"]==4
assert sum("Ārammaṇādhipati" in z[2] for z in b)==c["object_labels"]==5
assert sum("Sahajātādhipati" in z[2] for z in b)==c["coarising_labels"]==7
for i,j in c["alternative_pairs"]:
    assert all(v in row(i) and v in row(j) for v in ("dānaṁ datvā","sīlaṁ samādiyitvā","uposathakammaṁ katvā"))
    assert "paccavekkhati" in row(i) and "assādeti abhinandati" in row(j)
assert all(c[k] is None for k in ("full_expansion_proven","empirical_causality"))
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R150: object and predominance distinct predicates, shared act alternative wording.")
