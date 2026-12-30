#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R155_CST_ROOT_COMPOUND_COUNTS.json").read_text(encoding="utf-8"))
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
    return " ".join(s.replace("ṃ","ṁ").split())
words={"satta":7,"cha":6,"aṭṭha":8,"nava":9,"tīṇi":3,"terasa":13,"cattāri":4,"pañca":5,"dve":2,"ekaṁ":1}
def vec(s):
    return [words[v] for v in re.findall(r"(?:^|\s)(satta|cha|aṭṭha|nava|tīṇi|terasa|cattāri|pañca|dve|ekaṁ)(?=[.,\s]|$)",s)]
for z in m["pairs"]:
    a=normalize(x[f"patthana1.6:{z['bilara']}.1"])
    b=normalize("".join(ps[z["cst_index"]].itertext()))
    assert vec(a)==z["vector"]==z["cst_vector"]==vec(b)
    assert (a==b)==z["normalized_equal"]
assert [len(z["vector"]) for z in m["pairs"]]==[24,11,4,5]
assert [z["normalized_equal"] for z in m["pairs"]]==[True,True,False,False]
cst_compounds=" ".join("".join(ps[i].itertext()) for i in (4259,4260))
bilara_compounds=" ".join(x[f"patthana1.6:{i}.1"] for i in (105,106))
assert all(v in cst_compounds for v in m["literal_cst_joined"])
assert all(v in bilara_compounds for v in m["literal_bilara_separate"])
assert "Avipākaṃ – 4" in cst_compounds and "Savipākaṃ – 5" in cst_compounds
assert "Hetusāmaññaghaṭanā (9)" in "".join(ps[4258].itertext())
assert "Yathā kusalattike" in "".join(ps[4261].itertext())
assert c["independent_manuscript"] is None and c["original_reading"] is None and m["empirical_causality"] is None and m["compound_morphology_equivalence_proven"] is None and m["full_expansion_proven"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R155: CST/Bilara exact count vectors and retained compound segmentation.")
