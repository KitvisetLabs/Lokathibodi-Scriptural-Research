#!/usr/bin/env python3
"""Compare explicit local immediate/contiguous clauses."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R60_IMMEDIATE_CONTIGUOUS_CASE_COLLATION.json").read_text(encoding="utf-8"))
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
import re
sources={r["id"]:json.loads(read(r["url"],r["blob"])) for r in p["primary_sources"]}
a=sources["T1"]; b=sources["T2"]
for r in p["pinned_rows"]: assert all(v in sources[r["source"]][r["segment"]] for v in r["tokens"]),r["segment"]
def code(x): return "A" if x.lower().startswith("aku") else "U" if x.lower().startswith("aby") else "K"
for r in p["rows"]:
    x=b[r["immediate"]]; y=b[r["contiguous"]]
    assert x.replace("anantarapaccayena","samanantarapaccayena")==y
    assert x.count("anantarapaccayena")==y.count("samanantarapaccayena")==r["condition_occurrence"]
    assert x.count("…")==y.count("…")==r["ellipsis"]
    m=re.match(r"(akusalo|kusalo|abyākato) dhammo (akusalassa|kusalassa|abyākatassa) dhammassa anantarapaccayena",x,flags=re.I)
    assert m and code(m[1])+code(m[2])==r["pair"]
assert sum(r["condition_occurrence"] for r in p["rows"])==16 and sum(r["ellipsis"] for r in p["rows"])==9
assert {x+y for x in "KAU" for y in "KAU"}-{r["pair"] for r in p["rows"]}=={"KA","AK"}
for r in p["definition_pairs"]: assert a[r["a"]].replace("anantarapaccayena","samanantarapaccayena")==a[r["b"]]
assert sum(a[r["a"]].count("anantarapaccayena") for r in p["definition_pairs"])==7
assert a["patthana1.1:17.1"].replace("anantarā","samanantarā").replace("anantarapaccayena","samanantarapaccayena")==a["patthana1.1:26.1"]
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R60: seven exact label-only pairs, 16 relation mentions, nine ellipses, three parallel definition passages; 12 anchors.")
