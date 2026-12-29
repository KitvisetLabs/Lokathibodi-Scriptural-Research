#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R112_VEDANATTIKA_COARISING_SUPPORT.json").read_text(encoding="utf-8"))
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
assert all("eko khandho dvinnaṁ khandhānaṁ" in row(i) and "Dve khandhā ekassa" in row(i) for i in p["conditions"]["coarising"])
assert all("Paṭisandhikkhaṇe" in row(i) for i in p["conditions"]["explicit_rebirth"]) and "Paṭisandhikkhaṇe" not in row(118) and "paṭisandhi na labbhati" in row(118)
assert all("ārammaṇūpanissayo, anantarūpanissayo, pakatūpanissayo" in row(i) for i in p["conditions"]["three_support_modes"])
assert all("ārammaṇūpanissayo" not in row(i) and "anantarūpanissayo, pakatūpanissayo" in row(i) for i in p["conditions"]["two_support_modes"])
assert "saddhāpañcamakesu" in row(122) and "avasesesu na kātabbaṁ" in row(122)
assert all("dānaṁ deti" in row(i) for i in p["conditions"]["ethical_alternatives"])
for r in p["maps"]: assert r["anchor"].lower() in read(r["url"],r["blob"]).lower(),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None and not p["conditions"]["source_emendation"]
print("R112: explicit co-arising exclusion, distinct support modes and scope-limited ethical alternatives.")
