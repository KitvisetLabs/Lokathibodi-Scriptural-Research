#!/usr/bin/env python3
"""Check strong support and repetition conditional direction context."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R53_SUPPORT_REPETITION_SCOPE.json").read_text(encoding="utf-8"))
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
sources={r["id"]:json.loads(read(r["url"],r["blob"])) for r in p["primary_sources"]}
assert len(sources)==2 and len(p["pinned_rows"])==15
for r in p["pinned_rows"]: assert all(t in sources[r["source"]][r["segment"]] for t in r["tokens"]),r["segment"]
a=sources["T1"]; b=sources["T2"]
assert sum(a[f"patthana1.1:{n}.1"].count("upanissayapaccayena paccayo") for n in (31,32,33))==9
assert sum(a[f"patthana1.1:{n}.1"].count("kesañci") for n in (31,32,33))==2
assert a["patthana1.1:34.1"].count("upanissayapaccayena paccayo")==3
assert a["patthana1.1:39.1"].count("āsevanapaccayena paccayo")==3
assert "kiriyābyākataṁ" in b["patthana1.2:30.1"] and "vipākābyākataṁ" in b["patthana1.2:36.1"]
assert len(p["maps"])==len(p["cases"])==11
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R53: 9 strong-support, 3 additional-context, 3 repetition clauses, 2 qualifications; 11 anchors.")
