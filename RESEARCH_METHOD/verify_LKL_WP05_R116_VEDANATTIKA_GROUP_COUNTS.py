#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R116_VEDANATTIKA_GROUP_COUNTS.json").read_text(encoding="utf-8"))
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
for r in p["pinned_rows"]: assert all(v in sources[r["source"]][r["segment"]] for v in r["tokens"]),r["segment"]
mapping={"dve":2,"tīṇi":3,"cattāri":4,"satta":7,"aṭṭha":8}
for i,expected in p["conditions"]["group_counts"].items():
    row=c[f"patthana1.3:{i}.1"]
    found=[mapping[x] for x in re.findall(r"\b(dve|tīṇi|cattāri|satta|aṭṭha)\b",row)]
    assert found==expected,(i,found,expected)
assert "natthi vigatanti tīṇi" in c["patthana1.3:173.1"] and "natthi vigatanti tīṇi" in c["patthana1.3:175.1"]
assert "āsevana atthi vigatanti" in sources["T2"]["patthana1.2:1274.1"] and "upanissaya natthi vigatanti" in sources["T2"]["patthana1.2:1291.1"] and not p["conditions"]["same_context"]
for r in p["maps"]: assert r["anchor"].lower() in read(r["url"],r["blob"]).lower(),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None and not p["conditions"]["source_emendation"]
print("R116: distinct grouped counts and cross-triad parallel root, no emendation.")
