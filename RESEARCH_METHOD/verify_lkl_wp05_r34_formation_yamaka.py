#!/usr/bin/env python3
"""Check pinned formation Yamaka identity/co-arising context and anchors, not doctrine or efficacy."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R34_FORMATION_YAMAKA.json").read_text(encoding="utf-8"))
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
assert len(sources)==3 and len(p["pinned_rows"])==31 and sum(len(r["tokens"]) for r in p["pinned_rows"])==48
for r in p["pinned_rows"]: assert all(t in sources[r["source"]][r["segment"]] for t in r["tokens"]),r["segment"]
from collections import Counter
assert dict(Counter(r["classification"] for r in p["pinned_rows"]))=={"definition":1,"identity_negative":12,"remainder":6,"coarising_affirmative":4,"coarising_qualified":8}
assert all("No." in sources["YA62"][f"ya6.1.2:{n}.1"] for n in (1,2,3,4,5,6,55,56,57,58,59,60))
assert all("Āmantā" in sources["YA63"][f"ya6.2.1:{n}.1"] for n in (5,8,15,18))
assert len(p["negative_cases"])==4 and len(p["maps"])==len(p["cases"])==7
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R34: 3 pinned texts, 31 clauses, 48 token checks, identity vs arising, seven anchors, 12 lanes.")
