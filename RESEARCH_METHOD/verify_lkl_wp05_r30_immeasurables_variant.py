#!/usr/bin/env python3
"""Check pinned immeasurables and compassion stage variant and base anchors, not doctrine or efficacy."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R30_IMMEASURABLES_VARIANT.json").read_text(encoding="utf-8"))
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
s=json.loads(read(p["primary"]["url"],p["primary"]["blob"]))
assert len(p["pinned_rows"])==21 and sum(len(r["tokens"]) for r in p["pinned_rows"])==47
for r in p["pinned_rows"]: assert all(t in s[r["segment"]] for t in r["tokens"]),r["segment"]
assert len(set(s[k] for k in p["lists"]))==1 and len(s[p["lists"][0]].strip().rstrip(".").split(", "))==4
assert s["vb13:64.2"]==s["vb13:65.2"] and "dutiyaṁ" in s["vb13:64.3"] and "tatiyaṁ" in s["vb13:65.3"]
for k in ("vb13:57.2","vb13:71.2","vb13:82.2"): assert "vitakkavicārānaṁ vūpasamā" in s[k] and "dutiyaṁ" in s[k]
assert len(p["witnesses"])==2 and all(w["reading"]=="vitakkavicārānaṁ vūpasamā" for w in p["witnesses"])
assert len(p["negative_cases"])==4 and len(p["maps"])==len(p["cases"])==7
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R30: 47 pinned terms, three identical lists, second-stage source variant, two manual external witnesses, seven corpus anchors, 12 lanes.")
