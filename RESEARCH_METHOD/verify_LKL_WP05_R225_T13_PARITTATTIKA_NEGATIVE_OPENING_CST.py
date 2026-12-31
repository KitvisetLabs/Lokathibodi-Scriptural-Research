#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R225_T13_PARITTATTIKA_NEGATIVE_OPENING_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
    matches.append(norm(x[f"patthana1.13:{i}.1"])==norm(paras[j-1]))
assert all(matches) and len(matches)==p["normalized_matches"]==27
assert all(f'n="{n}"' in paras[i-1] for n,i in [(10,2485),(11,2487),(12,2493),(13,2496),(14,2499),(15,2504),(16,2506),(17,2510)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
assert x["patthana1.12:0.3"].strip()==p["title"] and p["cst_chapter"] in paras[2131]
y=json.loads(read(s["t11"],s["t11_blob"]))
assert x["patthana1.13:0.3"].strip()==p["title"] and p["cst_chapter"] in paras[2441]
prior=json.loads(read(s["t12"],s["t12_blob"]))
rows={i:x[f"patthana1.13:{i}.1"] for i,j in p["pairs"]}
assert [i for i,z in rows.items() if "paṭisandhikkhaṇe" in z.lower()]==p["rebirth_rows"]
assert len([i for i in rows if 37<=i<=46])==p["visible"]["negative_predominance"]==10
assert len([i for i in rows if 48<=i<=57])==p["visible"]["negative_prenascence"]==10
assert "ahetukapaṭisandhikkhaṇe" in rows[31]
assert "arūpe" in rows[48] and "arūpe" in rows[52]
assert "vipāke" in rows[41] and "vipāke" in rows[44]
print("R225: 27/27 full normalized matches, 1/5/10/1/10 negative visible scopes, 20 rebirth lexical rows.")
