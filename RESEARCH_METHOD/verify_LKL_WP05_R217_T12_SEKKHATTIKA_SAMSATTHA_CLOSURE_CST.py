#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R217_T12_SEKKHATTIKA_SAMSATTHA_CLOSURE_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
assert all(matches) and len(matches)==p["normalized_matches"]==14
assert all(f'n="{n}"' in paras[i-1] for n,i in [(33,2287),(34,2291),(35,2294),(36,2299),(37,2301),(38,2305),(39,2308),(40,2311),(41,2314)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
assert x["patthana1.12:0.3"].strip()==p["title"] and p["cst_chapter"] in paras[2131]
y=json.loads(read(s["t11"],s["t11_blob"]))
nums={"ekaṁ":1,"tīṇi":3,"dve":2}
def parse(z,skip):
    a=[];pending=[]
    for w in re.sub(r"[,\.]","",z.split(" (")[0]).split()[skip:]:
        if w=="…pe…":continue
        if w in nums:
            a.extend([[k,nums[w]] for k in pending]);pending=[]
        else:pending.append(w)
    assert not pending and len(dict(a))==len(a)
    return a
for v in p["vectors"]:assert parse(x[f"patthana1.12:{v['i']}.1"],v["skip"])==v["a"]
v=[r["a"] for r in p["vectors"]]
assert [len(z) for z in v]==[13,10,7,21] and [sum(n for _,n in z) for z in v]==[38,22,19,21]
assert all(dict(v[1])[k]==n for k,n in v[2])
assert "…pe…" in x["patthana1.12:103.1"] and p["positive_abbreviated"] is True
assert all(n==1 for _,n in v[3])
assert "paṭisandhikkhaṇe" in x["patthana1.12:101.1"] and "ahetukapaṭisandhikkhaṇe" in x["patthana1.12:105.1"]
assert "Sampayuttavāro" in x["patthana1.12:116.1"]
print("R217: 14/14 matches, positive abbreviation13 printed, count vectors13/10/7/21; closure textual.")
