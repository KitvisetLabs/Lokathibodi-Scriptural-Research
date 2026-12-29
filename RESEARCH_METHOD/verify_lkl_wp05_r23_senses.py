#!/usr/bin/env python3
"""Check pinned sense lists and conditional predicates and base anchors, not doctrine or efficacy."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R23_SENSES.json").read_text(encoding="utf-8"))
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
assert len(p["pinned_rows"])==18 and sum(len(r["tokens"]) for r in p["pinned_rows"])==67
for r in p["pinned_rows"]: assert all(t in s[r["segment"]] for t in r["tokens"]),r["segment"]
a,b,c=[s[k].strip().rstrip(".").split(", ") for k in p["lists"]]
assert len(a)==len(b)==len(c)==12 and a==c and a!=b and set(a)==set(b) and len(set(a))==12
assert [r["segment"] for r in p["pinned_rows"] if r["segment"].startswith("vb2:58.")]==["vb2:58.1","vb2:58.2","vb2:58.3"]
assert len(p["negative_cases"])==3 and len(p["maps"])==len(p["cases"])==6
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R23: 67 pinned terms, 12-member reordered lists, distinct predicates, six anchors and 12 lane handoffs.")
