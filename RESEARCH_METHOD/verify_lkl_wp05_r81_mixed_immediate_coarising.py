#!/usr/bin/env python3
"""Verify mixed immediacy and coarising pair/abbreviation boundaries."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R81_MIXED_IMMEDIATE_COARISING.json").read_text(encoding="utf-8"))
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
for i,j in p["pairs"]: assert items(i)==items(j)
for i,n in p["counts"]: assert len(items(i))==n
assert "naāsevane pañca" in items(1217) and all(not x.startswith("naāsevane ") for x in items(1219)) and all(x.split()[-1]=="tīṇi" for x in items(1219))
assert all(not x.startswith("nakamme ") for x in items(1220)) and all(x.split()[-1]=="ekaṁ" for x in items(1220))
assert "…pe…" in row(1228) and p["conditions"]["abbreviation_retained"] is True
assert "nasampayutte ekaṁ" in items(1229) and all(not x.startswith("nasampayutte ") for x in items(1230))
assert all(x.split()[-1]=="ekaṁ" for i in range(1233,1238) for x in items(i))
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R81: five literal paired tails, positive repetition/kamma exclusions and coarising abbreviation retained.")
