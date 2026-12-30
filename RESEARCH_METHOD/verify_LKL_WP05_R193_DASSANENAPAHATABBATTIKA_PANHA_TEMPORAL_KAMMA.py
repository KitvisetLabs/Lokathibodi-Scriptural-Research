#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R193_DASSANENAPAHATABBATTIKA_PANHA_TEMPORAL_KAMMA.json").read_text(encoding="utf-8"))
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
for k,(a,b) in m["ranges"].items(): assert [[i,sig(i)] for i in range(a,b+1)]==m["groups"][k]
assert len(m["groups"]["prenascence"])==m["prenascence_visible"]==len(m["groups"]["postnascence"])==m["postnascence_visible"]==3
assert sorted({sig(i) for i in range(209,212)} & {sig(i) for i in range(212,215)})==m["temporal_shared"]==["N>N"]
assert all("ārammaṇapurejātaṁ, vatthupurejātaṁ" in row(i) for i in range(209,212)) and "Vatthupurejātaṁ—" in row(210) and "<b>Vatthupurejātaṁ</b>" not in row(210)
assert len(m["groups"]["repetition"])==m["repetition_visible"]==3 and len(m["groups"]["kamma"])==m["kamma_visible"]==7
assert {sig(i) for i in range(151,158) if i!=154}|{"B>B"}=={sig(i) for i in range(218,225)} and sig(154)=="B>"
assert [[i,re.findall(r"<b>(.*?)</b>",row(i))] for i in range(209,232)]==m["bold_tags"]
assert "Nānākkhaṇikā—" in row(224) and "<b>Nānākkhaṇikā</b>" not in row(224)
assert m["resultant_visible"]==1 and sig(225)=="N>N" and row(226).count("satta pañhā")==2 and m["nutriment_declared"]==m["faculty_declared"]==7
assert sig(227)=="D>D" and "cittasamuṭṭhānānaṁ rūpānaṁ" in row(227) and sig(228)=="B>N" and "Idampi dassanena sadisaṁ" in row(228) and m["dissociation_row227_literal_contrast"]
assert len(m["groups"]["dissociation"])==m["dissociation_visible"]==5 and all("<b>purejātaṁ</b>" in row(i) for i in (230,231))
assert "dibbena cakkhunā" in row(209) and "dibbāya sotadhātuyā" in row(209) and m["physical_detection_verified"] is None and m["spirit_communication_verified"] is None
assert m["full_expansion_proven"] is None and m["empirical_causality"] is None and not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None and {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R193: temporal overlap1, kamma7, resultant1, declared nutrient/faculty7, dissociation literal contrast.")
