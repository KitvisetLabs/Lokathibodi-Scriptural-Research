#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R133_SUPPORT_SUBTYPE_SCOPE.json").read_text(encoding="utf-8"))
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
for r in p["pinned_rows"]: assert all(v in sources[r["source"]][r["segment"]] for v in r["tokens"])
x=sources["T4"]; c=p["comparison"]
a={x[f"patthana1.4:{i}.1"].split(" ārammaṇapaccayena")[0] for i in range(240,249)}
b={x[f"patthana1.4:{i}.1"].split(" upanissayapaccayena")[0] for i in range(289,306,2)}
assert a==b and len(b)==c["support_labels"]==9
m={"object":"ārammaṇūpanissayo","immediate":"anantarūpanissayo","natural":"pakatūpanissayo"}
g={k:[i for i in range(289,306,2) if v in x[f"patthana1.4:{i}.1"]] for k,v in m.items()}
assert g==c["subtypes"]
assert sorted(set(g["object"]) & set(g["immediate"]) & set(g["natural"]))==c["all_three"]
assert sorted(set(g["natural"])-set(c["all_three"]))==c["two_types"]
assert all("ārammaṇapurejātaṁ" in x[f"patthana1.4:{i}.1"] and "vatthupurejātaṁ" in x[f"patthana1.4:{i}.1"] for i in (307,309,311))
assert c["prenascence_pairs"]==3 and c["full_expansion_proven"] is None and c["deterministic_behavior_proven"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R133: nine decisive support signatures, subtype intersections and pre-nascence labels.")
