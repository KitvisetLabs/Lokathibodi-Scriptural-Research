#!/usr/bin/env python3
"""Verify two Siamese print comparison loci and three-way repetition-root distinction."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R110_SIAMESE_REPETITION_ROOT_VARIANT.json").read_text(encoding="utf-8"))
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
for r in p["pinned_rows"]: assert all(v in sources[r["source"]][r["segment"]] for v in r["tokens"]),r["segment"]
e=p["print_evidence"]
row=sources["T2"]["patthana1.2:1274.1"]
assert row.lower().startswith(e["root"]) and row.strip().rstrip(".").endswith(", ".join(e["bilara_tail"]))
assert e["tail"]==["nonatthiyā tīṇi","novigate tīṇi"] and e["tail"]!=e["bilara_tail"]
assert all(e[k] is None for k in ("exact_K_copy_identity","manuscript_independence","original_reading"))
assert [x["printed"] for x in e["pages"]]==[225,226] and all(x["visually_checked"] for x in e["pages"])
z=e["repetition"]
row2=sources["T2"]["patthana1.2:1291.1"]
assert row2.lower().startswith(z["bilara_root"]) and row2.strip().rstrip(".").endswith(", ".join(e["bilara_tail"]))
assert len({z["root"],z["bilara_root"],z["pts_k_root"]})==3 and z["tail"]==e["tail"] and z["tail"]!=e["bilara_tail"]
assert z["source"]["printed"]==229 and z["source"]["scan_index"]==250 and z["source"]["visually_checked"]
if "--scan-hashes" in sys.argv:
    for r in e["pages"]+[z["source"]]:
        with urlopen(r["url"],timeout=30) as f: raw=f.read()
        assert len(raw)==r["bytes"] and hashlib.sha256(raw).hexdigest()==r["sha256"]
for r in p["maps"]: assert r["anchor"].lower() in read(r["url"],r["blob"]).lower(),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None and not p["conditions"]["source_emendation"]
print("R110: two direct visual loci; three-way root distinction and differing tails.")
