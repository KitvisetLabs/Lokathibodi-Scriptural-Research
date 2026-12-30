#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R148_UPADINNATTIKA_CLOSURE.json").read_text(encoding="utf-8"))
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
words={"satta":7,"cha":6,"pañca":5,"nava":9,"tīṇi":3,"ekādasa":11,"dve":2,"aṭṭha":8,"dvādasa":12,"dasa":10,"tevīsa":23,"catuvīsati":24,"vīsati":20,"tevīsati":23,"sattarasa":17,"bāvīsati":22,"cuddasa":14,"cattāri":4}
def table(i):
    return [[z.rstrip(".").split()[-2],words[z.rstrip(".").split()[-1]]] for z in row(i).strip().split(" (")[0].split(", ")]
a,b,m,n=map(table,(330,358,362,366))
assert a==c["pure_positive"] and b==c["pure_negative"] and m==c["mixed_positive_root_negative"] and n==c["mixed_negative_root_positive"]
assert len(a)==len(b)==24 and len(m)==19 and len(n)==23
assert sum(v!=w for (_,v),(_,w) in zip(a,b))==c["pure_changed"]==24
assert sum(dict(b)[k]!=v for k,v in m)==c["mixed_changed"]==19
assert [k for k,v in b[1:] if k not in dict(m)]==c["negative_nonroot_not_displayed"]==["nasahajāte","nanissaye","noatthiyā","noavigate"]
assert n==a[1:] and len(n)==c["inverse_numeric_matches"]==23
assert c["numeric_lexical_variant"]=={"pure":"tevīsa","inverse":"tevīsati","numeric_value":23}
assert words[c["numeric_lexical_variant"]["pure"]]==words[c["numeric_lexical_variant"]["inverse"]]==23
assert row(c["closure"]).strip()=="Upādinnattikaṁ niṭṭhitaṁ."
assert all(c[k] is None for k in ("full_expansion_proven","empirical_causality"))
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R148: pure/mixed polarity counts and Upadinnattika closure, retained numeral spelling.")
