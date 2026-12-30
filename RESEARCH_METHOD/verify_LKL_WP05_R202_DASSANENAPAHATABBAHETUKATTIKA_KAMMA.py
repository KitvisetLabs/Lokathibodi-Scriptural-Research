#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R202_DASSANENAPAHATABBAHETUKATTIKA_KAMMA.json").read_text(encoding="utf-8"))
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
assert rows(297,303)==m["kamma"] and len(set(v for _,v in m["kamma"]))==7 and [[i,"sahajātā, nānākkhaṇikā" in row(i)] for i in range(297,304)]==m["modes"] and [i for i,v in m["modes"] if v]==[298,303]
assert rows(313,321)==m["dissociation"] and len(set(v for _,v in m["dissociation"]))==9 and [i for i in range(313,322) if "sahajātaṁ, pacchājātaṁ" in row(i)]==[313,314,320,321] and all("<b>Purejātaṁ</b>" in row(i) for i in range(316,320))
nums={"ekādasa":11,"ekavīsa":21,"dasa":10,"sattarasa":17,"pañca":5,"satta":7,"ekaṁ":1,"nava":9}; w=re.sub(r"[,\.]","",row(335).split(" (")[0]).split(); z=[[w[i],nums[w[i+1]]] for i in range(0,len(w),2)]
assert z==m["summary"] and len(z)==24 and [dict(z)[k] for k in ("kamme","vipāke","āhāre","indriye","vippayutte")]==[7,1,7,7,9] and row(332).count("<b>Pacchājātā</b>")==3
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
assert 'n="98"' in para[1711][0] and 'n="99"' in para[1713][0] and "nānākkhaṇikā" not in para[1709][0]
assert m["original_reading"] is None and m["empirical_causality"] is None and m["scm_communication_evidence"] is None and {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R202: Kamma7 dual modes2, dissociation9, positive24 and five CST matches")
