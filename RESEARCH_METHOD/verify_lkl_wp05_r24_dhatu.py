#!/usr/bin/env python3
"""Check pinned distinct element schemes and conditional relations and base anchors, not doctrine or efficacy."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R24_DHATU.json").read_text(encoding="utf-8"))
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
assert len(p["pinned_rows"])==25 and sum(len(r["tokens"]) for r in p["pinned_rows"])==78
for r in p["pinned_rows"]: assert all(t in s[r["segment"]] for t in r["tokens"]),r["segment"]
a,b,c,d=[s[k].strip().rstrip(".").split(", ") for k in p["lists"]]
assert [len(a),len(b),len(c),len(d)]==[6,6,6,18]
assert len(set(a+b+c))==len(set(d))==18
assert not (set(a+b+c)&set(d))
assert len([d[i:i+3] for i in range(0,len(d),3)])==6
assert all("paṭicca" in s[k] and "uppajjati" in s[k] for k in ("vb3:35.2","vb3:38.2","vb3:41.2","vb3:44.2","vb3:47.2"))
assert len(p["negative_cases"])==4 and len(p["maps"])==len(p["cases"])==9
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R24: 78 terms, two distinct 18-member schemes, five conditioned clauses, nine exact anchors and 12 lane handoffs.")
