#!/usr/bin/env python3
"""Verify Vedanattika negative contrast and candidate scope."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R105_VEDANATTIKA_NEGATIVE_AND_K_CANDIDATE.json").read_text(encoding="utf-8"))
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
c=sources["T3"]
for r in p["pinned_rows"]: assert all(v in sources[r["source"]][r["segment"]] for v in r["tokens"]),r["segment"]
def tail(i): return c[f"patthana1.3:{i}.1"].split("paccayā—",1)[1].strip()
for i,j in p["conditions"]["pairs"]: assert tail(i)==tail(j)
assert tail(23).startswith(tail(36).rstrip(".")+";") and p["conditions"]["neutral_extra"] in tail(23) and p["conditions"]["neutral_extra"] not in tail(36)
assert "sukkhāya" in c["patthana1.3:31.1"] and "sukhāya" in c["patthana1.3:31.1"]
assert not p["conditions"]["direct_witness_verified"]
for r in p["maps"]: assert r["anchor"].lower() in read(r["url"],r["blob"]).lower(),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None and not p["conditions"]["source_emendation"]
print("R105: exact two negative tails, neutral extra clause, candidate lineage not direct witness.")
