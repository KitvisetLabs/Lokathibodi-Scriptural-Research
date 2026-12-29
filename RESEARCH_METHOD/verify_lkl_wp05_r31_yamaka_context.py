#!/usr/bin/env python3
"""Check pinned Yamaka direction and time/locus contexts and base anchors, not doctrine or efficacy."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R31_YAMAKA_CONTEXT.json").read_text(encoding="utf-8"))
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
sources={r["id"]:json.loads(read(r["url"],r["blob"])) for r in p["primary_sources"]}
assert len(sources)==2 and len(p["pinned_rows"])==28 and sum(len(r["tokens"]) for r in p["pinned_rows"])==53
for r in p["pinned_rows"]: assert all(t in sources[r["source"]][r["segment"]] for t in r["tokens"]),r["segment"]
a,b=sources["YA1"],sources["YA2"]
for n in (3,4,5,8,11,12,13,14): assert "Āmantā" in a[f"ya2.1.2:{n}.1"]
for n in (2,7,10): assert "na " in a[f"ya2.1.2:{n}.1"]
for n in (23,24,41): assert "Āmantā" in b[f"ya2.2.1:{n}.1"]
for n in (2,4,6,8,14,16,26,28,43,45,47): assert "no ca" in b[f"ya2.2.1:{n}.1"]
assert len(p["negative_cases"])==4 and len(p["maps"])==len(p["cases"])==7
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R31: two pinned Yamaka texts, 53 term checks, three qualified plain-term cases and contextual temporal/locus counters, seven anchors, 12 lanes.")
