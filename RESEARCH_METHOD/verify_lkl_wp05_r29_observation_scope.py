#!/usr/bin/env python3
"""Check pinned observation scope and distinct predicates and base anchors, not doctrine or efficacy."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R29_OBSERVATION_SCOPE.json").read_text(encoding="utf-8"))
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
s=json.loads(read(p["primary"]["url"],p["primary"]["blob"]))
assert len(p["pinned_rows"])==25 and sum(len(r["tokens"]) for r in p["pinned_rows"])==63
for r in p["pinned_rows"]: assert all(t in s[r["segment"]] for t in r["tokens"]),r["segment"]
assert [s[k].count("pajānāti") for k in p["feeling"]]==[9,9,9]
assert [s[k].count("pajānāti") for k in p["cognition"]]==[16,16,16]
assert len(set(s[k] for k in p["world"]))==4 and len(set(s[k] for k in p["world_common"]))==1
assert len(set(s[k] for k in p["equal_definition"]))==1
for h,f in (("vb7:22.2","vb7:23.1"),("vb7:24.2","vb7:25.1"),("vb7:26.2","vb7:27.1")):
    assert "pahānaṁ" in s[h] and "anuppādo" in s[h] and "bhāvanāya pāripūrī" in s[f] and "pahānaṁ" not in s[f]
assert len(p["negative_cases"])==4 and len(p["maps"])==len(p["cases"])==8
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R29: 63 exact terms, three 9 and three 16 recognition counts, four world definitions and common descriptor, distinct hindrance/factor predicates; eight anchors, 12 lanes.")
