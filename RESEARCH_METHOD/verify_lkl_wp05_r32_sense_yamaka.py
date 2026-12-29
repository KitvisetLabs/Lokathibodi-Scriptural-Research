#!/usr/bin/env python3
"""Check pinned sense Yamaka direction/locus and base anchors, not doctrine or efficacy."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R32_SENSE_YAMAKA.json").read_text(encoding="utf-8"))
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
s=json.loads(read(p["primary_sources"][0]["url"],p["primary_sources"][0]["blob"]))
assert len(p["pinned_rows"])==26 and sum(len(r["tokens"]) for r in p["pinned_rows"])==41
for r in p["pinned_rows"]: assert all(t in s[r["segment"]] for t in r["tokens"]),r["segment"]
assert sum(r["classification"]=="affirmative" for r in p["pinned_rows"])==11
assert sum(r["classification"]=="qualified" for r in p["pinned_rows"])==15
assert all("no ca" in s[f"ya3.2.1:{n}.1"] for n in (2,4,11,14,17,20,23,26,28,30,33,36,40,59,61))
assert all("Āmantā" in s[f"ya3.2.1:{n}.1"] for n in (9,12,15,18,21,24,31,34,37,38,41))
assert len(p["negative_cases"])==4 and len(p["maps"])==len(p["cases"])==7
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R32: 26 directional sense passages, 41 token checks, 11 affirmative and 15 qualified, seven anchors, 12 lanes.")
