#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R123_ADJACENT_KAMMA_VARIANT_COLLATION.json").read_text(encoding="utf-8"))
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
w={x["id"]:x for x in p["witnesses"]}
assert w["PTS"]["support"]=="An-S-K-At-Vg ti 1" and all(w[k]["support"].endswith("natthi vigatanti ekaṁ") for k in ("1893","2470","Bilara"))
assert all(x["result_count"]==1 for x in w.values()) and w["PTS"]["reported_K_result_count"]==7
assert all(p[k] is None for k in ("original_reading","exact_K_copy","manuscript_independence"))
assert p["conditions"]["same_triad"] and p["conditions"]["same_enumeration_family"] and not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R123: adjacent field-level comparison, retained scan metadata, no original reading inference.")
