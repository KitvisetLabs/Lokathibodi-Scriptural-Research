#!/usr/bin/env python3
"""Check conditional case counts and explicit exclusions."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R51_CONDITION_CASE_CONTEXT.json").read_text(encoding="utf-8"))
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
assert len(sources)==2 and len(p["pinned_rows"])==35
for r in p["pinned_rows"]: assert all(t in sources[r["source"]][r["segment"]] for t in r["tokens"]),r["segment"]
a=sources["T1"]; b=sources["T2"]
assert a["patthana1.1:2.1"].strip().rstrip(".").split(", ")==p["global_relations"] and len(p["global_relations"])==24
assert b["patthana1.2:56.1"].strip().rstrip(".").split(", ")==p["summary_pairs"] and len(p["summary_pairs"])==23
from collections import Counter
assert dict(Counter(x.split()[-1] for x in p["summary_pairs"]))==p["counts"]
assert "pacchājātapaccayo" in p["global_relations"] and not any("pacchājāt" in x for x in p["summary_pairs"])
for start,end,rel in ((1,5,"hetupaccayā"),(6,8,"ārammaṇapaccayā"),(9,13,"adhipatipaccayā"),(15,19,"sahajātapaccayā"),(20,22,"aññamaññapaccayā"),(87,88,"nahetupaccayā"),(89,93,"naārammaṇapaccayā")):
    assert sum(b[f"patthana1.2:{n}.1"].count("uppajjati "+rel)+b[f"patthana1.2:{n}.1"].count("uppajjanti "+rel) for n in range(start,end+1))==p["selected_relation_heading_occurrences"][rel]
assert len(p["maps"])==len(p["cases"])==9
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R51: 24 global vs 23 contextual relations, seven actual condition counts, nine source/corpus anchors.")
