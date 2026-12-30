#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R199_DASSANENAPAHATABBAHETUKATTIKA_SAMSATTHA_CST.json").read_text(encoding="utf-8"))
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
    a,b=parse(r["i"],r["skip"]),parse(r["j"],r["skip"]); assert a==r["a"] and b==r["b"] and [k for k,v in a if k not in dict(b)]==r["removed"] and [k for k,v in b if k in dict(a) and dict(a)[k]!=v]==r["changed"]
assert [len(r["changed"]) for r in m["vectors"]]==[22,6,6,20,0] and [len(r["removed"]) for r in m["vectors"]]==[0,10,8,0,0] and m["vectors"][-1]["a"]==m["vectors"][-1]["b"]
s=m["cst_reader"]
for attempt in range(5):
    try:
        with urlopen(s["url"],timeout=30) as f: raw=f.read()
        break
    except (HTTPError,URLError,TimeoutError):
        if attempt==4: raise
        sleep(2**attempt)
assert len(raw)==s["bytes"] and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==s["blob"]
xml=raw.decode("utf-16"); para=list(re.finditer(r"<p\b[^>]*>([\s\S]*?)</p>",xml)); assert s["chapter"] in xml
for r in s["paragraphs"]:
    z=para[r["global"]-1]; assert r["phrase"] in re.sub(r"<[^>]+>","",z[1]) and z.start()>xml.index(s["chapter"])
assert 'n="48"' in para[1500][0] and 'n="64"' in para[1566][0] and "saṃsaṭṭho" in para[1566][0] and "saṃsaṭṭhā" in para[1567][0]
assert " paccayā " not in row(143).split(" uppajjati")[0] and "saṁsaṭṭho" not in row(187).split(" uppajjati")[0] and "saṁsaṭṭhā" in row(187)
assert m["original_reading"] is None and m["manuscript_independence"] is None and m["empirical_causality"] is None and {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R199: scoped count differences and two shared literal omissions in pinned CST reader")
