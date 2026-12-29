#!/usr/bin/env python3
"""Check pinned path list and context terms and base anchors, not doctrine or efficacy."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R19_PATH.json").read_text(encoding="utf-8"))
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
sources={r["id"]:json.loads(read(r["url"],r["blob"])) for r in p["primary"]}
assert len(sources)==2 and len(p["pinned_rows"])==11
assert sum(len(r["tokens"]) for r in p["pinned_rows"])==37
for r in p["pinned_rows"]:
    assert all(t in sources[r["source"]][r["segment"]] for t in r["tokens"]),r["segment"]
def terms(x): return [v.strip().rstrip(".") for v in sources[x[0]][x[1]].strip().split(",")]
full=[terms(x) for x in p["lists"]["full"]]
sub=[terms(x) for x in p["lists"]["subset"]]
assert len(full)==2 and len(sub)==5
assert all(x==full[0] and len(x)==8 for x in full)
assert all(x==sub[0] and len(x)==5 for x in sub)
assert set(full[0])-set(sub[0])==set(p["lists"]["omitted"])
assert set(sub[0])<=set(full[0])
assert len(p["maps"])==6 and len(p["cases"])==6 and len(p["negative_cases"])==3
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R19: 37 terms, seven ordered actual lists, three exact omissions, six base anchors, 12 lanes.")
