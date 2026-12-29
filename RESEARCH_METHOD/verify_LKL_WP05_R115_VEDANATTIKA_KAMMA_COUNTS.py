#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R115_VEDANATTIKA_KAMMA_COUNTS.json").read_text(encoding="utf-8"))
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
c=sources["T3"]
for r in p["pinned_rows"]: assert all(v in c[r["segment"]] for v in r["tokens"]),r["segment"]
def row(i): return c[f"patthana1.3:{i}.1"]
assert all("sahajātā, nānākkhaṇikā" in row(i) for i in p["conditions"]["kamma_same"])
assert all("Nānākkhaṇikā" in row(i) and "sahajātā, nānākkhaṇikā" not in row(i) for i in p["conditions"]["kamma_change"])
assert all("āsevanapaccayena" in row(i) and "purimā purimā" in row(i) for i in p["conditions"]["repetition"])
assert len(p["conditions"]["kamma_same"]+p["conditions"]["kamma_change"])==8 and len(p["conditions"]["repetition"])==3
items=row(154).strip().rstrip(".").split(", ")
assert len(items)==21 and all(x in items for x in ["kamme aṭṭha","āsevane tīṇi","ārammaṇe nava","upanissaye nava","natthiyā satta","vigate satta"])
assert all(x not in row(154) for x in p["conditions"]["not_explicitly_listed"])
for r in p["maps"]: assert r["anchor"].lower() in read(r["url"],r["blob"]).lower(),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None and not p["conditions"]["source_emendation"]
print("R115: eight explicit kamma cases and local enumeration, no empirical or moral claim.")
