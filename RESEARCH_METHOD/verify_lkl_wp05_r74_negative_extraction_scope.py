#!/usr/bin/env python3
"""Verify explicit negative extraction labels and separate tally."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R74_NEGATIVE_EXTRACTION_AND_COUNT_SCOPE.json").read_text(encoding="utf-8"))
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
def code(s): return "".join("A" if x.lower().startswith("aku") else "U" if x.lower().startswith("aby") else "K" for x in s.split() if x!="ca")
pairs=[]; counts=[]
for i in p["heads"]:
    m=re.match(r"(.+?) dhamm(?:o|ā) (.+?) dhammassa (.+)",row(i)); assert m,i
    pairs.append(code(m[1])+":"+code(m[2])); counts.append(m[3].count("paccayena") if i<=1050 else len(m[3].strip().split(", ")))
assert pairs==p["pairs"] and counts==p["local_counts"]
from collections import Counter
assert Counter(x.split()[-1] for x in row(1056).strip().rstrip(".").split(", "))==p["tally_distribution"]
assert "Hetuyā satta" in row(889) and "Nahetuyā pannarasa" in row(1056)
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R74: 15 explicit negative extraction heads, 24 tally entries, not arithmetic complements.")
