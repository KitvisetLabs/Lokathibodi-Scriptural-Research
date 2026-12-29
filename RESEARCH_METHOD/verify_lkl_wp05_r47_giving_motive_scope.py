#!/usr/bin/env python3
"""Check two eightfold textual motivation lists and wisdom classification."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R47_GIVING_MOTIVE_SCOPE.json").read_text(encoding="utf-8"))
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
assert len(sources)==3 and len(p["pinned_rows"])==12
for r in p["pinned_rows"]: assert all(t in sources[r["source"]][r["segment"]] for t in r["tokens"]),r["segment"]
a=sources["T1"]; b=sources["T2"]["an8.33:1.3"]
assert sum("dānaṁ deti" in a[f"an8.31:1.{i}"] for i in range(3,11))==8
assert b.count("dānaṁ deti")==8
assert all(any(x in a[f"an8.31:1.{i}"] for i in range(3,11)) and x in b for x in p["counts"]["shared_explicit_terms"])
assert len(p["maps"])==len(p["cases"])==7
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R47: three pinned texts, 12 clauses, two eight-motive lists, shared terms and seven source anchors, twelve lanes.")
