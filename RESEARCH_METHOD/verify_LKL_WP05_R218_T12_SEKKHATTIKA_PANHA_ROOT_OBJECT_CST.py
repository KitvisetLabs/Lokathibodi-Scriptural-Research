#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R218_T12_SEKKHATTIKA_PANHA_ROOT_OBJECT_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
assert all(matches) and len(matches)==p["normalized_matches"]==10
assert all(f'n="{n}"' in paras[i-1] for n,i in [(42,2323),(43,2329),(44,2331)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
assert x["patthana1.12:0.3"].strip()==p["title"] and p["cst_chapter"] in paras[2131]
y=json.loads(read(s["t11"],s["t11_blob"]))
for i,c,e,h in p["lexical_counts"]:
    z=x[f"patthana1.12:{i}.1"]
    assert [z.count(k) for k in ("cetopariyañāṇ","dibbena cakkhunā","dibbāya sotadhātuyā")]==[c,e,h]
assert "hetupaccayena" not in x["patthana1.12:120.1"] and "Tīṇi" in x["patthana1.12:120.1"]
assert "paṭisandhikkhaṇe" in x["patthana1.12:121.1"].lower()
assert all("nibbānaṁ" in x[f"patthana1.12:{i}.1"] for i in (125,126))
assert len([i for i,j in p["pairs"] if 117<=i<=121])==p["root_visible"]==5
assert len([i for i,j in p["pairs"] if 122<=i<=126])==p["object_visible"]==5
print("R218: 10/10 normalized body matches and cognition lexical counts6/1/1, textual only.")
