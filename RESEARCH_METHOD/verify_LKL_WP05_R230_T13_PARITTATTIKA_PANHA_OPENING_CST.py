#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R230_T13_PARITTATTIKA_PANHA_OPENING_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
assert sum(matches)==p["normalized_matches"]==16 and len(matches)==17
assert [pair for pair,match in zip(p["pairs"],matches) if not match]==[["169.1",2682]]
for i,j,old,new in [p["variant"],*p["prior_variants"]]:
    assert old in paras[j-1] and norm(x[f"patthana1.13:{i}"])==norm(paras[j-1].replace(old,new,1))
assert "53asaññasattānaṃ" in paras[2589]
assert norm(x["patthana1.13:111.1"])==norm(paras[2589].replace("53asaññasattānaṃ","asaññasattānaṃ",1))
assert all(f'n="{n}"' in paras[i-1] for n,i in [(55,2675),(56,2679),(57,2681),(58,2683),(59,2687),(60,2691)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
assert x["patthana1.13:0.3"].strip()==p["title"] and p["cst_chapter"] in paras[2441]
prior=json.loads(read(s["t12"],s["t12_blob"]))
assert prior["patthana1.12:0.3"].strip()=="1.12. Sekkhattika" and "11. Sekkhattikaṃ" in paras[2131]
a=[];b=[]
for i in range(173,180):
    aa=re.findall(r"<b>(.*?)</b>",x[f"patthana1.13:{i}.1"])
    bb=re.findall(r'<hi rend="bold">(.*?)</hi>',paras[2686+i-173])
    assert aa==bb
    a.append(len(aa))
    b.append(aa)
assert a==p["bold_labels"]==[2,1,2,1,2,2,1]
assert sum("Ārammaṇādhipati" in s for s in b)==4 and sum("Sahajātādhipati" in s for s in b)==7
assert p["visible"]=={"root":3,"object":7,"predominance":7}
assert "Pavattipaṭisandhi kātabbā" in x["patthana1.13:164.1"]
assert "dibbena cakkhunā" in x["patthana1.13:167.1"] and "dibbāya sotadhātuyā" in x["patthana1.13:167.1"]
assert "cetopariyañāṇena" in x["patthana1.13:167.1"] and "cetopariyañāṇena" in x["patthana1.13:172.1"]
print("R230: 16/17 normalized exact, one retained spelling variant; 4 dual bold and 3 co-arising-only headings.")
