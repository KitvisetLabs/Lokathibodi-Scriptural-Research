#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R221_T12_SEKKHATTIKA_PANHA_KAMMA_DISSOCIATION_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
assert all(matches) and len(matches)==p["normalized_matches"]==17
assert all(f'n="{n}"' in paras[i-1] for n,i in [(59,2378),(60,2382),(61,2385),(62,2387),(63,2391),(64,2393)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
assert x["patthana1.12:0.3"].strip()==p["title"] and p["cst_chapter"] in paras[2131]
y=json.loads(read(s["t11"],s["t11_blob"]))
assert re.sub(r"<[^>]+>","",paras[2392]).endswith("(1).")
assert p["annotation_difference_segment"]==174 and p["strict_preceding_normalizer_matches"]==16
assert [i for i in range(162,170) if "<b>Sahajātā</b>" in x[f"patthana1.12:{i}.1"] and "<b>Nānākkhaṇikā</b>" in x[f"patthana1.12:{i}.1"]]==[162,169]
assert "paṭisandhikkhaṇe" in x["patthana1.12:172.1"]
assert "Sekkhasadisa" in x["patthana1.12:175.1"]
assert p["visible"]=={"kamma":8,"resultant":3,"bridge":1,"dissociation":5}
print("R221: 17/17 matches after narrowly normalizing terminal CST count punctuation; no lexical variant claim.")
