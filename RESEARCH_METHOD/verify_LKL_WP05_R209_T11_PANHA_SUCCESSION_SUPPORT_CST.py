#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R209_T11_PANHA_SUCCESSION_SUPPORT_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
assert sum(matches)==p["normalized_matches"]==13 and len(matches)==16
assert [i for (i,j),m in zip(p["pairs"],matches) if not m]==p["mismatch_segments"]
assert all(f'n="{n}"' in paras[i-1] for n,i in [(52,2038),(53,2045),(54,2047),(55,2050),(56,2053)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
assert "Anantarasadisa" in x["patthana1.11:166.1"]
assert "atthapaṭisambhidāya" in x["patthana1.11:171.1"] and "atthappaṭisambhidāya" in paras[2050]
assert "Nevācayagāmināpacayagāmī" in x["patthana1.11:174.1"] and "Nevācayagāmīnāpacayagāmī" in paras[2053]
assert p["visible"]=={"succession":6,"abbreviated_bridge":1,"decisive_support":9}
print("R209: 13/16 full body matches; three literal electronic variants retained, not emended.")
