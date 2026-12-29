#!/usr/bin/env python3
"""Check primary source and reasoning categories; LM027 hold."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R44_SOURCE_QUALITY_METHOD.json").read_text(encoding="utf-8"))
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
a=sources["T1"]
assert a["an3.65:4.1"]==a["an3.65:26.1"] and a["an3.65:25.3"]==a["an3.65:41.3"]
assert len(sources["T2"]["mn95:14.5"].strip().rstrip("—").split(", "))==5
v=sources["T3"]
assert v["vb16:250.3"].replace("parato assutvā","parato sutvā")==v["vb16:251.3"]
assert len(p["maps"])==len(p["cases"])==7
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
q=p["quality"]; assert q["held_rows"]+q["remaining_unverified"]==q["total_raw"]==5280 and q["manual_exceptions"]==0 and not q["raw_citation_allowed"] and q["verified_usable_count"] is None
print("R44: three pinned primary texts, 21 clauses, repeated grounds and wisdom modes, source-quality hold, seven anchors, twelve lanes.")
