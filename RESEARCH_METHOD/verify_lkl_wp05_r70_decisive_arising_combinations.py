#!/usr/bin/env python3
"""Verify decisive support and temporal combination counts."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R70_DECISIVE_SUPPORT_ARISING_COMBINATIONS.json").read_text(encoding="utf-8"))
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
for r in p["pair_counts"]: assert len(row(r["row"]).strip().rstrip(".").split(", "))==r["n"]
for r in p["combo_counts"]: assert row(r["row"]).count(". ")==r["n"]
assert "kamme dve" in row(933) and "upanissaye dve" in row(945)
assert "kammanti dve" in row(934) and "upanissayanti dve" in row(946)
assert row(940)=="Pacchājāta vippayutta atthi avigatanti tīṇi. "
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R70: 13/8/3/5/14 pair counts, compound counts, reciprocal decisive/action scope.")
