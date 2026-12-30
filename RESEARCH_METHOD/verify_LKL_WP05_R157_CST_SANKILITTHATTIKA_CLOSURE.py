#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R157_CST_SANKILITTHATTIKA_CLOSURE.json").read_text(encoding="utf-8"))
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
    return " ".join(s.replace("ṃ","ṁ").replace("Saṁkil","Saṅkil").replace("saṁkhitta","saṅkhitta").replace("Saṅkhitta","saṅkhitta").split())
for z in m["pairs"]:
    a=normalize(x["patthana1.6:"+z["bilara"]]); b=normalize("".join(ps[z["cst_index"]].itertext()))
    assert (a==b)==z["normalized_equal"]
assert sum(z["normalized_equal"] for z in m["pairs"])==m["normalized_matches"]
words={"satta":7,"cha":6,"aṭṭha":8,"nava":9,"tīṇi":3,"terasa":13,"cattāri":4,"pañca":5,"cuddasa":14,"dasa":10,"dvādasa":12}
def table(i):
    s=re.sub(r"^(?:Hetupaccayā|Nahetupaccayā) ","",x[f"patthana1.6:{i}.1"].strip()).rstrip(".")
    return [[z.split()[0],words[z.split()[1]]] for z in s.split(", ")]
a,b,d,e=map(table,(103,122,125,129))
assert a==m["positive"] and b==m["negative"] and d==m["mixed"] and e==m["inverse"]
assert len(d)==m["mixed_changed"]==19 and all(dict(b)[k]!=v for k,v in d)
assert e==a[1:] and len(e)==m["inverse_equal"]==23
assert normalize(x["patthana1.6:133.1"])==normalize("".join(ps[4299].itertext())) and m["closure"]
assert "Paṭṭhānapāḷi paṭhamo bhāgo niṭṭhito." in "".join(ps[4300].itertext())
assert c["independent_manuscript"] is None and c["original_reading"] is None and m["empirical_causality"] is None and m["full_expansion_proven"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R157: mixed polarity scope and alternate electronic triad closure.")
