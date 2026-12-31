#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R231_T13_PARITTATTIKA_PANHA_SUCCESSION_COARISING_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
assert all(matches) and len(matches)==p["normalized_matches"]==28
for i,j,old,new in p["prior_variants"]:
    assert old in paras[j-1] and norm(x[f"patthana1.13:{i}"])==norm(paras[j-1].replace(old,new,1))
assert "53asaññasattānaṃ" in paras[2589]
assert norm(x["patthana1.13:111.1"])==norm(paras[2589].replace("53asaññasattānaṃ","asaññasattānaṃ",1))
assert all(f'n="{n}"' in paras[i-1] for n,i in [(61,2695),(62,2698),(63,2701),(64,2706),(65,2708),(66,2711),(67,2714),(68,2718)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
assert x["patthana1.13:0.3"].strip()==p["title"] and p["cst_chapter"] in paras[2441]
prior=json.loads(read(s["t12"],s["t12_blob"]))
assert prior["patthana1.12:0.3"].strip()=="1.12. Sekkhattika" and "11. Sekkhattikaṃ" in paras[2131]
groups=[[x[f"patthana1.13:{i}.1"] for i in range(a,b+1)] for a,b in [(180,188),(190,200),(201,207)]]
assert [len(g) for g in groups]==p["visible"]==[9,11,7]
assert [sum("paṭisandhikkhaṇe" in z.lower() for z in g) for g in groups]==p["paṭisandhi_explicit"]==[0,7,6]
assert [sum("rūpānaṁ" in z for z in g) for g in groups]==p["rupa_plural_genitive"]==[0,7,0]
heads=[[re.split(r" (?:anantara|sahajāta|aññamañña)paccayena",z)[0] for z in g] for g in groups]
assert len(set(heads[0]))==9 and len(set(heads[1]))==11 and len(set(heads[2]))==7
assert set(heads[2])<set(heads[1])
assert "Samanantarapaccayaṁ anantarapaccayasadisaṁ" in x["patthana1.13:189.1"]
assert "cuticittaṁ" in x["patthana1.13:181.1"] and "upapatticittassa" in x["patthana1.13:181.1"]
assert "cuticittaṁ" in x["patthana1.13:184.1"] and "upapatticittassa" in x["patthana1.13:184.1"]
print("R231: 28 exact normalized readings; succession/co-arising/mutuality 9/11/7; lexical counts not physical evidence.")
