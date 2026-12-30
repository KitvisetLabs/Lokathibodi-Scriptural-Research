#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R152_SANKILITTHATTIKA_KAMMA_RESULTANT.json").read_text(encoding="utf-8"))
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
a=[[i,sig(i,"kammapaccayena"),re.findall(r"<b>(.*?)</b>",row(i))] for i in range(66,73)]
b=[[i,sig(i,"vipākapaccayena")] for i in range(73,77)]
assert a==c["kamma"] and b==c["resultant"] and len(a)==7 and len(b)==4
assert [i for i,k,z in a if z==["Sahajātā","Nānākkhaṇikā"]]==[67,69,70] and c["dual_count"]==3
assert [z[1] for z in b]==c["resultant_subset"]==["BB","CC","CB","CBC"] and {z[1] for z in b}<{z[1] for z in a}
assert all("sahajātā" in row(i) and "<b>" not in row(i) for i in (71,72))
food=[[i,sig(i,"āhārapaccayena"),"… tīṇi." in row(i)] for i in range(77,80)]
fac=[[i,sig(i,"indriyapaccayena"),"… tīṇi." in row(i)] for i in range(80,83)]
assert food==c["food"]==[[77,"AA",True],[78,"BB",False],[79,"CC",True]]
assert fac==c["faculty"]==[[80,"AA",True],[81,"BB",False],[82,"C",True]]
assert all(c[k] is None for k in ("full_expansion_proven","empirical_causality"))
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R152: kamma/resultant lexical scopes, nutrient/faculty abbreviations.")
