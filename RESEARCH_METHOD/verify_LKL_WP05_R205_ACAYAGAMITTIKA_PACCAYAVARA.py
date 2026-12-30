#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R205_ACAYAGAMITTIKA_PACCAYAVARA.json").read_text(encoding="utf-8"))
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
m=p["comparison"]; x=sources["T11"]
def row(i): return x[f"patthana1.11:{i}.1"]
def tok(s):
    ids={"ācayagām":"A","apacayagām":"P","N":"N"}; return "".join(ids[k] for k in re.findall(r"ācayagām|apacayagām|N",re.sub(r"nevācayagāmināpacayagām[īi]","N",s.lower())))
def head(s): return ">".join(tok(v) for v in re.split(" uppajjati | uppajjanti ",s)[0].split(" paccayā "))
def rows(a,b): return [[i,head(row(i))] for i in range(a,b+1)]
assert rows(49,61)==m["root"] and len(m["root"])==13 and rows(62,68)==m["object"] and len(m["object"])==7 and rows(80,83)==m["negative_root"] and len(m["negative_root"])==4
assert dict(m["negative_root"])[82]=="N>A" and dict(m["negative_root"])[83]=="AN>A" and dict(m["root"])[54]=="N>A" and dict(m["root"])[55]=="N>P"
nums={"nava":9,"tīṇi":3,"ekaṁ":1,"dve":2,"pañca":5,"cha":6,"satta":7,"sattarasa":17,"cattāri":4,"dvādasa":12,"ekādasa":11}
def parse(i,skip):
    z=[]; pending=[]
    for w in re.sub(r"[,\.]","",row(i).split(" (")[0]).split()[skip:]:
        if w in nums: z.extend([[k,nums[w]] for k in pending]); pending=[]
        else: pending.append(w)
    assert not pending; return z
for r in m["vectors"]:
    a,b=parse(r["i"],r["skip"]),parse(r["j"],r["skip"]); assert a==r["a"] and b==r["b"] and [v[0] for v in a]==[v[0] for v in b] and [v[0] for u,v in zip(a,b) if u[1]!=v[1]]==r["changed"]
assert [len(r["a"]) for r in m["vectors"]]==[23,20,15,21] and [len(r["changed"]) for r in m["vectors"]]==[22,6,5,20]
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
assert 'n="25"' in para[1911][0] and 'n="34"' in para[1959][0] and m["original_reading"] is None and m["empirical_causality"] is None and m["scm_communication_evidence"] is None and {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R205: T11 Paccaya vectors same labels changes22/6/5/20 and five CST comparisons")
