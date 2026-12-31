#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R207_T11_PANHA_ROOT_OBJECT_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
    z=re.sub(r"<note>[\\s\\S]*?</note>","",z)
    z=re.sub(r'<hi rend="paranum">.*?</hi><hi rend="dot">.*?</hi>',"",z)
    z=re.sub(r"<[^>]+>","",z)
    z=re.sub(r"\(\d+\)\s*$","",z)
    return re.sub(r"[\s.,—–…()]","",z.replace("ṃ","ṁ")).lower()
matches=[]
for i,j in p["pairs"]:
    matches.append(norm(x[f"patthana1.11:{i}.1"])==norm(paras[j-1]))
assert all(matches) and len(matches)==p["normalized_matches"]==12
assert all(f'n="{n}"' in paras[i-1] for n,i in [(45,2013),(46,2019),(47,2021),(48,2023)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
assert "<note>" in paras[p["cst_variant_note_paragraph"]-1]
for i,c,e,h in p["lexical_counts"]:
    z=x[f"patthana1.11:{i}.1"]
    assert [z.count(k) for k in ("cetopariyañāṇ","dibbena cakkhunā","dibbāya sotadhātuyā")]==[c,e,h]
assert sum(1 for i,j in p["pairs"] if "hetupaccayena" in x[f"patthana1.11:{i}.1"].split("—")[0])==p["root_visible"]
assert p["object_visible"]==len(p["pairs"])-p["root_visible"]
print("R207: 12 normalized matches, five root/seven object heads, 12+2+2 lexical occurrences; no efficacy.")
