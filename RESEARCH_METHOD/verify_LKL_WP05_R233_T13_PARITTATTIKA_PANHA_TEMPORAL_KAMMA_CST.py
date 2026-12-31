#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R233_T13_PARITTATTIKA_PANHA_TEMPORAL_KAMMA_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
assert all(matches) and len(matches)==p["normalized_matches"]==20
for i,j,old,new in p["prior_variants"]:
    assert old in paras[j-1] and norm(x[f"patthana1.13:{i}"])==norm(paras[j-1].replace(old,new,1))
assert "53asaññasattānaṃ" in paras[2589]
assert norm(x["patthana1.13:111.1"])==norm(paras[2589].replace("53asaññasattānaṃ","asaññasattānaṃ",1))
assert all(f'n="{n}"' in paras[i-1] for n,i in [(75,2750),(76,2754),(77,2758),(78,2763),(79,2767),(80,2771)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
assert x["patthana1.13:0.3"].strip()==p["title"] and p["cst_chapter"] in paras[2441]
prior=json.loads(read(s["t12"],s["t12_blob"]))
assert prior["patthana1.12:0.3"].strip()=="1.12. Sekkhattika" and "11. Sekkhattikaṃ" in paras[2131]
groups=[[x[f"patthana1.13:{i}.1"] for i in range(a,b+1)] for a,b in [(230,232),(233,235),(236,239),(240,246),(247,249)]]
assert [len(g) for g in groups]==p["visible"]==[3,3,4,7,3]
bold={}
for i,j in p["pairs"]:
    a=re.findall(r"<b>(.*?)</b>",x[f"patthana1.13:{i}"])
    b=re.findall(r'<hi rend="bold">(.*?)</hi>',paras[j-1])
    assert a==[z.replace("ṃ","ṁ") for z in b]
    bold[int(i.split(".")[0])]=len(a)
assert [bold[i] for i in range(230,233)]==p["purejata_bold"]==[2,2,1]
assert [bold[i] for i in range(240,247)]==p["kamma_bold"]==[2,2,2,2,2,0,0]
assert "dibbena cakkhunā" in x["patthana1.13:231.1"] and "dibbāya sotadhātuyā" in x["patthana1.13:231.1"]
assert all("purejātassa imassa kāyassa" in z for z in groups[1])
assert "Tisso pañhā, pavattipaṭisandhi kātabbā" in x["patthana1.13:248.1"]
assert "Pavattimeva" in x["patthana1.13:249.1"]
print("R233: 20 exact normalized electronic readings; visible groups 3/3/4/7/3, bold scope 2/2/1 and 2/2/2/2/2/0/0.")
