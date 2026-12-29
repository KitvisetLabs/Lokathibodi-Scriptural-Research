#!/usr/bin/env python3
"""Check pinned faculty Yamaka 22 descriptors, designation and scope, not doctrine or efficacy."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R40_FACULTY_YAMAKA.json").read_text(encoding="utf-8"))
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
assert len(sources)==4 and len(p["pinned_rows"])==70 and sum(len(r["tokens"]) for r in p["pinned_rows"])==122
for r in p["pinned_rows"]: assert all(t in sources[r["source"]][r["segment"]] for t in r["tokens"]),r["segment"]
a=sources["TEXT1"]["ya10.1.1:2.1"].split("—")[1].strip().rstrip(".").split(", ")
b=sources["TEXT4"]["vb5:1.2"].strip().rstrip(".").split(", ")
assert a==b==p["list"] and len(a)==len(set(a))==p["ordered_match_count"]==22
assert p["designation_counts"]=={"affirmative":36,"qualified":4,"negative":4}
assert all("No." in sources["TEXT2"][f"ya10.1.2:{n}.1"] for n in (16,17,18,19))
assert len(p["negative_cases"])==4 and len(p["maps"])==len(p["cases"])==7
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R40: 4 pinned texts, 70 clauses, 122 checks, 22 ordered labels, 44 designation cases, seven anchors, 12 lanes.")
