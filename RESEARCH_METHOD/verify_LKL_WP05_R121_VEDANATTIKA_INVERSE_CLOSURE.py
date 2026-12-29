#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R121_VEDANATTIKA_INVERSE_CLOSURE.json").read_text(encoding="utf-8"))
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
import sys
sources={r["id"]:json.loads(read(r["url"],r["blob"])) for r in p["primary_sources"]}
c=sources["T3"]
for r in p["pinned_rows"]: assert all(v in c[r["segment"]] for v in r["tokens"]),r["segment"]
def row(i): return c[f"patthana1.3:{i}.1"]
for i,j in p["conditions"]["paired_inverse"]:
    assert "saupanissaya" in c[f"patthana1.3:{i}.0"] and "sakamma" in c[f"patthana1.3:{j}.0"]
    assert "naupanissaya" in row(i) and row(i).strip().endswith("kamme aṭṭha.") and "nakammapaccayā" in row(j) and row(j).strip().endswith("upanissaye nava.")
assert all(("…" in row(i) or "saṅkhittaṁ" in row(i)) for i in p["conditions"]["abbreviated"])
assert "…" not in row(241) and "ārammaṇe nava" in row(239) and "ārammaṇe nava" not in row(240)
assert row(244).strip()=="Paccanīyānulomaṁ." and row(245).strip()=="Vedanāttikaṁ niṭṭhitaṁ."
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None and not p["conditions"]["source_emendation"]
print("R121: explicit inverse heading/body contrast and Vedanāttika closure.")
