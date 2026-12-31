#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R235_T13_PARITTATTIKA_PANHA_CLOSURE_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
assert all(matches) and len(matches)==p["normalized_matches"]==22
for i,j,old,new in p["prior_variants"]:
    assert old in paras[j-1] and norm(x[f"patthana1.13:{i}"])==norm(paras[j-1].replace(old,new,1))
assert "53asaññasattānaṃ" in paras[2589]
assert norm(x["patthana1.13:111.1"])==norm(paras[2589].replace("53asaññasattānaṃ","asaññasattānaṃ",1))
assert all(f'n="{n}"' in paras[i-1] for n,i in [(88,2799),(89,2806),(90,2816),(91,2820),(92,2824)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
assert x["patthana1.13:0.3"].strip()==p["title"] and p["cst_chapter"] in paras[2441]
prior=json.loads(read(s["t12"],s["t12_blob"]))
assert prior["patthana1.12:0.3"].strip()=="1.12. Sekkhattika" and "11. Sekkhattikaṃ" in paras[2131]
nums={"pannarasa":15,"dvādasa":12,"cuddasa":14,"dasa":10,"satta":7,"tīṇi":3,"nava":9,"ekādasa":11,"terasa":13,"cattāri":4,"pañca":5}
def parse(i,skip):
    a=[];pending=[]
    for w in re.sub(r"[,\.]","",x[f"patthana1.13:{i}.1"].split(" (")[0]).split()[skip:]:
        if w=="…pe…":continue
        if w in nums:
            a.extend([[k,nums[w]] for k in pending]);pending=[]
        else:pending.append(w)
    assert not pending and len(dict(a))==len(a)
    return a
v=[parse(i,skip) for i,skip in [(285,0),(287,1),(289,1)]]
assert v==p["vectors"] and [len(a) for a in v]==[19,12,19]
assert [sum(n for _,n in a) for a in v]==[256,72,148]
base=parse(268,0);assert base==p["positive_vector"] and len(base)==24
assert all(dict(base)[k]==n for k,n in v[2])
assert set(dict(base))-set(dict(v[2]))=={"Hetuyā","vipāke","āhāre","indriye","jhāne"}
assert all("…pe…" in x[f"patthana1.13:{i}.1"] for i in (285,287,289))
assert "(…)" in x["patthana1.13:277.1"]
assert "Parittattikaṁ niṭṭhitaṁ" in x["patthana1.13:291.1"]
assert "13. Parittārammaṇattikaṃ" in paras[2826]
i,j,a,b=p["prior_markup"]
assert re.findall(r"<b>(.*?)</b>",x[f"patthana1.13:{i}"])==[a]
assert re.findall(r'<hi rend="bold">(.*?)</hi>',paras[j-1])==[b]
print("R235: 22 exact normalized readings; three abbreviated vectors 19/12/19 labels totals256/72/148; T13 closure.")
