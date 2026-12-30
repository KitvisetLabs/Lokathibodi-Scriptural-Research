#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R182_PITITTIKA_PANHA_REPETITION_KAMMA_SUMMARY.json").read_text(encoding="utf-8"))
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
x=sources["T8"]; m=p["comparison"]
ids={"pītisahagat":"P","sukhasahagat":"S","upekkhāsahagat":"U"}
def row(i): return x[f"patthana1.8:{i}.1"]
def tokens(s): return "".join(ids[k] for k in re.findall(r"pītisahagat|sukhasahagat|upekkhāsahagat",s.lower()))
def grouped(a,b):
    z=[]
    for i in range(a,b+1):
        s=re.split(r" dhammo | dhammā ",row(i).split("—")[0])
        out=" dhammo ".join(s[1:]).split(" dhammassa")[:-1]
        z.append([i,[tokens(s[0])+">"+tokens(v.split(" dhammo ")[-1]) for v in out]])
    return z
a=grouped(103,108); b=grouped(109,118)
assert a==m["repetition"] and b==m["kamma"] and sum(len(v) for _,v in a)==m["repetition_named"]==10
assert len(b)==m["kamma_visible"]==10 and sum("kammapaccayena paccayo" in row(i) for i,_ in b)==8
assert "Cattāripi gaṇanāni" in row(113) and "Cattāri kātabbāni" in row(118)
assert 8+4+4==m["conditional_kamma_count"]==m["kamma_declared"]==16
tags=[[i,re.findall(r"<b>(.*?)</b>",row(i))] for i,_ in b]
assert tags==m["bold_tags"]
assert all("Nānākkhaṇikā—" in row(i) and "<b>Nānākkhaṇikā</b>" not in row(i) for i in (110,111,112))
assert "vipākapaccayena paccayo" in row(119) and "dasa pañhā" in row(120) and m["resultant_explicit"]==1 and m["resultant_declared"]==10
z=[]; pending=[]
for w in re.sub(r"[,\.]","",row(122)).split():
    if w in ("dasa","soḷasa"):
        z.extend([[k,10 if w=="dasa" else 16] for k in pending]); pending=[]
    else: pending.append(w)
assert not pending and z==m["summary"] and len(z)==21
assert sum(v==16 for _,v in z)==7 and sum(v==10 for _,v in z)==14
assert all(k not in dict(z) for k in ("purejāte","pacchājāte","vippayutte"))
assert x["patthana1.8:125.0"].strip()=="Paccanīyuddhāra"
assert m["full_expansion_proven"] is None and m["empirical_causality"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R182: repetition10 named, kamma10 visible/16 declared, 21 summary labels.")
