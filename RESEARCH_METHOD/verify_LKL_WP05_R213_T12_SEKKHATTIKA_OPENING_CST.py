#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R213_T12_SEKKHATTIKA_OPENING_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
assert all(matches) and len(matches)==p["normalized_matches"]==17
assert all(f'n="{n}"' in paras[i-1] for n,i in [(1,2137),(2,2140),(3,2143),(4,2147),(5,2154),(6,2158)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
assert x["patthana1.12:0.3"].strip()==p["title"] and p["cst_chapter"] in paras[2131]
y=json.loads(read(s["t11"],s["t11_blob"]))
nums={"nava":9,"tīṇi":3,"ekaṁ":1,"dve":2}
def parse(z):
    a=[];pending=[]
    for w in re.sub(r"[,\.]","",z.split(" (")[0]).split():
        if w in nums:
            a.extend([[k,nums[w]] for k in pending]);pending=[]
        else:pending.append(w)
    assert not pending and len(dict(a))==len(a)
    return a
vectors=[parse(y["patthana1.11:19.1"]),parse(x["patthana1.12:17.1"])]
assert vectors==p["positive_vectors"]
assert [len(v) for v in vectors]==[23,23] and [sum(n for _,n in v) for v in vectors]==[139,146]
assert [k for (k,n),(j,m) in zip(*vectors) if n!=m]==["āsevane","vipāke"]
assert "paṭisandhi natthi" in x["patthana1.12:10.1"]
assert "paṭisandhikkhaṇe" in x["patthana1.12:7.1"]
assert "<note>" in paras[2137]
assert len([i for i,j in p["pairs"] if 1<=i<=9])==p["root_displayed"]==9
print("R213: actual T12 Sekkhattika title, 17/17 normalized matches and 2/23 changed counts.")
