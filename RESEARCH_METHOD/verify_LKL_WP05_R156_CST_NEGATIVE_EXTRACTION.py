#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R156_CST_NEGATIVE_EXTRACTION.json").read_text(encoding="utf-8"))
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
    s=s.replace("ṃ","ṁ").replace("saṁkil","saṅkil").replace("Saṁkil","Saṅkil")
    s=re.sub(r"\s*\(\d+\)\s*$","",s)
    s=re.sub(r"\s*…\s*"," … ",s)
    return " ".join(s.split())
ids={"saṅkiliṭṭhasaṅkilesik":"A","asaṅkiliṭṭhasaṅkilesik":"B","asaṅkiliṭṭhaasaṅkilesik":"C"}
for z in m["pairs"]:
    a=normalize(x[f"patthana1.6:{z['bilara']}.1"]); b=normalize("".join(ps[z["cst_index"]].itertext()))
    assert a==b and z["normalized_equal"]
    sig="".join(ids[k] for k in re.findall(r"asaṅkiliṭṭhaasaṅkilesik|asaṅkiliṭṭhasaṅkilesik|saṅkiliṭṭhasaṅkilesik",a.lower()))
    assert sig==z["signature"]
    count=a.count("paccayena") if z["bilara"]<118 else len(a.split("dhammassa ")[1].split(", "))
    assert count==z["displayed_conditions"]
assert len(m["pairs"])==14 and sum(z["displayed_conditions"] for z in m["pairs"])==m["total_displayed"]==42
a=normalize(x["patthana1.6:122.1"]); b=normalize("".join(ps[4280].itertext()))
assert a==b and m["negative_normalized_equal"]
words={"cuddasa":14,"dasa":10,"terasa":13,"dvādasa":12,"aṭṭha":8}
counts=[[z.split()[0],words[z.split()[1]]] for z in a.rstrip(".").split(", ")]
assert counts==m["negative_counts"] and len(counts)==24 and dict(counts)["Nahetuyā"]==14 and dict(counts)["nasahajāte"]==10 and dict(counts)["nanissaye"]==10 and dict(counts)["noatthiyā"]==8
assert c["independent_manuscript"] is None and c["original_reading"] is None and m["empirical_causality"] is None and m["full_expansion_proven"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R156: 14 negative extraction rows and 24 pure negative labels match CST.")
