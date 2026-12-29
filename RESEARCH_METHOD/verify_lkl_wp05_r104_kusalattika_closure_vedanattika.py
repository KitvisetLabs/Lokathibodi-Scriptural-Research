#!/usr/bin/env python3
"""Verify closure of Kusalattika and opening Vedanattika distinctions."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R104_KUSALATTIKA_CLOSURE_VEDANATTIKA.json").read_text(encoding="utf-8"))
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
for r in p["pinned_rows"]: assert all(v in sources[r["source"]][r["segment"]] for v in r["tokens"]),r["segment"]
b=sources["T2"]; c=sources["T3"]
assert list(b)[-1]=="patthana1.2:1677.1" and len(c)==p["conditions"]["new_file_segment_count"]
for i,has in p["conditions"]["rebirth_mentions"]:
    assert ("paṭisandhikkhaṇe" in c[f"patthana1.3:{i}.1"])==has
assert "ekaṁ khandhaṁ" in c["patthana1.3:1.1"] and "dve khandhā" in c["patthana1.3:2.1"]
assert "vipāke dve" in c["patthana1.3:13.1"] and "…pe…" in c["patthana1.3:13.1"]
for r in p["maps"]: assert r["anchor"].lower() in read(r["url"],r["blob"]).lower(),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None and not p["conditions"]["source_emendation"]
print("R104: exact Kusalattika closure and scoped Vedanattika opening distinctions.")
