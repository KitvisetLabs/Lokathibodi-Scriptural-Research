#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R219_T12_SEKKHATTIKA_PANHA_PREDOMINANCE_SUCCESSION_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
assert all(matches) and len(matches)==p["normalized_matches"]==17
assert all(f'n="{n}"' in paras[i-1] for n,i in [(45,2335),(46,2338),(47,2341),(48,2345),(49,2348),(50,2350)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
assert x["patthana1.12:0.3"].strip()==p["title"] and p["cst_chapter"] in paras[2131]
y=json.loads(read(s["t11"],s["t11_blob"]))
for (i,j),(k,a,b) in zip(p["pairs"],p["marked_labels"]):
    assert i==k
    assert re.findall(r"<b>(.*?)</b>",x[f"patthana1.12:{i}.1"])==a==b
    assert re.findall(r'<hi rend="bold">(.*?)</hi>',paras[j-1])==b
assert sum(len(a)==2 for _,a,b in p["marked_labels"])==3
assert sum(a==["Ārammaṇādhipati"] for _,a,b in p["marked_labels"])==2
assert sum(a==["Sahajātādhipati"] for _,a,b in p["marked_labels"])==4
assert len([i for i,j in p["pairs"] if 127<=i<=135])==p["predominance_visible"]==9
assert len([i for i,j in p["pairs"] if 136<=i<=143])==p["succession_visible"]==8
assert "maggo asekkhassa phalassa" in x["patthana1.12:137.1"]
print("R219: 17/17 matched passages; adhipati label groups3/2/4; 8 succession rows, no empirical SCM.")
