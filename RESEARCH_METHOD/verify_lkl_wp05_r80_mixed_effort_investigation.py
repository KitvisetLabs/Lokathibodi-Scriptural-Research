#!/usr/bin/env python3
"""Verify mixed effort/investigation paired tails and counts."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R80_MIXED_EFFORT_INVESTIGATION.json").read_text(encoding="utf-8"))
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
def items(i): return re.split(r"(?:paccayā |(?:anti|īti) )",row(i))[-1].split(" [")[0].strip().rstrip(".").split(", ")
for i,j in p["pairs"]:
    left=[x.split()[0] for x in items(i)]
    right=[x.split()[0] for x in items(j)]
    assert [x for x in left if x!=p["conditions"]["removed_label"]]==right
    assert row(j).startswith("Adhipati hetu")
assert set(x.split()[-1] for x in items(1204))=={"satta","tīṇi"}
assert set(x.split()[-1] for x in items(1210))=={"cattāri","dve"}
for i in range(1207,1210):
    assert all(x.split()[-1]=="ekaṁ" for x in items(i)+items(i+6))
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R80: six effort/investigation paired labels, nonresultant countercase, resultant counts retained.")
