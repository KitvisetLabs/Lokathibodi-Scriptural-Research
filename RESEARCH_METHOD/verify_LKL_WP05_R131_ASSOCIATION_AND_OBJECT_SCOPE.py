#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R131_ASSOCIATION_AND_OBJECT_SCOPE.json").read_text(encoding="utf-8"))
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
from collections import Counter
x=sources["T4"]; c=p["comparison"]
def values(i):
    return [v.rsplit(" ",1)[-1] for v in x[f"patthana1.4:{i}.1"].strip().split(" (")[0].rstrip(".").split(", ")]
a,b=values(214),values(218)
assert len(a)==c["positive_clauses"]==23 and len(b)==c["negative_clauses"]==10
assert Counter(a)==c["positive_frequency"] and Counter(b)==c["negative_frequency"]
subjects=["Vipāko dhammo","Vipākadhammadhammo","Nevavipākanavipākadhammadhammo"]
targets=["vipākassa dhammassa","vipākadhammadhammassa","nevavipākanavipākadhammadhammassa"]
pairs=[x[f"patthana1.4:{i}.1"].split(" ārammaṇapaccayena")[0] for i in range(240,249)]
assert len(set(pairs))==c["object_rows"]==9 and set(pairs)=={s+" "+t for s in subjects for t in targets}
assert len([i for i in range(233,240) if " hetupaccayena " in x[f"patthana1.4:{i}.1"]])==c["question_root_rows"]==7
assert c["fully_expanded"] is None and c["paranormal_empirical_validation"] is None and not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R131: 23/10 association clauses and actual 3x3 object-question signatures.")
