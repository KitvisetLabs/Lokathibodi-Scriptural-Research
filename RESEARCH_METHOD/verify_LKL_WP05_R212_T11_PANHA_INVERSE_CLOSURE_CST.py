#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R212_T11_PANHA_INVERSE_CLOSURE_CST.json").read_text(encoding="utf-8"));s=p["source"]
def read(url,blob):
    for attempt in range(5):
        try:
            with urlopen(url,timeout=30) as f: raw=f.read()
            break
        except HTTPError as e:
            if e.code not in (429,500,502,503,504) or attempt==4: raise
        except (URLError,TimeoutError):
            if attempt==4: raise
        sleep(2**attempt)
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==blob
    return raw
x=json.loads(read(s["bilara"],s["bilara_blob"])); raw=read(s["cst"],s["cst_blob"]);assert len(raw)==s["cst_bytes"]
paras=re.findall(r"<p\b[^>]*>[\s\S]*?</p>",raw.decode("utf-16"))
def norm(z):
    z=re.sub(r"<note>[\s\S]*?</note>","",z)
    z=re.sub(r'<hi rend="paranum">.*?</hi><hi rend="dot">.*?</hi>',"",z)
    z=re.sub(r"<[^>]+>","",z)
    z=re.sub(r"\(\d+\)\s*$","",z)
    return re.sub(r"[\s.,—–…()]","",z.replace("ṃ","ṁ")).lower()
matches=[]
for i,j in p["pairs"]:
    matches.append(norm(x[f"patthana1.11:{i}.1"])==norm(paras[j-1]))
assert all(matches) and len(matches)==p["normalized_matches"]==19
assert all(f'n="{n}"' in paras[i-1] for n,i in [(69,2103),(70,2107),(71,2111),(72,2114),(73,2121),(74,2125),(75,2129)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
nums={"satta":7,"dasa":10,"cha":6,"nava":9,"tīṇi":3,"terasa":13,"ekaṁ":1,"pañca":5,"pannarasa":15,"ekādasa":11,"cuddasa":14}
def parse(i,skip):
    a=[];pending=[]
    for w in re.sub(r"[,\.]","",x[f"patthana1.11:{i}.1"].split(" (")[0]).split()[skip:]:
        if w in nums:
            a.extend([[k,nums[w]] for k in pending]);pending=[]
        else:pending.append(w)
    assert not pending and len(dict(a))==len(a)
    return a
for v in p["vectors"]:assert parse(v["i"],v["skip"])==v["arr"]
vectors=[v["arr"] for v in p["vectors"]]
assert [len(v) for v in vectors]==[24,24,19,23]
assert [sum(n for _,n in v) for v in vectors]==[161,323,121,154]
assert vectors[0][1:]==vectors[3]
assert len([i for i,j in p["pairs"] if 211<=i<=225])==p["visible_inverse"]==15
assert "niṭṭhita" in x[f"patthana1.11:{p['source_closure']}.1"]
print("R212: 19/19 normalized matches, explicit T11 closure, 24/24/19/23 named count vectors.")
