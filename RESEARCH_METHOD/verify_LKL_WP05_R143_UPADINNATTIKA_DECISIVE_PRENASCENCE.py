#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R143_UPADINNATTIKA_DECISIVE_PRENASCENCE.json").read_text(encoding="utf-8"))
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
a,b,d=headers(188,194,"anantarapaccayena"),headers(217,225,"upanissayapaccayena"),headers(226,232,"purejātapaccayena")
assert len(set(b))==c["decisive_rows"]==9 and len(set(d))==c["prenascence_rows"]==7
assert [a.index(v)+1 if v in a else 0 for v in b]==c["immediate_prefix_mapping"]==[1,2,0,3,4,5,6,7,0]
g={k:[] for k in c["subtype_groups"]}
for i in range(217,226):
    head=row(i).split("paccayo",1)[1].split("<b>",1)[0]
    obj="ārammaṇūpanissayo" in head; imm="anantarūpanissayo" in head
    assert "<b>Pakatūpanissayo</b>" in row(i)
    g["all" if obj and imm else "object_natural" if obj else "immediate_natural" if imm else "natural_only"].append(i)
assert g==c["subtype_groups"]
g={k:[] for k in c["prenascence_groups"]}
for i in range(226,233):
    tags=" ".join(re.findall(r"<b>([^<]+)</b>",row(i))).lower()
    obj="ārammaṇapurejātaṁ" in tags; base="vatthupurejātaṁ" in tags
    assert obj or base
    g["both" if obj and base else "object_only" if obj else "base_only"].append(i)
assert g==c["prenascence_groups"]
assert [i for i in range(226,233) if "<b>ārammaṇapurejātaṁ, vatthupurejātaṁ</b>" in row(i)]==c["format_compound_rows"]
assert all(c[k] is None for k in ("measured_cause","extraordinary_claim_verified","full_expansion_proven"))
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R143: nine decisive support headers and seven pre-nascence subtype frames.")
