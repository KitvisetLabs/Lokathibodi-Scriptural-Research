#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R203_DASSANENAPAHATABBAHETUKATTIKA_CLOSURE_CST.json").read_text(encoding="utf-8"))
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
a=[[i,head(row(i))] for i in range(337,361) if i not in (351,353,355)]; assert a==m["inverse"] and len(set(v for _,v in a))==21
nums={"ekādasa":11,"ekavīsa":21,"dasa":10,"sattarasa":17,"pañca":5,"satta":7,"ekaṁ":1,"nava":9,"tīṇi":3}
def parse(i,skip):
    z=[]; pending=[]
    for w in re.sub(r"[,\.]","",row(i).split(" (")[0]).split()[skip:]:
        if w=="sabbattha": continue
        if w in nums: z.extend([[k,nums[w]] for k in pending]); pending=[]
        else: pending.append(w)
    assert not pending; return z
for r in m["vectors"]: assert parse(r["i"],r["skip"])==r["values"]
a,b,c,d=[r["values"] for r in m["vectors"]]; assert [len(a),len(b),len(c),len(d)]==[24,24,19,23] and all(v==21 for _,v in b) and [sum(v==k for _,v in c) for k in (11,3,5)]==[16,2,1] and d==a[1:]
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
assert row(332).count("<b>Pacchājātā</b>")==3 and para[1745][0].count("Pacchājātā")==3 and para[1745][0].count('<hi rend="bold">Pacchājātā</hi>')==1 and para[1745][0].count("Sahajātā")==3
assert row(368).strip()=="Dassanenapahātabbahetukattikaṁ niṭṭhitaṁ." and m["formalComplement"] is None and m["original_reading"] is None and m["empirical_causality"] is None and m["scm_communication_evidence"] is None and {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R203: T10 closure, repeated labels in both readers, explicit omitted text notes, vectors24/24/19/23")
