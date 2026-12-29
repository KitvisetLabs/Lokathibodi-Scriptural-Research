#!/usr/bin/env python3
"""Verify immediate-condition feeling scope and explicit alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R111_VEDANATTIKA_IMMEDIATE_CONDITION.json").read_text(encoding="utf-8"))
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
import sys
sources={r["id"]:json.loads(read(r["url"],r["blob"])) for r in p["primary_sources"]}
c=sources["T3"]
for r in p["pinned_rows"]: assert all(v in c[r["segment"]] for v in r["tokens"]),r["segment"]
def row(i): return c[f"patthana1.3:{i}.1"]
for i in p["conditions"]["same_feeling"]: assert "purimā purimā" in row(i) and "pacchimānaṁ pacchimānaṁ" in row(i)
terms={"pleasant":"sukhāya","painful":"dukkhāya","neutral":"adukkhamasukhāya"}
for i,a,b in p["conditions"]["changes"]:
    assert row(i).lower().startswith(terms[a]) and "sampayutto dhammo "+terms[b] in row(i) and "anantarapaccayena" in row(i)
assert all("cuticittaṁ" in row(i) and "upapatticittassa" in row(i) for i in p["conditions"]["rebirth"])
assert all("…" in row(i) for i in p["conditions"]["abbreviation"])
for r in p["maps"]: assert r["anchor"].lower() in read(r["url"],r["blob"]).lower(),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None and not p["conditions"]["source_emendation"]
print("R111: same-feeling and changed-feeling immediate-condition distinctions, explicit doctrinal boundaries.")
