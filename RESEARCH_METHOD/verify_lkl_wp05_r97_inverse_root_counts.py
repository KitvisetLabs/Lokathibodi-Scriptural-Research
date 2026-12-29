#!/usr/bin/env python3
"""Verify inverse root count scopes and food/faculty alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R97_INVERSE_ROOT_COUNTS.json").read_text(encoding="utf-8"))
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
def items(i): return row(i).split("paccayā ")[-1].split(" …pe…")[0].split(" (Saṅkhittaṁ.)")[0].strip().rstrip(".").split(", ")
for i,j in p["pairs"]: assert items(i)==items(j),(i,j)
assert [len(items(i)) for i in range(1577,1590)]==p["conditions"]["printedCounts"]
assert items(1587)==["indriye ekaṁ","atthiyā ekaṁ","avigate ekaṁ"]
assert items(1589)==["āhāre ekaṁ","atthiyā ekaṁ","avigate ekaṁ"]
assert all("…pe…" in row(i) for i in p["conditions"]["abbreviated"])
assert "mūlakaṁ" in row(1586) and "mūlakaṁ" in row(1588)
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R97: 13 printed count scopes, five counterpart pairs and food/faculty alternatives.")
