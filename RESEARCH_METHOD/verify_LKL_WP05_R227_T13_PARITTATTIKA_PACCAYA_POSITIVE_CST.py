#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R227_T13_PARITTATTIKA_PACCAYA_POSITIVE_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
assert all(matches) and len(matches)==p["normalized_matches"]==16
assert all(f'n="{n}"' in paras[i-1] for n,i in [(28,2564),(29,2569),(30,2573),(31,2578),(32,2581)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
assert x["patthana1.13:0.3"].strip()==p["title"] and p["cst_chapter"] in paras[2441]
prior=json.loads(read(s["t12"],s["t12_blob"]))
assert prior["patthana1.12:0.3"].strip()=="1.12. Sekkhattika" and "11. Sekkhattikaṃ" in paras[2131]
nums={"terasa":13,"pañca":5,"nava":9,"satta":7,"tīṇi":3,"sattarasa":17,"cattāri":4}
def parse(z):
    a=[]; pending=[]
    for w in re.sub(r"[,\.]","",z.split(" (")[0]).split():
        if w in nums:
            a.extend([[k,nums[w]] for k in pending]);pending=[]
        else:pending.append(w)
    assert not pending and len(dict(a))==len(a)
    return a
v=[parse(x["patthana1.13:107.1"]),parse(x["patthana1.13:29.1"]),parse(prior["patthana1.12:73.1"])]
assert v==p["vectors"] and [len(a) for a in v]==[23,23,23]
assert [sum(n for _,n in a) for a in v]==[293,213,288]
assert [sum(a[1]!=b[1] for a,b in zip(v[0],w)) for w in v[1:]]==[23,2]
assert p["root_visible"]==13 and p["root_declared"]==v[0][0][1]==17
assert p["object_visible"]==1 and p["object_declared"]==v[0][1][1]==7
assert "avasesā cha pañhā" in x["patthana1.13:106.1"] and "satta kātabbā" in x["patthana1.13:106.1"]
assert "paṭisandhi natthi" in x["patthana1.13:106.1"] and "sattarasa pañhā paripuṇṇā" in x["patthana1.13:106.1"]
print("R227: 16 exact normalized electronic comparisons; visible 13/17 and 1/7; 23 printed labels sums 293/213/288; no physical efficacy.")
