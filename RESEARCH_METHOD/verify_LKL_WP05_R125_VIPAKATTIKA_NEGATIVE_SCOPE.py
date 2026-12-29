#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R125_VIPAKATTIKA_NEGATIVE_SCOPE.json").read_text(encoding="utf-8"))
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
x=sources["T4"]; c=p["count_scopes"]
assert len(x["patthana1.4:44.1"].split(","))==c["positive"]==23
assert len(x["patthana1.4:102.1"].split(","))==c["negative"]==20
assert c["negative_root"]==10 and c["negative_kamma"]==2 and c["paired_negative_kamma"]==1 and c["paired_negative_resultant"]==2 and c["triple_negative_resultant"]==1
assert c["formal_complement_proven"] is None and p["conditions"]["actual_empirical_validation"] is None and not p["conditions"]["source_emendation"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R125: root-negative vs paired/triple count and explicit abbreviation boundaries.")
