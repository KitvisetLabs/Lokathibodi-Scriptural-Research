#!/usr/bin/env python3
"""Verify resultant/nutriment/faculty scope and exact spacing comparisons."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R71_RESULT_NUTRIMENT_FACULTY_COMBINATIONS.json").read_text(encoding="utf-8"))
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
for r in p["pinned_rows"]: assert all(v in sources[r["source"]][r["segment"]] for v in r["tokens"]),r["segment"]
def row(i): return b[f"patthana1.2:{i}.1"]
for r in p["pair_counts"]: assert len(row(r["row"]).strip().rstrip(".").split(", "))==r["n"]
assert row(950).count("ekaṁ")==14 and row(951).count(". ")==5
for r in p["compounds"]:
    for i,n in zip(r["rows"],r["n"]): assert row(i).count(". ")==n and f"—{n}]" in row(i),i
assert row(955).replace("Āhāra","Indriya")==row(967)
assert row(956).replace("Āhārasahajāta","Āhāra sahajāta").replace("Āhāra","Indriya")==row(968)
for i,j in [(959,975),(960,976)]: assert row(i).replace("Āhāra","Indriya").replace("indriya","āhāra")==row(j)
assert "purejāte" not in row(953) and "purejāte ekaṁ" in row(964)
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R71: 14/11/14 pair counts, 13 groups, exact parallels with explicit spacing variation and earlier-arising exception.")
