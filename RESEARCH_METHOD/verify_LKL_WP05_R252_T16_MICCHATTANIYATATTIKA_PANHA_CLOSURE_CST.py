#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R252_T16_MICCHATTANIYATATTIKA_PANHA_CLOSURE_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
    matches.append(norm(x[f"patthana1.16:{i}"])==norm(paras[j-1]))
assert all(matches) and len(matches)==p["normalized_matches"]==20
for i,j,a,b in p["variants"]:
    assert a in paras[j-1] and norm(x[f"patthana1.16:{i}"])==norm(paras[j-1].replace(a,b,1))
t15=json.loads(read(s["t15"],s["t15_blob"]))
t14=json.loads(read(s["t14"],s["t14_blob"]))
i,j,a,b=p["t15_variant"]; assert a in paras[j-1] and norm(t15[f"patthana1.15:{i}"])==norm(paras[j-1].replace(a,b,1))
i,j,a,b=p["t14_variant"]; assert a in paras[j-1] and norm(t14[f"patthana1.14:{i}"])==norm(paras[j-1].replace(a,b,1))
t13=json.loads(read(s["t13"],s["t13_blob"]))
for i,j,old,new in p["prior_variants"]:
    assert old in paras[j-1] and norm(t13[f"patthana1.13:{i}"])==norm(paras[j-1].replace(old,new,1))
assert "53asaññasattānaṃ" in paras[2589]
assert norm(t13["patthana1.13:111.1"])==norm(paras[2589].replace("53asaññasattānaṃ","asaññasattānaṃ",1))
assert all(f'n="{n}"' in paras[i-1] for n,i in [(59,3213),(60,3219),(61,3228),(62,3232),(63,3236)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
assert x["patthana1.16:0.3"].strip()==p["title"] and p["cst_chapter"] in paras[2983]
assert t15["patthana1.15:0.3"].strip()=="1.15. Hīnattika" and "14. Hīnattikaṃ" in paras[2969]
assert t14["patthana1.14:0.3"].strip()=="1.14. Parittārammaṇattika" and "13. Parittārammaṇattikaṃ" in paras[2826]
assert t13["patthana1.13:0.3"].strip()=="1.13. Parittattika" and "12. Parittattikaṃ" in paras[2441]
prior=json.loads(read(s["t12"],s["t12_blob"]))
assert prior["patthana1.12:0.3"].strip()=="1.12. Sekkhattika" and "11. Sekkhattikaṃ" in paras[2131]
nums={"terasa":13,"nava":9,"ekādasa":11,"satta":7,"tīṇi":3,"pañca":5,"aṭṭha":8,"ekaṁ":1}
def parse(i,skip):
    a=[];pending=[]
    for w in re.sub(r"[,\.]","",x[f"patthana1.16:{i}.1"].split(" (")[0]).split()[skip:]:
        if w=="…pe…":continue
        if w in nums:a.extend([[k,nums[w]] for k in pending]);pending=[]
        else:pending.append(w)
    assert not pending and len(a)==len(dict(a))
    return a
v=[parse(i,k) for i,k in [(161,0),(163,1),(165,1),(146,0)]]
assert v==p["vectors"] and [len(a) for a in v]==[22,11,23,24] and [sum(n for _,n in a) for a in v]==[250,65,144,151]
assert all(dict(v[3])[k]==n for k,n in v[2])
assert set(dict(v[3]))-set(dict(v[2]))=={"Hetuyā"}
assert all("…pe…" in x[f"patthana1.16:{i}.1"] for i in (161,163))
assert "Micchattaniyatattikaṁ niṭṭhitaṁ" in x["patthana1.16:167.1"]
assert "16. Maggārammaṇattikaṃ" in paras[3238]
i,j,a,b=p["markup"];assert re.findall(r"<b>(.*?)</b>",x[f"patthana1.16:{i}"])==[a]
assert re.findall(r'<hi rend="bold">(.*?)</hi>',paras[j-1])==[b]
i,j,a,b=p["prior_markup"];assert re.findall(r"<b>(.*?)</b>",t13[f"patthana1.13:{i}"])==[a]
assert re.findall(r'<hi rend="bold">(.*?)</hi>',paras[j-1])==[b]
print("R252: 20 exact normalized readings, visible vectors22/11/23 totals250/65/144; T16 closed.")
