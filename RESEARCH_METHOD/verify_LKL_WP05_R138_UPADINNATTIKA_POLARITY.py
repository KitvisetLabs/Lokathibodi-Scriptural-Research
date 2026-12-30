#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R138_UPADINNATTIKA_POLARITY.json").read_text(encoding="utf-8"))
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
words={"nava":9,"tīṇi":3,"pañca":5,"dve":2,"cha":6,"satta":7}
def table(i): return [[z.rstrip(".").split()[-2].lower(),words[z.rstrip(".").split()[-1]]] for z in row(i).strip().split(", ")]
a,b=table(35),table(75)
assert a==c["positive"] and b==c["negative"] and len(a)==23 and len(b)==20
assert all(k.startswith(("na","no")) for k,v in b)
bn={k[2:]:v for k,v in b}; an=dict(a)
assert len(set(an)&set(bn))==c["matched_labels"]==19
assert sum(v!=bn[k] for k,v in a if k in bn)==c["changed_matched_labels"]==19
assert [k for k,v in a if k not in bn]==c["positive_only"]==["sahajāte","nissaye","atthiyā","avigate"]
assert [k for k,v in b if k[2:] not in an]==c["negative_only"]==["napacchājāte"]
assert all(c[k] is None for k in ("omitted_means_zero","predicate_complements_proven","full_expansion_proven","empirical_causality"))
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R138: 23 positive / 20 negative labels, 19 changed matched pairs and explicit frame boundaries.")
