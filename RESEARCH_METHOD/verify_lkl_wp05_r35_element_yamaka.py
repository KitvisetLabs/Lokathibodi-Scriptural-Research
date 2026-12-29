#!/usr/bin/env python3
"""Check pinned element Yamaka membership, template and lexical exclusions, not doctrine or efficacy."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R35_ELEMENT_YAMAKA.json").read_text(encoding="utf-8"))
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
assert len(sources)==4 and len(p["pinned_rows"])==36 and sum(len(r["tokens"]) for r in p["pinned_rows"])==56
for r in p["pinned_rows"]: assert all(t in sources[r["source"]][r["segment"]] for t in r["tokens"]),r["segment"]
a=sources["TEXT1"]["ya4.1.1:2.1"].split("—")[1].strip().rstrip(".").split(", ")
b=sources["TEXT4"]["vb3:32.2"].strip().rstrip(".").split(", ")
assert a==p["lists"]["yamaka"] and b==p["lists"]["vibhanga"]
assert len(a)==len(b)==len(set(a))==len(set(b))==p["lists"]["membership_count"]==18 and set(a)==set(b)
assert sum(x==y for x,y in zip(a,b))==p["lists"]["same_position_count"]==4
assert all("Āmantā" in sources["TEXT2"][f"ya4.1.2:{n}.1"] for n in (3,6,12,15,19,22,29,34,7,8,24,25,30,31))
assert len(p["negative_cases"])==4 and len(p["maps"])==len(p["cases"])==7
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R35: four pinned texts, 36 clauses, 56 token checks, exact 18-element membership and template limits, seven anchors, 12 lanes.")
