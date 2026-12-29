#!/usr/bin/env python3
"""Verify path closure and association/disassociation roots."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R94_MIXED_PATH_ASSOCIATION_CLOSURE.json").read_text(encoding="utf-8"))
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
for i,j in p["abbrevPairs"]: assert items(i)==items(j) and "…pe…" in row(i) and "…pe…" in row(j)
for i,j in p["fullPairs"]: assert items(i)==items(j)
assert [len(items(i)) for i in [1524,1528,1529,1530,1531,1532]]==p["conditions"]["rootCounts"]
assert all(x.split()[-1]=="tīṇi" for x in items(1524)) and "nanissaye tīṇi" in items(1528) and "napurejāte tīṇi" in items(1528)
assert "vipākaṁ indriya" in row(1513) and "na ārammaṇe ekaṁ" in row(1520)
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R94: nine printed, four full matching tails; path and association closures.")
