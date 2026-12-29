#!/usr/bin/env python3
"""Verify five alternate CST textual readings and rights notice."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R98_CST_ALTERNATE_COLLATION.json").read_text(encoding="utf-8"))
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
import xml.etree.ElementTree as E
def read_bytes(url,blob):
    for attempt in range(5):
        try:
            with urlopen(url,timeout=30) as f: raw=f.read()
            break
        except (HTTPError,URLError,TimeoutError):
            if attempt==4: raise
            sleep(2**attempt)
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==blob,url
    return raw
s=p["alternate_edition"]
rights=read_bytes(s["rights_url"],s["rights_blob"]).decode("utf-8")
assert "non-commericial use" in rights and "Vipassana Research Institute" in rights
raw=read_bytes(s["url"],s["blob"])
assert len(raw)==s["bytes"] and raw[:2] in (b"\xff\xfe",b"\xfe\xff")
ps=list(E.fromstring(raw).iter("p"))
b=json.loads(read(p["primary_sources"][1]["url"],p["primary_sources"][1]["blob"]))
def norm(x): return " ".join(re.sub(r"^\d+\.\s*","",x.strip()).replace("-"," ").replace("ṃ","ṁ").split())
for r in p["comparisons"]:
    x=norm(b[f'patthana1.2:{r["bilara"]}.1'])
    y=norm("".join(ps[r["cst_index"]].itertext()))
    assert (x==y)==r["normalized_equal"]
assert "āsevana atthi vigatanti" in norm("".join(ps[2173].itertext()))
assert "upanissaya natthi vigatanti" in norm("".join(ps[2196].itertext()))
assert s["independent_manuscript_witness"] is None and not p["conditions"]["source_emendation"]
for r in p["maps"]: assert r["anchor"].lower() in read(r["url"],r["blob"]).lower(),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R98: five full normalized alternate digitized text comparisons, no independent witness claim.")
