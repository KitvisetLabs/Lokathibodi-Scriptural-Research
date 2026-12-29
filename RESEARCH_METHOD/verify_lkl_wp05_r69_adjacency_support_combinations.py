#!/usr/bin/env python3
"""Verify adjacent condition set and scope/parallel distinctions."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R69_ADJACENCY_COARISING_SUPPORT_COMBINATIONS.json").read_text(encoding="utf-8"))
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
for k,i in [("immediate",913),("contiguous",916),("coarising",919),("mutual",923),("support",927)]: assert len(row(i).strip().rstrip(".").split(", "))==p["branch_counts"][k],i
assert row(913).replace("Anantarapaccayā samanantare","Samanantarapaccayā anantare")==row(916)
assert row(914).replace("Anantara samanantara","Samanantara anantara")==row(917)
for i,j in [(920,930),(921,931)]:
    assert row(i).replace("Sahajāta aññamañña nissaya","Nissaya sahajāta aññamañña").replace("Sahajāta nissaya","Nissaya sahajāta")==row(j)
    assert row(i).count(". ")==row(j).count(". ")==5
assert "vippayutte tīṇi" in row(919) and "vippayutte pañca" in row(927) and "vippayutte ekaṁ" in row(923)
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R69: exact label-order parallels and subset/whole count differences; 12 anchors.")
