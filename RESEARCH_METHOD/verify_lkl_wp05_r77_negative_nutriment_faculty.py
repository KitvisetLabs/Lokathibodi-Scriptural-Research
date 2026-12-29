#!/usr/bin/env python3
"""Verify reciprocal negative nutriment/faculty and same-depth branch differences."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R77_NEGATIVE_NUTRIMENT_FACULTY_PRESENCE_SCOPE.json").read_text(encoding="utf-8"))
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
sources={r["id"]:json.loads(read(r["url"],r["blob"])) for r in p["primary_sources"]}
b=sources["T2"]
for r in p["pinned_rows"]: assert all(v in sources[r["source"]][r["segment"]] for v in r["tokens"]),r["segment"]
def row(i): return b[f"patthana1.2:{i}.1"]
for i,j in p["parallel_rows"]: assert row(i).replace("Naāhārapaccayā","Naindriyapaccayā").replace("naindriye","naāhāre")==row(j)
r=p["reciprocal_terms"]; nums={"nava":9,"tīṇi":3,"dve":2}
for term,ids in [(r["nutriment"],r["nutriment_rows"]),(r["faculty"],r["faculty_rows"])]:
    assert [nums[re.search(rf"{term} (\w+)",row(i))[1]] for i in ids]==r["counts"]
for i in (1134,1139):
    items=row(i).split("…pe…")[0].strip().split(", "); assert len(items)==23 and all(x.split()[-1]=="nava" for x in items)
assert "naupanissaye pañca" in row(1135) and "naupanissaye dve" in row(1140)
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None and p["conditions"]["omission_not_reconstructed"]
print("R77: four exact reciprocal rows, 9/9/3/2, same-depth 23-condition branch 2 versus9.")
