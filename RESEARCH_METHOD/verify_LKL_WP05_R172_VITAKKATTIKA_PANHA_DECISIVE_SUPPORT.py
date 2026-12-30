#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R172_VITAKKATTIKA_PANHA_DECISIVE_SUPPORT.json").read_text(encoding="utf-8"))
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
a=heads(427,451,"upanissayapaccayena"); b=heads(326,350,"anantarapaccayena")
assert a==m["support_heads"] and b==m["succession_heads"] and len({z[1] for z in a})==25
assert [z[1] for z in a]==[z[1] for z in b]
s=[[i,re.findall(r"ārammaṇūpanissayo|anantarūpanissayo|pakatūpanissayo",row(i).split("<b>")[0])] for i,_ in a]
assert s==m["subtypes"] and sum(len(v)==3 for _,v in s)==m["three"]==17
assert [i for i,v in s if len(v)==2]==m["two"]==[429,430,434,435,444,445,449,450]
assert all(v[-2:]==["anantarūpanissayo","pakatūpanissayo"] and "<b>Pakatūpanissayo</b>" in row(i) for i,v in s)
assert all(sig.split(">")[0] in ("A","B","BC","AB") and sig.split(">")[1] in ("C","BC") for i,sig in a if i in m["two"])
assert x["patthana1.7:452.0"].strip()=="Purejāta"
assert m["full_expansion_proven"] is None and m["empirical_causality"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R172: same 25 ordered heads, 17 three-subtype and eight two-subtype prefixes.")
