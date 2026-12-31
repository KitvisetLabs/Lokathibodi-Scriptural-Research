#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R222_T12_SEKKHATTIKA_PANHA_PRESENCE_SUMMARY_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
    matches.append(norm(x[f"patthana1.12:{i}.1"])==norm(paras[j-1]))
assert all(matches) and len(matches)==p["normalized_matches"]==11
assert all(f'n="{n}"' in paras[i-1] for n,i in [(65,2399),(66,2403),(67,2406),(68,2411)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
assert x["patthana1.12:0.3"].strip()==p["title"] and p["cst_chapter"] in paras[2131]
y=json.loads(read(s["t11"],s["t11_blob"]))
nums={"satta":7,"pañca":5,"nava":9,"aṭṭha":8,"tīṇi":3,"terasa":13,"dve":2,"dasa":10,"cha":6,"ekaṁ":1}
def parse(z):
    a=[];pending=[]
    for w in re.sub(r"[,\.]","",z.split(" (")[0]).split():
        if w in nums:
            a.extend([[k,nums[w]] for k in pending]);pending=[]
        else:pending.append(w)
    assert not pending and len(dict(a))==len(a)
    return a
v=[parse(y["patthana1.11:209.1"]),parse(x["patthana1.12:189.1"])]
assert v==p["vectors"] and [len(a) for a in v]==[24,24] and [sum(n for _,n in a) for a in v]==[161,171]
assert [k for (k,n),(j,m) in zip(*v) if n!=m]==["ārammaṇe","adhipatiyā","anantare","samanantare","upanissaye","āsevane","kamme","vipāke","natthiyā","vigate"]
labels=p["repeated_marked_labels"]
assert re.findall(r"<b>(.*?)</b>",x["patthana1.12:187.1"])==labels
assert re.findall(r'<hi rend="bold">(.*?)</hi>',paras[2406])==labels
assert re.findall(r"<b>(.*?)</b>",y["patthana1.11:207.1"])==labels
assert p["presence_visible"]==10 and dict(v[1])["atthiyā"]==p["presence_declared"]==13
print("R222: 11/11 matches, repeated labels retained across two triads and count changes10/24.")
