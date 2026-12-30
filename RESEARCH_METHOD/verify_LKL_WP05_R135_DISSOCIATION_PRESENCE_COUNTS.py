#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R135_DISSOCIATION_PRESENCE_COUNTS.json").read_text(encoding="utf-8"))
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
dis=[i for i in range(342,347) if "vippayuttapaccayena" in row(i)]
assert dis==c["dissociation_rows"]==list(range(342,347))
assert [[i,re.findall(r"<b>([^<]+)</b>",row(i))] for i in dis]==c["dissociation_format_tags"]
present=[i for i in range(347,363) if not row(i).startswith("<b>")]
assert present==c["presence_headers"] and len(present)==13
assert [i for i in range(347,363) if row(i).startswith("<b>")]==c["presence_continuations"]==[354,355,360]
words={"satta":7,"nava":9,"dasa":10,"ekādasa":11,"terasa":13,"tīṇi":3,"dve":2,"pañca":5,"soḷasa":16,"dvādasa":12,"cuddasa":14,"pannarasa":15}
def table(i): return [words[z.rstrip(".").split()[-1]] for z in row(i).strip().split(", ")]
a,b=table(364),table(384)
assert a==c["positive_counts"] and b==c["negative_counts"] and len(a)==len(b)==24
assert sum(m!=n for m,n in zip(a,b))==c["changed_counts"]==24
assert a[19]==c["positive_dissociation"]==len(dis) and a[20]==c["positive_presence"]==len(present)
assert b[19]==c["negative_dissociation"]==10 and b[20]==c["negative_presence"]==10
assert all(c[k] is None for k in ("count_complement_proven","full_expansion_proven","empirical_causality"))
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R135: five dissociation headers, thirteen presence headers and 24 differing count pairs.")
