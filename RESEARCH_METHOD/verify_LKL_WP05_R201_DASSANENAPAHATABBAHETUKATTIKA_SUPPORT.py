#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R201_DASSANENAPAHATABBAHETUKATTIKA_SUPPORT.json").read_text(encoding="utf-8"))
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
m=p["comparison"]; x=sources["T10"]
def row(i): return x[f"patthana1.10:{i}.1"]
def tok(s):
    ids={"dassanena":"D","bhāvanāya":"B","N":"N"}; return "".join(ids[k] for k in re.findall(r"dassanena|bhāvanāya|N",s.lower().replace("nevadassanena nabhāvanāya","N")))
def head(s):
    a=re.split(" dhammo | dhammā ",s); b=(a[1] if len(a)>1 else "").split(" dhammassa"); return tok(a[0])+">"+tok(b[0])
def rows(a,b): return [[i,head(row(i))] for i in range(a,b+1)]
a,b=rows(261,281),rows(223,243); assert a==m["support"] and b==m["object"] and [v for _,v in a]==[v for _,v in b] and len(a)==21
z=[[i,[k in row(i).split("<b>")[0] for k in m["prefix_keys"]]] for i,_ in a]; assert z==m["prefix"] and [sum(v==g for _,v in z) for g in ([True,True,True],[False,True,True],[True,False,True],[False,False,False])]==[5,12,1,3] and [i for i,v in z if not any(v)]==[267,277,280]
assert all("<b>Pakatūpanissayo</b>" in row(i) for i,_ in a) and rows(282,286)==m["prenascence"] and rows(287,291)==m["postnascence"] and all(v.startswith("N>") for _,v in m["prenascence"]) and all(v.endswith(">N") for _,v in m["postnascence"])
s=m["cst_reader"]
for attempt in range(5):
    try:
        with urlopen(s["url"],timeout=30) as f: raw=f.read()
        break
    except (HTTPError,URLError,TimeoutError):
        if attempt==4: raise
        sleep(2**attempt)
assert len(raw)==s["bytes"] and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==s["blob"]
xml=raw.decode("utf-16"); para=list(re.finditer(r"<p\b[^>]*>([\s\S]*?)</p>",xml))
for r in s["paragraphs"]:
    z=para[r["global"]-1]; content=re.sub(r"<[^>]+>","",z[1]); assert all(n in content for n in r["needles"]) and z.start()>xml.index(s["chapter"])
assert 'n="93"' in para[1687][0] and 'n="2.0253"' in para[1687][0] and all("ārammaṇūpanissayo" not in para[i-1][0] and "anantarūpanissayo" not in para[i-1][0] for i in (1672,1682,1685))
assert m["original_reading"] is None and m["empirical_causality"] is None and m["scm_communication_evidence"] is None and {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R201: support21, prefix5/12/1/3, CST five scoped matches, pre/post5 each")
