#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R198_DASSANENAPAHATABBAHETUKATTIKA_PACCAYAVARA.json").read_text(encoding="utf-8"))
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
nums={"tīṇi":3,"pañca":5,"sattarasa":17,"terasa":13,"satta":7,"ekaṁ":1,"ekādasa":11,"dve":2,"nava":9}
def parse(i,k):
    w=re.sub(r"[,\.]","",row(i).split(" (")[0]).split()[k:]; return [[w[j],nums[w[j+1]]] for j in range(0,len(w),2)]
for r in m["vectors"]:
    a,b=parse(r["i"],r["skip"]),parse(r["j"],r["skip"]); assert a==r["a"] and b==r["b"] and [v[0] for v in a]==[v[0] for v in b] and [v[0] for u,v in zip(a,b) if u[1]!=v[1]]==r["changed"]
assert [len(r["a"]) for r in m["vectors"]]==[23,20,15,21] and [len(r["changed"]) for r in m["vectors"]]==[11,1,0,20] and m["vectors"][1]["changed"]==["Nahetuyā"]
assert dict(m["vectors"][1]["a"])["Nahetuyā"]==3 and dict(m["vectors"][1]["b"])["Nahetuyā"]==5 and all(dict(r["b"])["vipāke"]==1 for r in (m["vectors"][0],m["vectors"][3]))
assert all("nahetupaccayā" in row(i) for i in range(155,160)) and m["negative_root_new"]==[158,159] and all("vatthuñca" in row(i) for i in m["negative_root_new"])
assert " paccayā " not in row(143).split(" uppajjati")[0] and " paccayā " in row(143).split(" uppajjati")[1] and m["literal_anomaly_143"]
assert m["empirical_causality"] is None and m["original_reading"] is None and {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R198: four same-label vectors, changes11/1/0/20; literal143 anomaly retained")
