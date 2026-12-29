#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R122_PTS_POSITIVE_PRINT_CONTROL.json").read_text(encoding="utf-8"))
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
import sys
sources={r["id"]:json.loads(read(r["url"],r["blob"])) for r in p["primary_sources"]}
for r in p["pinned_rows"]: assert all(v in sources[r["source"]][r["segment"]] for v in r["tokens"])
e=p["print_evidence"]
assert [x["printed"] for x in e["pages"]]==[183,184] and all(x["visually_checked"] and "Nat-Vg ti 3" in x["visible"] for x in e["pages"])
assert e["pages"][0]["adjacent"]=="An-S-K-At-Vg ti 1" and e["pages"][1]["adjacent"]=="V 1"
assert all(e[x] is None for x in ("original_reading","manuscript_independence","exact_K_copy"))
if "--scan-hashes" in sys.argv:
    for x in e["pages"]+[e["gretil"]]:
        with urlopen(x["url"],timeout=30) as f: raw=f.read()
        assert len(raw)==x["bytes"] and hashlib.sha256(raw).hexdigest()==x["sha256"]
assert p["conditions"]["same_triad"] and not p["conditions"]["same_enumeration_family"] and not p["conditions"]["source_emendation"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R122: direct PTS positive control metadata and neighboring variant.")
