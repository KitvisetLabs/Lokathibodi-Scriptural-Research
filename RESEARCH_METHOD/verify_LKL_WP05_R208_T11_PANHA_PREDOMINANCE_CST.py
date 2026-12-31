#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R208_T11_PANHA_PREDOMINANCE_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
assert all(matches) and len(matches)==p["normalized_matches"]==10
assert all(f'n="{n}"' in paras[i-1] for n,i in [(49,2027),(50,2030),(51,2034)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
for (i,j),(k,labels) in zip(p["pairs"],p["marked_labels"]):
    assert i==k
    assert re.findall(r"<b>(.*?)</b>",x[f"patthana1.11:{i}.1"])==labels
    assert re.findall(r'<hi rend="bold">(.*?)</hi>',paras[j-1])==labels
assert sum(len(labels)==2 for _,labels in p["marked_labels"])==3
assert sum(labels==["Ārammaṇādhipati"] for _,labels in p["marked_labels"])==3
assert sum(labels==["Sahajātādhipati"] for _,labels in p["marked_labels"])==4
print("R208: 10 full normalized body matches and marked label groups 3/3/4; no empirical inference.")
