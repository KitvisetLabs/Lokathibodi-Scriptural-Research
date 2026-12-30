#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R129_MUTUAL_REPETITION_SCOPE.json").read_text(encoding="utf-8"))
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
import sys
sources={r["id"]:json.loads(read(r["url"],r["blob"])) for r in p["primary_sources"]}
for r in p["pinned_rows"]: assert all(v in sources[r["source"]][r["segment"]] for v in r["tokens"])
x=sources["T4"]; c=p["comparison"]
def sig(i, delimiter):
    return x[f"patthana1.4:{i}.1"].split(" uppajja")[0].replace(f" {delimiter} "," | ").strip()
def comparison(a,b,c,d):
    old={sig(i,"paṭicca") for i in range(a,b+1)}
    new={i:sig(i,"paccayā") for i in range(c,d+1)}
    assert old <= set(new.values()) and len(new)==len(set(new.values()))
    return len(old),len(new),[i for i,s in new.items() if s not in old]
assert comparison(29,34,164,171)==(c["mutual_dependent_displayed_signatures"],c["mutual_condition_displayed_signatures"],c["mutual_added_rows"])
assert comparison(36,37,174,177)==(c["repetition_dependent"],c["repetition_condition"],c["repetition_added_rows"])
def counts(i):
    return dict(v.rsplit(" ",1) for v in x[f"patthana1.4:{i}.1"].strip().rstrip(".").split(", "))
a,b=counts(44),counts(183)
assert a.keys()==b.keys() and [len(a),len(b)]==c["total_displayed_clauses"]==[23,23]
assert [k for k in a if a[k]==b[k]]==c["equal_count_labels"]==["vipāke"]
assert sum(a[k]!=b[k] for k in a)==c["changed_labels"]==22
assert (a["aññamaññe"],b["aññamaññe"])==("satta","nava") and c["mutual_summary"]==[7,9]
assert c["full_expansion_proven"] is None and not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R129: mutual/repetition signature differences and 22 changed count labels.")
