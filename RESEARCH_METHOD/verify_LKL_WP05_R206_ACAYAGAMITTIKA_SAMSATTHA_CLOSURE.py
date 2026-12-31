#!/usr/bin/env python3
"""Verify R206 literal grouped count vectors against pinned Bilara bytes."""
import hashlib,json,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R206_ACAYAGAMITTIKA_SAMSATTHA_CLOSURE.json").read_text(encoding="utf-8"))
s=p["primary_sources"][0]
url=s["url"].replace("https://github.com/","https://raw.githubusercontent.com/").replace("/blob/","/")
for attempt in range(5):
    try:
        with urlopen(url,timeout=30) as f: raw=f.read()
        break
    except HTTPError as e:
        if e.code not in (429,500,502,503,504) or attempt==4: raise
    except (URLError,TimeoutError):
        if attempt==4: raise
    sleep(2**attempt)
assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==s["blob"]
x=json.loads(raw)
def row(i): return x[f"patthana1.11:{i}"]
nums={"tīṇi":3,"ekaṁ":1,"dve":2,"sattarasa":17,"satta":7,"cattāri":4,"pañca":5,"dvādasa":12,"ekādasa":11}
def parse(i,skip):
    a=[]; pending=[]
    for w in re.sub(r"[,\.]","",row(f"{i}.1").split(" (")[0]).split()[skip:]:
        if w=="sabbattha":continue
        if w in nums:
            assert pending
            a.extend([[k,nums[w]] for k in pending]);pending=[]
        else:pending.append(w)
    assert not pending and len(dict(a))==len(a)
    return a
for r in p["pairs"]:
    a,b=parse(r["i"],r["skip"]),parse(r["j"],r["skip"])
    assert a==r["a"] and b==r["b"]
    assert [z for z in b if dict(a).get(z[0])!=z[1]]==r["changed"]
    assert [k for k,n in a if k not in dict(b)]==r["omitted"]
assert [[len(r["a"]),len(r["b"]),len(r["changed"]),len(r["omitted"])] for r in p["pairs"]]==[[23,23,22,0],[20,10,7,10],[15,7,6,8],[21,21,20,0]]
for r in p["anchors"]:assert all(t in row(r["i"]) for t in r["tokens"])
assert [i for i in range(121,124) if "hetupaccayā" in row(f"{i}.1")]==p["visible_headers"]["positive"]
assert [i for i in range(127,129) if "nahetupaccayā" in row(f"{i}.1")]==p["visible_headers"]["negative"]
assert p["canon"]=={"books":5,"chapters":94,"lanes":12}
assert all(p[k] is None for k in ("cst_new_collation","original_reading","empirical_causality","scm_communication_evidence"))
print("R206 T11 positive/negative/mixed/reverse: 23/10/7/21 labels; 22/7/6/20 common changes; 0/10/8/0 omissions.")
