#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R136_VIPAKATTIKA_CLOSURE.json").read_text(encoding="utf-8"))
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
x=sources["T4"]; c=p["comparison"]
def row(i): return x[f"patthana1.4:{i}.1"]
words={"satta":7,"nava":9,"dasa":10,"ekādasa":11,"terasa":13,"tīṇi":3,"dve":2,"pañca":5,"soḷasa":16,"dvādasa":12,"cuddasa":14,"pannarasa":15,"cattāri":4}
def table(i):
    return [[z.rstrip(".").split()[-2],words[z.rstrip(".").split()[-1]]] for z in row(i).strip().split(", ")]
a,b,m,n=map(table,(364,384,388,392))
assert a==c["pure_positive"] and b==c["pure_negative"] and m==c["mixed_positive_root_negative"] and n==c["mixed_negative_root_positive"]
assert len(a)==len(b)==24 and len(m)==19 and len(n)==23
assert n==a[1:] and c["inverse_matches_positive_except_root"]
missing=[k for k,v in b[1:] if k not in dict(m)]
assert missing==c["negative_terms_absent_from_mixed"]==["nasahajāte","nanissaye","noatthiyā","noavigate"]
assert sum(dict(b)[k]!=v for k,v in m)==c["matched_negative_counts_changed"]==19
assert row(c["closure"]).strip()=="Vipākattikaṁ niṭṭhitaṁ."
assert all(c[k] is None for k in ("unprinted_formula_is_zero","full_expansion_proven","empirical_causality"))
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R136: 19 mixed negative labels, exact 23 inverse matches and closure.")
