#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R158_VITAKKATTIKA_OPENING.json").read_text(encoding="utf-8"))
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
x=sources["T7"]; m=p["comparison"]
ids={"savitakkasavicār":"A","avitakkavicāramatt":"B","avitakkaavicār":"C"}
def tokens(s):
    return "".join(ids[k] for k in re.findall(r"savitakkasavicār|avitakkavicāramatt|avitakkaavicār",s.lower()))
def group(a,b,clause):
    return [[i,">".join(tokens(v) for v in x[f"patthana1.7:{i}.1"].split(clause)[0].split(" paṭicca "))] for i in range(a,b+1)]
a=group(2,38,"hetupaccayā"); b=group(39,59,"ārammaṇapaccayā")
assert a==m["root"] and b==m["object"] and len(a)==37 and len(b)==21
aa={z[1] for z in a}; bb={z[1] for z in b}
assert len(aa)==37 and len(bb)==21 and bb<aa and m["object_subset"]
assert [z[1] for z in a if z[1] not in bb]==m["root_only"] and len(m["root_only"])==16
from collections import Counter
assert dict(Counter(z[1].split(">")[0] for z in a))==m["root_counts"]
assert dict(Counter(z[1].split(">")[0] for z in b))==m["object_counts"]
assert dict(a)[6]=="A>BC" and dict(a)[34]=="AB>C" and m["delimiter_counterexample"]==["A>BC","AB>C"]
assert m["delimiter_counterexample"][0].replace(">","")==m["delimiter_counterexample"][1].replace(">","")
assert m["explicit_remaining_count"]==20 and "vīsatipaccayā" in x["patthana1.7:60.1"]
assert m["full_expansion_proven"] is None and m["empirical_causality"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R158: explicit T7 root and object signatures, delimiter counterexample.")
