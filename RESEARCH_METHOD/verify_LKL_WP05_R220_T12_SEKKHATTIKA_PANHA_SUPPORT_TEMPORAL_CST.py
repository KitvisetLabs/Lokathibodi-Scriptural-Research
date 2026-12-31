#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R220_T12_SEKKHATTIKA_PANHA_SUPPORT_TEMPORAL_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
assert sum(matches)==p["normalized_matches"]==17 and len(matches)==18
assert [i for (i,j),m in zip(p["pairs"],matches) if not m]==p["mismatch_segments"]
assert all(f'n="{n}"' in paras[i-1] for n,i in [(51,2354),(52,2356),(53,2358),(54,2361),(55,2363),(56,2367),(57,2371),(58,2375)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
assert x["patthana1.12:0.3"].strip()==p["title"] and p["cst_chapter"] in paras[2131]
y=json.loads(read(s["t11"],s["t11_blob"]))
assert "upanissayapaccayena paccayo" in x["patthana1.12:148.1"] and "upanissayapaccayena paccaya" in paras[2359]
assert all(k in x["patthana1.12:145.1"] for k in ("nava pañhā","tīṇi","terasa pañhā"))
assert [i for i in range(146,154) if "<b>Pakatūpanissayo</b>" in x[f"patthana1.12:{i}.1"]]==[146,147,148,150,151,152,153]
assert "<b>Anantarūpanissayo</b>" in x["patthana1.12:149.1"]
assert all("purejātassa imassa kāyassa" in x[f"patthana1.12:{i}.1"] for i in (157,158,159))
assert p["visible"]=={"abbreviated":2,"decisive_support":8,"prenascence":3,"postnascence":3,"repetition":2}
print("R220: 17/18 normalized matches, row148 variant retained, support and temporal scope only.")
