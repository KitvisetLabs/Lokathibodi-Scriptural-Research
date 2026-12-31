#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R214_T12_SEKKHATTIKA_NEGATIVE_CLOSURE_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
    matches.append(norm(x[f"patthana1.12:{i}.1"])==norm(paras[j-1]))
assert all(matches) and len(matches)==p["normalized_matches"]==28
assert all(f'n="{n}"' in paras[i-1] for n,i in [(7,2163),(8,2165),(9,2171),(10,2174),(11,2180),(12,2183),(13,2186),(14,2188),(15,2196),(16,2200),(17,2204)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
assert x["patthana1.12:0.3"].strip()==p["title"] and p["cst_chapter"] in paras[2131]
y=json.loads(read(s["t11"],s["t11_blob"]))
nums={"ekaṁ":1,"pañca":5,"tīṇi":3,"satta":7,"nava":9,"dve":2,"cha":6}
def parse(z,skip):
    a=[];pending=[]
    for w in re.sub(r"[,\.]","",z.split(" (")[0]).split()[skip:]:
        if w in nums:
            a.extend([[k,nums[w]] for k in pending]);pending=[]
        else:pending.append(w)
    assert not pending and len(dict(a))==len(a)
    return a
for v in p["vectors"]:assert parse(x[f"patthana1.12:{v['i']}.1"],v["skip"])==v["a"]
for v in p["prior_vectors"]:assert parse(y[f"patthana1.11:{v['i']}.1"],v["skip"])==v["a"]
a=[v["a"] for v in p["prior_vectors"]];b=[v["a"] for v in p["vectors"]]
assert [len(v) for v in b]==[20,15,21] and [sum(n for _,n in v) for v in b]==[83,78,21]
assert [sum(u[1]!=v[1] for u,v in zip(i,j)) for i,j in zip(a,b)]==[5,4,19]
assert all([k for k,n in i]==[k for k,n in j] for i,j in zip(a,b))
assert all(n==1 for k,n in b[2])
assert "ahetukapaṭisandhikkhaṇe" in x["patthana1.12:19.1"] and "paṭisandhi natthi" in x["patthana1.12:36.1"]
assert "Sahajātavāro" in x["patthana1.12:49.1"]
print("R214: 28/28 normalized T12 matches, negative and mixed vectors change5/4/19; local scope and closure.")
