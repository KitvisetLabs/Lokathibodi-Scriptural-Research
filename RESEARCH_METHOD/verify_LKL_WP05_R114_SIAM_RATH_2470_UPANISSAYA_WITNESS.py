#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R114_SIAM_RATH_2470_UPANISSAYA_WITNESS.json").read_text(encoding="utf-8"))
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
for r in p["pinned_rows"]: assert all(v in sources[r["source"]][r["segment"]] for v in r["tokens"])
e=p["print_evidence"]; row=sources["T2"]["patthana1.2:1291.1"]
assert row.lower().startswith(e["root"]) and row.strip().rstrip(".").endswith(", ".join(e["tail"]))
assert e["visually_checked"] and e["section"]==881 and e["printed_page"]==290 and e["index_zero"]==302 and len(e["sha256"])==64
assert all(e[k] is None for k in ("copy_identity","manuscript_independence","original_reading"))
z=e["decisive_support"]; row2=sources["T2"]["patthana1.2:1274.1"]
assert row2.lower().startswith("upanissaya anantara samanantara āsevana atthi vigatanti")
assert z["root"]=="upanissaya anantara samanantara āsevana natthi vigatanti" and not row2.lower().startswith(z["root"]) and row2.strip().rstrip(".").endswith(", ".join(z["tail"]))
assert z["visually_checked"] and z["section"]==867 and z["printed_page"]==286 and z["index_zero"]==298 and len(z["render"]["pixel_sha256"])==64
assert "samanantara" in z["root"] and "samanantara" not in e["online_mirror"]["root"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None and not p["conditions"]["source_emendation"]
print("R114: later printed decisive-support root vs modern digital and mirror omission, no lineage claim.")
