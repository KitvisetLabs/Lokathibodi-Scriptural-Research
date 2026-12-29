#!/usr/bin/env python3
"""Check pinned Dhamma Yamaka label/remainder and locus distinctions, not doctrine or efficacy."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R38_DHAMMA_SCOPE_YAMAKA.json").read_text(encoding="utf-8"))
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
assert len(sources)==2 and len(p["pinned_rows"])==44 and sum(len(r["tokens"]) for r in p["pinned_rows"])==47
for r in p["pinned_rows"]: assert all(t in sources[r["source"]][r["segment"]] for t in r["tokens"]),r["segment"]
assert all("Āmantā" in sources["TEXT1"][f"ya9.1.2:{n}.1"] for n in range(1,13))
assert all("Avasesā dhammā na" in sources["TEXT1"][f"ya9.1.2:{n}.1"] for n in (15,18,21,24,27,30,45,48,51))
assert all("No." in sources["TEXT2"][f"ya9.2.1:{n}.1"] for n in (1,2,19,20))
assert all("Āmantā" in sources["TEXT2"][f"ya9.2.1:{n}.1"] for n in (11,12,13,16))
assert len(p["negative_cases"])==4 and len(p["maps"])==len(p["cases"])==7
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R38: 2 pinned texts, 44 clauses, 47 token checks, explicit remainder and scope counters, seven anchors, 12 lanes.")
