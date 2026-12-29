#!/usr/bin/env python3
"""Check pinned Athan crosswalk, intention, timing and non-hostility, not doctrine or efficacy."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R39_ATHAN_CROSSWALK.json").read_text(encoding="utf-8"))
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
assert len(sources)==3 and len(p["pinned_rows"])==12 and sum(len(r["tokens"]) for r in p["pinned_rows"])==30
for r in p["pinned_rows"]: assert all(t in sources[r["source"]][r["segment"]] for t in r["tokens"]),r["segment"]
assert all("averena abyāpajjena" in sources["TEXT3"][f"vb13:{n}"] for n in ("1.3","1.5","1.7","1.9"))
assert all(x in sources["TEXT2"]["an6.63:36.3"] for x in ("diṭṭheva dhamme","upapajje","apare vā pariyāye"))
assert len(p["negative_cases"])==4 and len(p["maps"])==len(p["cases"])==7
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
assert all(p["formula_scope"][k] is None for k in ("actual_reflection","actual_kc_effect","actual_person_score"))
print("R39: 3 pinned primary texts, 12 clauses, 30 token checks, seven public anchors, 12 lanes; no empirical reflection claim.")
