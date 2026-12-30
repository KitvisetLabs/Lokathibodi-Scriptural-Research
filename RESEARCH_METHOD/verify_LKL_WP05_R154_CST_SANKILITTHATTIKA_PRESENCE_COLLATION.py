#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R154_CST_SANKILITTHATTIKA_PRESENCE_COLLATION.json").read_text(encoding="utf-8"))
def read(url,blob):
    url=url.replace("https://github.com/","https://raw.githubusercontent.com/").replace("/blob/","/")
    for attempt in range(5):
        try:
            with urlopen(url,timeout=30) as f: raw=f.read()
            break
        except HTTPError as e:
            if e.code not in (429,500,502,503,504) or attempt==4: raise
        except (URLError,TimeoutError):
            if attempt==4: raise
        sleep(2**attempt)
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==blob,url
    return raw.decode("utf-8")
import re
import sys
sources={r["id"]:json.loads(read(r["url"],r["blob"])) for r in p["primary_sources"]}
for r in p["pinned_rows"]: assert all(v in sources[r["source"]][r["segment"]] for v in r["tokens"])
from xml.etree import ElementTree as ET
c=p["cst"]
for attempt in range(5):
    try:
        with urlopen(c["url"],timeout=40) as response: raw=response.read()
        break
    except (HTTPError,URLError,TimeoutError):
        if attempt==4: raise
        sleep(2**attempt)
assert len(raw)==c["bytes"] and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==c["blob"]
ps=list(ET.fromstring(raw).iter("p"))
x=sources["T6"]; m=p["comparison"]
def normalize(s):
    s=re.sub(r"^\s*\d+\.\s*","",s)
    s=re.sub(r"<[^>]*>","",s).replace("ṃ","ṁ").replace("saṁkil","saṅkil").replace("Saṁkil","Saṅkil")
    s=re.sub(r"\s*[—–]\s*"," ",s)
    s=re.sub(r"\s*\(\d+\)\s*$","",s)
    s=re.sub(r"\s*…\s*"," … ",s)
    return " ".join(s.split())
a=[]; b=[]; d=[]; e=[]
for z in m["pairs"]:
    source=x[f"patthana1.6:{z['bilara']}.1"]; para=ps[z["cst_index"]]
    cst_text="".join(para.itertext())
    assert normalize(source)==normalize(cst_text) and z["normalized_text_match"]
    assert ["".join(h.itertext()) for h in para.iter("hi") if h.get("rend")=="bold"]==z["cst_bold"]
    assert re.findall(r"<b>(.*?)</b>",source)==z["bilara_bold"]
    a.append(source.count("Pacchājātā")); b.append(cst_text.count("Pacchājātā"))
    d.append(source.count("Sahajāto")); e.append(cst_text.count("Sahajāto"))
assert a==m["bilara_post_counts"]==b==m["cst_post_counts"]==[2,0,0,2]
assert d==m["bilara_co_counts"]==e==m["cst_co_counts"]==[0,1,1,0]
assert m["shared_lexical_pattern"] and not m["identical_formatting"] and not m["source_emendation"]
assert c["independent_manuscript"] is None and c["original_reading"] is None and m["empirical_causality"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R154: exact CST alternate electronic four normalized matches, distinct markup.")
