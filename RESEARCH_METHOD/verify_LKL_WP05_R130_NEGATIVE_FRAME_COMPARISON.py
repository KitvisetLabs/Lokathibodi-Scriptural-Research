#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R130_NEGATIVE_FRAME_COMPARISON.json").read_text(encoding="utf-8"))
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
def counts(i):
    return dict(v.rsplit(" ",1) for v in x[f"patthana1.4:{i}.1"].strip().rstrip(".").split(", "))
a,b=counts(102),counts(196)
assert a.keys()==b.keys() and [len(a),len(b)]==c["negative_counts"]==[20,20]
assert [k for k in a if a[k]!=b[k]]==c["negative_changed_labels"]
assert sum(a[k]==b[k] for k in a)==c["negative_unchanged"]==13
a,b=counts(114),counts(203)
assert a.keys()==b.keys() and [len(a),len(b)]==c["reverse_mixed_counts"]==[21,21]
assert [k for k in a if a[k]==b[k]]==c["reverse_mixed_unchanged"]==["vipāke"]
assert sum(a[k]!=b[k] for k in a)==c["reverse_mixed_changed"]==20
assert x["patthana1.4:197.0.1"].strip()==c["heading_anomaly"] and c["source_correction"] is None and c["full_expansion_proven"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R130: actual negative 7/20 changes, mixed polarity 20/21 changes and section closures.")
