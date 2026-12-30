#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R128_PACCAYAVARA_ROOT_OBJECT.json").read_text(encoding="utf-8"))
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
assert comparison(1,13,125,141)==(c["dependent_root"],c["condition_root"],c["added_root_rows"])
assert comparison(14,18,142,148)==(c["dependent_object"],c["condition_object"],c["added_object_rows"])
assert c["added_root_rows"]==[133,135,139,141] and c["added_object_rows"]==[146,148]
assert c["full_expansion_proven"] is None and p["conditions"]["actual_empirical_validation"] is None and not p["conditions"]["source_emendation"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R128: exact subject/outcome signatures expand 13→17 and 5→7 by textual scope.")
