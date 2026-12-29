#!/usr/bin/env python3
"""Check pinned faculty and classification terms and base anchors, not doctrine or efficacy."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R20_FACULTIES.json").read_text(encoding="utf-8"))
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
assert len(p["pinned_rows"])==11 and sum(len(r["tokens"]) for r in p["pinned_rows"])==29
for r in p["pinned_rows"]: assert all(t in s[r["segment"]] for t in r["tokens"]),r["segment"]
def terms(x): return [t.strip().rstrip(".") for t in s[x].strip().split(",")]
a,b=[terms(x) for x in p["counts"]["lists"]]
assert a==b and len(set(a))==p["counts"]["expected_faculties"]==22
checks=[("moral",["vb5:30.1","vb5:30.2","vb5:30.3","vb5:30.4","vb5:30.5"],["Dasindriyā","Domanassindriyaṁ","Anaññātaññassāmītindriyaṁ","Cattārindriyā","Cha indriyā"],[10,1,1,4,6]),("feeling",["vb5:31.1","vb5:31.2","vb5:31.3","vb5:31.4"],["Dvādasindriyā","Cha indriyā","Tīṇindriyā","Jīvitindriyaṁ"],[12,6,3,1]),("coarising",["vb5:70.1","vb5:70.2","vb5:70.3"],["Terasindriyā","Aṭṭhindriyā","Jīvitindriyaṁ"],[13,8,1])]
for key,ids,words,nums in checks:
    assert all(s[i].startswith(w) for i,w in zip(ids,words))
    assert p["counts"][key]==nums and sum(nums)==22
assert len(p["maps"])==8 and len(p["cases"])==8 and len(p["negative_cases"])==3
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R20: 29 exact terms, duplicate 22-item lists, three separate category totals, eight base anchors; 12 lanes.")
