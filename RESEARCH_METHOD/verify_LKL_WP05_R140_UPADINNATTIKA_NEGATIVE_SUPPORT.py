#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R140_UPADINNATTIKA_NEGATIVE_SUPPORT.json").read_text(encoding="utf-8"))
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
x=sources["T5"]; c=p["comparison"]
def row(i): return x[f"patthana1.5:{i}.1"]
words={"nava":9,"tīṇi":3,"pañca":5,"dve":2,"cha":6,"satta":7,"ekādasa":11,"aṭṭha":8,"dasa":10}
def table(i):
    source=row(i).strip().split(" (")[0].replace("na sampayutte","nasampayutte")
    return [[z.rstrip(".").split()[-2],words[z.rstrip(".").split()[-1]]] for z in source.split(", ")]
a,b=table(75),table(147)
assert a==c["dependent_negative"] and b==c["support_negative"] and len(a)==len(b)==c["matched_labels"]==20
assert [k for k,v in a]==[k for k,v in b]
diffs=[[k,v,w] for (k,v),(_,w) in zip(a,b) if v!=w]
assert diffs==c["changed_labels"] and len(diffs)==5 and len(a)-len(diffs)==c["unchanged_labels"]==15
assert [i for i in range(132,138) if "nakammapaccayā" in row(i)]==c["negative_kamma_explicit_rows"] and len(c["negative_kamma_explicit_rows"])==6
assert [i for i in range(154,157) if "hetupaccayā" in row(i)]==c["association_root_pos"]
assert [i for i in range(160,162) if "nahetupaccayā" in row(i)]==c["association_root_neg"]
assert c["negative_sampayutta_source_spacing"] in row(147)
assert all(c[k] is None for k in ("full_expansion_proven","empirical_causality"))
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R140: five changed negative labels, six negative kamma rows and association frame boundary.")
