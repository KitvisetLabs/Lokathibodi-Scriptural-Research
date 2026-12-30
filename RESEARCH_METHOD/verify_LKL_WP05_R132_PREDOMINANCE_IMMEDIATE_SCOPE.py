#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R132_PREDOMINANCE_IMMEDIATE_SCOPE.json").read_text(encoding="utf-8"))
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
groups={"object_only":[],"coarising_only":[],"both":[]}
for i in range(249,259):
    tags=set(re.findall(r"<b>([^<]+)</b>",x[f"patthana1.4:{i}.1"]))
    k={frozenset(["Ārammaṇādhipati"]):"object_only",frozenset(["Sahajātādhipati"]):"coarising_only",frozenset(["Ārammaṇādhipati","Sahajātādhipati"]):"both"}[frozenset(tags)]
    groups[k].append(i)
assert all(groups[k]==c[k] for k in groups) and sum(map(len,groups.values()))==c["predominance_rows"]==10
a={x[f"patthana1.4:{i}.1"].split(" ārammaṇapaccayena")[0] for i in range(240,249)}
b={x[f"patthana1.4:{i}.1"].split(" anantarapaccayena")[0] for i in range(259,266)}
assert len(a)==c["object_grid_rows"]==9 and len(b)==c["immediate_rows"]==7 and b < a
assert a-b==set(c["absent_immediate_pairs"])
assert c["successive_body_abbreviated"] and c["mutual_summary"]==7 and c["full_expansion_proven"] is None and c["empirical_control"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R132: exact predominance labels (3/3/4), immediate signatures 7/9 and abbreviation scope.")
