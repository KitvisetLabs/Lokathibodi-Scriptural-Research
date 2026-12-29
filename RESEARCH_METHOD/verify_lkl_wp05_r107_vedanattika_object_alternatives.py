#!/usr/bin/env python3
"""Verify Vedanattika section boundaries and object-conditioned alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R107_VEDANATTIKA_OBJECT_ALTERNATIVES.json").read_text(encoding="utf-8"))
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
def items(i): return c[f"patthana1.3:{i}.1"].split("paccayā ")[-1].split(" (Saṅkhittaṁ.)")[0].strip().rstrip(".").split(", ")
assert items(68)==items(77) and len(items(68))==15
assert all("…pe…" in c[f"patthana1.3:{i}.1"] for i in p["conditions"]["abbreviatedSections"])
assert "paṭisandhikkhaṇe" in c["patthana1.3:85.1"] and "paṭisandhikkhaṇe" not in c["patthana1.3:86.1"] and "paṭisandhikkhaṇe" in c["patthana1.3:87.1"]
assert all("ārammaṇapaccayena" in c[f'patthana1.3:{r["source"]}.1'] for r in p["conditions"]["feeling_cases"])
assert "vippaṭisārissa" in c["patthana1.3:89.1"] and "vippaṭisārissa" not in c["patthana1.3:88.1"]
for r in p["maps"]: assert r["anchor"].lower() in read(r["url"],r["blob"]).lower(),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None and not p["conditions"]["source_emendation"]
print("R107: explicit inverse closure and same-object differing doctrinal response possibilities.")
