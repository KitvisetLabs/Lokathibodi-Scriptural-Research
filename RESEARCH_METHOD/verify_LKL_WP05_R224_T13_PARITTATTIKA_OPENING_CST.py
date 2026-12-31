#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R224_T13_PARITTATTIKA_OPENING_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
    z=re.sub(r"\(\d+\)\.?\s*$","",z)
    return re.sub(r"[\s.,—–…()]","",z.replace("ṃ","ṁ")).lower()
matches=[]
for i,j in p["pairs"]:
    matches.append(norm(x[f"patthana1.13:{i}.1"])==norm(paras[j-1]))
assert all(matches) and len(matches)==p["normalized_matches"]==29
assert all(f'n="{n}"' in paras[i-1] for n,i in [(1,2447),(2,2450),(3,2453),(4,2456),(5,2461),(6,2467),(7,2474),(8,2477),(9,2480)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
assert x["patthana1.12:0.3"].strip()==p["title"] and p["cst_chapter"] in paras[2131]
y=json.loads(read(s["t11"],s["t11_blob"]))
assert x["patthana1.13:0.3"].strip()==p["title"] and p["cst_chapter"] in paras[2441]
prior=json.loads(read(s["t12"],s["t12_blob"]))
nums={"nava":9,"tīṇi":3,"dve":2,"terasa":13,"pañca":5,"satta":7}
def parse(z):
    a=[];pending=[]
    for w in re.sub(r"[,\.]","",z.split(" (")[0]).split():
        if w in nums:
            a.extend([[k,nums[w]] for k in pending]);pending=[]
        else:pending.append(w)
    assert not pending and len(dict(a))==len(a)
    return a
v=[parse(x["patthana1.13:29.1"]),parse(prior["patthana1.12:17.1"])]
assert v==p["vectors"] and [len(a) for a in v]==[23,23] and [sum(n for _,n in a) for a in v]==[213,146]
assert sum(a[1]!=b[1] for a,b in zip(*v))==21
assert [i for i in range(1,14) if "paṭisandhikkhaṇe" in x[f"patthana1.13:{i}.1"].lower()]==[1,2,3,4,5,6,11,12,13]
assert p["visible"]=={"root":13,"object":5,"predominance":9}
print("R224: T13 actual title, 29/29 matches, root13/object5/predominance9; 21/23 changed count labels.")
