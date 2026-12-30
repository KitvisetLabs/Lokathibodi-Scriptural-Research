#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R181_PITITTIKA_PANHA_SUCCESSION_SUPPORT.json").read_text(encoding="utf-8"))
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
        if not re.search(r" dhammo | dhammā ",row(i)): continue
        s=re.split(r" dhammo | dhammā ",row(i).split("—")[0])
        out=" dhammo ".join(s[1:]).split(" dhammassa")[:-1]
        z.append([i,[tokens(s[0])+">"+tokens(v.split(" dhammo ")[-1]) for v in out]])
    return z
a=grouped(70,83); b=grouped(87,102)
assert a==m["succession"] and b==m["support"]
flat=lambda v:[s for _,ss in v for s in ss]
assert len(a)==m["succession_displayed_rows"]==13 and len(set(flat(a)))==m["succession_named_outcomes"]==16
assert len(b)==m["support_displayed_rows"]==16 and flat(a)==flat(b)
assert grouped(84,84)==[[84,["P>P"]]] and m["similarity_displayed_rows"]==1 and "Anantarapaccayasadisaṁ" in row(84)
assert "dasa pañhā" in row(85) and "Dasa pañhā kātabbā" in row(86) and m["coarising_declared"]==m["mutual_dependence_declared"]==10
assert all("ārammaṇūpanissayo, anantarūpanissayo, pakatūpanissayo" in row(i).split("<b>")[0] and "<b>Pakatūpanissayo</b>" in row(i) for i,_ in b)
assert x["patthana1.8:103.0"].strip()=="Āsevana"
assert m["full_expansion_proven"] is None and m["empirical_causality"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R181: 13 grouped succession rows 16 names match support16, no expansion.")
