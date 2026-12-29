#!/usr/bin/env python3
"""Verify feeling alternatives and predominance scope."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R108_FEELING_OBJECT_PREDOMINANCE.json").read_text(encoding="utf-8"))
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
def row(i): return c[f"patthana1.3:{i}.1"]
for i,target in zip(p["conditions"]["neutral_object_responses"],["adukkhamasukhāya","sukhāya","dukkhāya"]):
    assert row(i).startswith("Adukkhamasukhāya") and ("sampayutto dhammo "+target) in row(i)
assert "vippaṭisārissa" in row(96) and "rāgo uppajjati" in row(94) and "rāgo uppajjati" in row(95)
assert all("ārammaṇādhipati, sahajātādhipati" in row(i) for i in p["conditions"]["predominance_dual"])
assert all("garuṁ katvā" in row(i) and "rāgo uppajjati" in row(i) for i in p["conditions"]["object_predominance"])
assert all("Sahajātādhipati" in row(i) and "garuṁ katvā" not in row(i) for i in p["conditions"]["coarising_predominance"])
assert c["patthana1.3:109.0"].strip()=="Anantara"
for r in p["maps"]: assert r["anchor"].lower() in read(r["url"],r["blob"]).lower(),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None and not p["conditions"]["source_emendation"]
print("R108: neutral object alternatives and explicitly distinct modes of predominance.")
