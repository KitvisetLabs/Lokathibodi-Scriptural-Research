#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R226_T13_PARITTATTIKA_NEGATIVE_CLOSURE_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
assert all(matches) and len(matches)==p["normalized_matches"]==30
assert all(f'n="{n}"' in paras[i-1] for n,i in [(18,2517),(19,2520),(20,2522),(21,2525),(22,2530),(23,2534),(24,2544),(25,2549),(26,2552),(27,2555)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
assert x["patthana1.13:0.3"].strip()==p["title"] and p["cst_chapter"] in paras[2441]
prior=json.loads(read(s["t12"],s["t12_blob"]))
assert prior["patthana1.12:0.3"].strip()=="1.12. Sekkhattika" and "11. Sekkhattikaṃ" in paras[2131]
g=p["grouped_paragraph"]; split=paras[g["cst"]-1].split(g["separator"])
assert len(split)==2 and all(norm(x[f"patthana1.13:{i}.1"])==norm(z) for i,z in zip(g["segments"],split))
assert len(matches)+len(split)==p["logical_matches"]==32
nums={"ekaṁ":1,"pañca":5,"dasa":10,"dvādasa":12,"terasa":13,"tīṇi":3,"nava":9,"satta":7,"dve":2}
def parse(z,skip):
    a=[];pending=[]
    for w in re.sub(r"[,\.]","",z.split(" (")[0]).split()[skip:]:
        if w=="…pe…":continue
        if w in nums:
            a.extend([[k,nums[w]] for k in pending]);pending=[]
        else:pending.append(w)
    assert not pending and len(dict(a))==len(a)
    return a
for v in p["vectors"]:assert parse(x[f"patthana1.13:{v['i']}.1"],v["skip"])==v["a"]
for v in p["prior_vectors"]:assert parse(prior[f"patthana1.12:{v['i']}.1"],v["skip"])==v["a"]
a=[v["a"] for v in p["prior_vectors"]];b=[v["a"] for v in p["vectors"]]
assert [len(v) for v in b]==[20,15,4] and [sum(n for _,n in v) for v in b]==[108,103,4]
assert [sum(u[1]!=v[1] for u,v in zip(i,j)) for i,j in zip(a,b)]==[6,6]
assert "…pe…" in x["patthana1.13:90.1"]
assert "Sahajātavāropi" in x["patthana1.13:92.1"]
print("R226: 30 direct +2 grouped matches, explicit reverse abbreviation, no inferred expansion.")
