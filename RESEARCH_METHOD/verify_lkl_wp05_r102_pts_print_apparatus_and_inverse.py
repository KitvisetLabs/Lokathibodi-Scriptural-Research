#!/usr/bin/env python3
"""Verify inverse scopes and print evidence metadata; optional scan hash check."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R102_PTS_PRINT_APPARATUS_AND_INVERSE.json").read_text(encoding="utf-8"))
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
import sys
sources={r["id"]:json.loads(read(r["url"],r["blob"])) for r in p["primary_sources"]}
b=sources["T2"]
for r in p["pinned_rows"]: assert all(v in sources[r["source"]][r["segment"]] for v in r["tokens"]),r["segment"]
def row(i): return b[f"patthana1.2:{i}.1"]
def items(i): return row(i).split("paccayā ")[-1].split(" …pe…")[0].split(" (Saṅkhittaṁ.)")[0].split(" (yathā")[0].strip().rstrip(".").split(", ")
for i,j in p["pairs"]: assert items(i)==items(j),(i,j)
c=p["conditions"]
assert [len(items(i)) for i in c["ids"]]==c["counts"]
assert items(1637)==["āhāre ekaṁ","atthiyā ekaṁ","avigate ekaṁ"] and items(1587)==["indriye ekaṁ","atthiyā ekaṁ","avigate ekaṁ"]
e=p["print_evidence"]
assert [r["page"] for r in e["pages"]]==[210,211] and all(r["visually_checked"] for r in e["pages"])
assert [r["footnote"] for r in e["pages"]]==[2,4] and e["manuscript_independence"] is None
if "--scan-hashes" in sys.argv:
    for r in e["pages"]:
        with urlopen(r["url"],timeout=30) as f: raw=f.read()
        assert len(raw)==r["bytes"] and hashlib.sha256(raw).hexdigest()==r["sha256"]
for r in p["maps"]: assert r["anchor"].lower() in read(r["url"],r["blob"]).lower(),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and c["actual_empirical_validation"] is None and not c["source_emendation"]
print("R102: seven printed-tail comparisons, manually inspected print apparatus, scan provenance (optional byte check).")
