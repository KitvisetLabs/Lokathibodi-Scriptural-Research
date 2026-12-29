#!/usr/bin/env python3
"""Check pinned jhāna factor list terms and base anchors, not doctrine or efficacy."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R21_JHANA.json").read_text(encoding="utf-8"))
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
assert len(p["pinned_rows"])==13 and sum(len(r["tokens"]) for r in p["pinned_rows"])==35
for r in p["pinned_rows"]: assert all(t in s[r["segment"]] for t in r["tokens"]),r["segment"]
def terms(x): return [t.strip().rstrip(".") for t in s[x].strip().split(",")]
a=[terms(x) for x in p["lists"]["four"]]
b=[terms(x) for x in p["lists"]["five"]]
assert [len(x) for x in a]==p["lists"]["counts4"]==[5,3,2,2]
assert [len(x) for x in b]==p["lists"]["counts5"]==[5,4,3,2,2]
assert a==[b[i] for i in p["lists"]["alignment"]]
assert b[1]==p["lists"]["inserted_factor_list"] and b[1]==b[0][1:]
assert a[2]!=a[3] and len(a[2])==len(a[3])==2
assert len(p["maps"])==6 and len(p["cases"])==6 and len(p["negative_cases"])==3
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R21: nine exact lists, four matched stages, one intermediate stage, 35 terms, six base anchors; 12 lanes.")
