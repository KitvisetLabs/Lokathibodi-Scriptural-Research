#!/usr/bin/env python3
"""Verify disassociation/presence full counterparts and punctuation variant."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R95_MIXED_DISASSOCIATION_PRESENCE.json").read_text(encoding="utf-8"))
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
assert len(items(1543))==22 and len(items(1545))==21
assert "navippayutte cattāri" in items(1546) and "navippayutte tīṇi" in items(1547)
assert len(items(1560))==p["conditions"]["printedCount1560"]
normalized=", ".join(items(1560)).replace("nasamanantare ekaṁ nasahajāte","nasamanantare ekaṁ, nasahajāte").split(", ")
assert len(normalized)==p["conditions"]["normalizedTermCount1560"] and normalized==items(1271)==items(1283)
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R95: 26 exact full counterparts and one punctuation-normalized comparison.")
