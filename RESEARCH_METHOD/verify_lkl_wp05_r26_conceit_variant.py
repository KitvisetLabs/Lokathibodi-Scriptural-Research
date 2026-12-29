#!/usr/bin/env python3
"""Check pinned comparison headings and source-body variant and base anchors, not doctrine or efficacy."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R26_CONCEIT_VARIANT.json").read_text(encoding="utf-8"))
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
assert len(p["pinned_rows"])==32 and sum(len(r["tokens"]) for r in p["pinned_rows"])==84
for r in p["pinned_rows"]: assert all(t in s[r["segment"]] for t in r["tokens"]),r["segment"]
matrix=p["matrix"]
assert len(matrix)==9 and len({(r["baseline"],r["self"]) for r in matrix})==9
assert len({s[r["heading"]].strip() for r in matrix})==9
actual=set()
for r in matrix:
    v=r.get("observed_self",r["self"])
    assert r["baseline"]+" hoti" in s[r["segment"]] and v+" attānaṁ dahati" in s[r["segment"]]
    actual.add((r["baseline"],v))
assert len(actual)==8 and s["vb17:56.2"]==s["vb17:57.2"]
assert s["vb17:29.2"].replace("atricchatā","mahicchatā")==s["vb17:30.2"]
assert s["vb17:31.2"].count("ti maṁ jano jānātū")==9
assert len(p["negative_cases"])==4 and len(p["maps"])==len(p["cases"])==8
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R26: 84 terms, nine comparison headings, eight distinct observed pairs and duplicate source-body anomaly, nine false-recognition examples, eight anchors, 12 lanes.")
