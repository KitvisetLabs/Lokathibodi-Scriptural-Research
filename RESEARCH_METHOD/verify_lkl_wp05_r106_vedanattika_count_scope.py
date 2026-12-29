#!/usr/bin/env python3
"""Verify Vedanattika count scope and negative/positive inversion."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R106_VEDANATTIKA_COUNT_SCOPE.json").read_text(encoding="utf-8"))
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
c=sources["T3"]
for r in p["pinned_rows"]: assert all(v in sources[r["source"]][r["segment"]] for v in r["tokens"]),r["segment"]
def items(i): return c[f"patthana1.3:{i}.1"].split("paccayā ")[-1].split(" …pe…")[0].split(" (Saṅkhittaṁ.)")[0].strip().rstrip(".").split(", ")
for i,j in p["conditions"]["pairs"]: assert items(i)==items(j)
for n in ("negative_difference","deep_difference"):
    x=p["conditions"][n]
    assert [v for v in items(x["a"]) if v!=x["removed"]]==items(x["b"])
assert len(items(64))==21 and len(items(66))==20
assert "magge ekaṁ" in items(64) and all(v.endswith("ekaṁ") for v in items(66))
for r in p["maps"]: assert r["anchor"].lower() in read(r["url"],r["blob"]).lower(),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None and not p["conditions"]["source_emendation"]
print("R106: two equal tails, two root-dependent omissions, inverse count contrast.")
