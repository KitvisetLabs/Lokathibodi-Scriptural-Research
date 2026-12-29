#!/usr/bin/env python3
"""Check object condition complete 3x3 grid and different textual responses."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R58_OBJECT_CONDITION_RESPONSE_GRID.json").read_text(encoding="utf-8"))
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
b=sources["T2"]
for r in p["pinned_rows"]: assert all(v in b[r["segment"]] for v in r["tokens"]),r["segment"]
def code(x): return "A" if x.lower().startswith("aku") else "U" if x.lower().startswith("aby") else "K"
for r in p["grid"]:
    m=re.match(r"(akusalo|kusalo|abyākato) dhammo (akusalassa|kusalassa|abyākatassa) dhammassa ārammaṇapaccayena paccayo—",b[r["segment"]],flags=re.I)
    assert m and code(m[1])+code(m[2])==r["pair"]
assert {r["pair"] for r in p["grid"]}=={x+y for x in "KAU" for y in "KAU"}
a=b["patthana1.2:717.1"]; c=b["patthana1.2:718.1"]
assert a.split("—")[1].split(" taṁ ")[0]==c.split("—")[1].split(" taṁ ")[0]
assert "taṁ paccavekkhati" in a and "taṁ assādeti abhinandati" in c
for r in p["lexical_counts"]: assert [b[r["segment"]].count(w) for w in p["lexical_terms"]]==r["counts"]
assert [r["counts"] for r in p["lexical_counts"]]==[[3,3,3,3,3],[2,5,5,5,5],[2,2,2,2,2]]
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R58: object-condition nine pairs, shared activity prefix and distinct responses, three counted lexical vectors; 12 anchors.")
