#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R228_T13_PARITTATTIKA_PACCAYA_NEGATIVE_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
    matches.append(norm(x[f"patthana1.13:{i}"])==norm(paras[j-1]))
assert sum(matches)==p["normalized_matches"]==22 and len(matches)==23
assert [pair for pair,match in zip(p["pairs"],matches) if not match]==[["111.1",2590]]
assert "53asaññasattānaṃ" in paras[2589]
assert norm(x["patthana1.13:111.1"])==norm(paras[2589].replace("53asaññasattānaṃ","asaññasattānaṃ",1))
assert all(f'n="{n}"' in paras[i-1] for n,i in [(33,2586),(34,2588),(35,2590),(36,2594),(37,2598),(38,2603),(39,2606),(40,2609),(41,2612)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
assert x["patthana1.13:0.3"].strip()==p["title"] and p["cst_chapter"] in paras[2441]
prior=json.loads(read(s["t12"],s["t12_blob"]))
assert prior["patthana1.12:0.3"].strip()=="1.12. Sekkhattika" and "11. Sekkhattikaṃ" in paras[2131]
nums={"ekaṁ":1,"pañca":5,"dvādasa":12,"sattarasa":17,"satta":7,"tīṇi":3,"dasa":10,"terasa":13,"nava":9}
def parse(z,skip):
    a=[];pending=[]
    for w in re.sub(r"[,\.]","",z.split(" (")[0]).split()[skip:]:
        if w=="…pe…":continue
        if w in nums:
            a.extend([[k,nums[w]] for k in pending]);pending=[]
        else:pending.append(w)
    assert not pending and len(dict(a))==len(a)
    return a
v=[parse(x[f"patthana1.13:{i}.1"],k%2) for k,i in enumerate([124,126,86,88])]
assert v==p["vectors"] and [len(a) for a in v]==[20,15,20,15]
assert [sum(n for _,n in a) for a in v]==[130,125,108,103]
assert [sum(a[1]!=b[1] for a,b in zip(v[i],v[i+2])) for i in range(2)]==[5,5]
assert p["predominance_declared"]==v[0][2][1]==12 and "Pañca" in x["patthana1.13:110.1"]
assert "paṭisandhivipākopi natthi" in x["patthana1.13:123.1"] and "…pe…" in x["patthana1.13:128.1"]
assert "paccayavārasadiso" in x["patthana1.13:130.1"]
print("R228: 22/23 normalized exact, one retained literal 53 variant; negative vectors 130/125 vs 108/103.")
