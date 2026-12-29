#!/usr/bin/env python3
"""Verify mixed object/predominance paired tails and required label changes."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R79_MIXED_OBJECT_PREDOMINANCE_SCOPE.json").read_text(encoding="utf-8"))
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
for r in p["row_counts"]: assert len(items(r["row"]))==r["n"]
for i,j in p["paired"]: assert items(i)==items(j)
for i in range(1192,1198): assert [x for x in items(i) if x.split()[0] not in p["conditions"]["removed_tail_labels"]]==items(i+6)
assert all(x.split()[-1]=="nava" for x in items(1178)) and "nanissaye ekaṁ" in items(1186) and all(not x.startswith("nanissaye ") for x in items(1187)) and "navippayutte tīṇi" in items(1187) and all(not x.startswith("navippayutte ") for x in items(1188))
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R79: three exact reordered mixed tails and six exact filtered counterparts; scope changes retained.")
