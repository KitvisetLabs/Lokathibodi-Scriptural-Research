#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R119_VEDANATTIKA_NEGATIVE_ENUMERATION.json").read_text(encoding="utf-8"))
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
assert all("ārammaṇapaccayena" in row(i) and "upanissayapaccayena" in row(i) for i in p["conditions"]["nine_pairs"])
assert [i for i in p["conditions"]["nine_pairs"] if "sahajātapaccayena" in row(i)]==p["conditions"]["coarising"]
assert [i for i in p["conditions"]["nine_pairs"] if "kammapaccayena" not in row(i)]==p["conditions"]["without_explicit_kamma"]
neg=row(220).strip().rstrip(".").split(", ");pos=row(154).strip().rstrip(".").split(", ");inv=row(231).split("paccayā ")[1].strip().rstrip(".").split(", ")
assert len(neg)==24 and all(x.endswith("nava") for x in neg) and len(pos)==21 and inv==pos[1:] and len(inv)==20
assert all("…" in row(i) for i in p["conditions"]["abbreviated"])
assert all("Yathā kusalattikassa" in row(i) for i in p["conditions"]["delegated_expansion"])
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None and not p["conditions"]["source_emendation"]
print("R119: nine explicit pairs, 24 negative labels and exact 20-tail inverse agreement.")
