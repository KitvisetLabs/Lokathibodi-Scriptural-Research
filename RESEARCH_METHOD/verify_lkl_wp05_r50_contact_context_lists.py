#!/usr/bin/env python3
"""Check complete nutriment/contact/mind lists and punctuation variant."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R50_CONTACT_CONTEXT_LISTS.json").read_text(encoding="utf-8"))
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
assert len(sources)==1 and len(p["pinned_rows"])==30
for r in p["pinned_rows"]: assert all(t in sources[r["source"]][r["segment"]] for t in r["tokens"]),r["segment"]
d=sources["V"]; ls={r["segment"]:r for r in p["lists"]}
assert len(ls)==21
for r in p["lists"]:
    raw=d[r["segment"]].strip().rstrip("—")
    assert raw==r["raw"]
    if r["segment"]=="vb18:27.2":
        assert len(raw.split(", "))==6 and "Cakkhusamphasso sotasamphasso" in raw
        raw=raw.replace("Cakkhusamphasso sotasamphasso","Cakkhusamphasso, sotasamphasso")
    assert raw.split(", ")==r["labels"] and len(r["labels"])==r["count"]
for a,b in ((12,26),(13,27),(14,28),(15,29),(16,30),(17,31)):
    assert ls[f"vb18:{a}.2"]["labels"]==ls[f"vb18:{b}.2"]["labels"]
assert ls["vb18:43.2"]["labels"]==ls["vb18:54.2"]["labels"]==ls["vb18:67.2"]["labels"]
assert ls["vb18:55.2"]["labels"]==ls["vb18:68.2"]["labels"] and ls["vb18:56.5"]["labels"]==ls["vb18:69.5"]["labels"]
assert len(p["maps"])==len(p["cases"])==7
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R50: 21 complete lists, nine abbreviation markers, one explicit punctuation variant, seven source links, 12 lanes.")
