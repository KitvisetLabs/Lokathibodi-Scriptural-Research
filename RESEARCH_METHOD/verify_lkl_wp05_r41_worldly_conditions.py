#!/usr/bin/env python3
"""Check pinned worldly condition terms and event/response distinction."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R41_WORLDLY_CONDITIONS.json").read_text(encoding="utf-8"))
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
assert len(sources)==3 and len(p["pinned_rows"])==21
for r in p["pinned_rows"]: assert all(t in sources[r["source"]][r["segment"]] for t in r["tokens"]),r["segment"]
assert sources["T1"]["an8.5:1.3"]==sources["T2"]["an8.6:1.3"]
a,b=sources["T2"]["an8.6:2.1"],sources["T2"]["an8.6:2.2"]
assert a.split("uppajjati ")[1]==b.split("uppajjati ")[1]
assert len(a.split("uppajjati ")[1].strip().rstrip(".").split())==p["ordered_count"]==8
assert p["paired_responses"]==4 and len(p["maps"])==len(p["cases"])==7
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R41: three pinned texts, 21 clauses, eight same events, four paired responses, seven corpus links, 12 lanes.")
