#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R210_T11_PANHA_TEMPORAL_KAMMA_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
    matches.append(norm(x[f"patthana1.11:{i}.1"])==norm(paras[j-1]))
assert all(matches) and len(matches)==p["normalized_matches"]==18
assert all(f'n="{n}"' in paras[i-1] for n,i in [(57,2057),(58,2061),(59,2065),(60,2069),(61,2072),(62,2077),(63,2079)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
rows={i:x[f"patthana1.11:{i}.1"] for i,j in p["pairs"]}
b=p["body_scopes"]
assert [i for i,z in rows.items() if "<b>Ārammaṇapurejātaṁ</b>" in z and "<b>Vatthupurejātaṁ</b>" in z]==b["dual_prenascence"]
assert [i for i,z in rows.items() if "purejātassa imassa kāyassa" in z]==b["post_body"]
assert [i for i,z in rows.items() if "<b>Sahajātā</b>" in z and "<b>Nānākkhaṇikā</b>" in z]==b["dual_kamma"]
assert [i for i,z in rows.items() if "paṭisandhikkhaṇe" in z.lower()]==b["rebirth"]
assert p["visible"]=={"prenascence":3,"postnascence":3,"repetition":3,"kamma":7,"resultant":1,"abbreviated_bridge":1}
print("R210: 18/18 normalized source checks, explicit temporal/kamma scopes preserved.")
