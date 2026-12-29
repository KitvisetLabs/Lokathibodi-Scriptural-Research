#!/usr/bin/env python3
"""Check pair counts and exact edition discrepancy."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R68_ROOT_OBJECT_PREDOMINANCE_COMBINATION_COUNTS.json").read_text(encoding="utf-8"))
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
sources={r["id"]:json.loads(read(r["url"],r["blob"])) for r in p["primary_sources"]}
b=sources["T2"]
for r in p["pinned_rows"]: assert all(v in sources[r["source"]][r["segment"]] for v in r["tokens"]),r["segment"]
for r in p["pair_counts"]: assert len(b[f"patthana1.2:{r['row']}.1"].strip().rstrip(".").split(", "))==r["count"]
assert "ārammaṇe " not in b["patthana1.2:890.1"] and "hetuyā " not in b["patthana1.2:898.1"]
for r in p["compound_groups"]:
    for i,count in zip(r["rows"],r["counts"]):
        s=b[f"patthana1.2:{i}.1"]
        assert s.count(". ")==count and f"—{count}]" in s
assert "vippayutta atthi vigatanti tīṇi" in b["patthana1.2:908.1"] and "vippayutta atthi avigatanti tīṇi" not in b["patthana1.2:908.1"]
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R68: 11/7/15 pair lists, reciprocal counts, 4/5 4/5 3/3 compound counts, unresolved exact spelling.")
