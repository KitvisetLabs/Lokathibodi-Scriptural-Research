#!/usr/bin/env python3
"""Verify negative root list distributions and prefix scope."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R76_NEGATIVE_ROOT_SCOPE_COMPARISON.json").read_text(encoding="utf-8"))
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
from collections import Counter
for r in p["distributions"]:
    items=row(r["row"]).split("…pe…")[0].strip().split(", "); assert len(items)==23
    assert Counter(x.split()[-1] for x in items)==r["counts"],r["row"]
nums={"pannarasa":15,"terasa":13,"ekādasa":11,"nava":9,"satta":7,"pañca":5}
for r in p["catukka"]:
    m=re.search(rf"(?<!\w){r['term']} (\w+)",row(r["row"])); assert m and nums[m[1]]==r["count"]
assert "napacchājāte nava" in row(1078) and "napacchājāte ekādasa" in row(1082)
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None and p["conditions"]["omission_not_reconstructed"]
print("R76: six 23-entry negative root lists and five different same-depth support counts.")
