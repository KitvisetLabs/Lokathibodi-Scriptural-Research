#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R229_T13_PARITTATTIKA_SAMSATTHA_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
assert sum(matches)==p["normalized_matches"]==31 and len(matches)==33
assert [pair for pair,match in zip(p["pairs"],matches) if not match]==[["158.1",2663],["160.1",2666]]
for i,j,old,new in p["variants"]:
    assert old in paras[j-1] and norm(x[f"patthana1.13:{i}"])==norm(paras[j-1].replace(old,new,1))
assert "53asaññasattānaṃ" in paras[2589]
assert norm(x["patthana1.13:111.1"])==norm(paras[2589].replace("53asaññasattānaṃ","asaññasattānaṃ",1))
assert all(f'n="{n}"' in paras[i-1] for n,i in [(42,2621),(43,2625),(44,2628),(45,2633),(46,2635),(47,2639),(48,2643),(49,2647),(50,2651),(51,2655),(52,2660),(53,2663),(54,2666)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
assert x["patthana1.13:0.3"].strip()==p["title"] and p["cst_chapter"] in paras[2441]
prior=json.loads(read(s["t12"],s["t12_blob"]))
assert prior["patthana1.12:0.3"].strip()=="1.12. Sekkhattika" and "11. Sekkhattikaṃ" in paras[2131]
nums={"ekaṁ":1,"tīṇi":3}
def parse(z,skip):
    a=[];pending=[]
    for w in re.sub(r"[,\.]","",z.split(" (")[0]).split()[skip:]:
        if w=="…pe…":continue
        if w in nums:
            a.extend([[k,nums[w]] for k in pending]);pending=[]
        else:pending.append(w)
    assert not pending and len(dict(a))==len(a)
    return a
v=[parse(x[f"patthana1.13:{i}.1"],skip) for i,skip in [(135,0),(156,0),(158,1),(160,1)]]
assert [[n for _,n in a] for a in v]==p["vectors"]
assert [len(a) for a in v]==[4,10,7,3] and [sum(n for _,n in a) for a in v]==[12,24,21,3]
assert "…pe…" in x["patthana1.13:135.1"] and "…pe…" in x["patthana1.13:160.1"]
assert x["patthana1.13:134.1"].count("paṭisandhi natthi")==2
assert "vipākopi paṭisandhipi natthi" in x["patthana1.13:134.1"]
assert "saṁsaṭṭhavārasadiso" in x["patthana1.13:162.1"]
print("R229: 31/33 normalized exact; two retained word variants; summary 4/10/7/3 visible labels.")
