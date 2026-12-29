#!/usr/bin/env python3
"""Check four question modes and explicit pair count exceptions."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R55_PAIR_COUNT_MODE_EXCEPTIONS.json").read_text(encoding="utf-8"))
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
for r in p["pinned_rows"]: assert all(t in sources[r["source"]][r["segment"]] for t in r["tokens"]),r["segment"]
a=sources["T1"]; b=sources["T2"]
assert len(re.findall(r"\\b\\S+paccayā",a["patthana1.1:92.1"]))==23
assert len(re.findall(r"\\b\\S+paccayā",a["patthana1.1:102.1"]))==24
nums={"tīṇi":3,"nava":9,"ekaṁ":1}
for r in p["counts"]:
    raw=b[r["segment"]].split("(")[0]
    found=[[term,nums[n]] for term,n in re.findall(r"(\\w+) (tīṇi|nava|ekaṁ)",raw)]
    assert found==r["pairs"],r["segment"]
x,y,z=[r["pairs"] for r in p["counts"]]
assert len(x)==22 and {str(n):sum(v==n for _,v in x) for n in nums.values()}==p["conditions"]["root_pair_distribution"]
assert len(y)==len(z)==21 and all(v==3 for _,v in y) and all(v==1 for _,v in z)
assert "vipāke" not in dict(y) and "āsevane" not in dict(z) and "pacchājāte" not in dict(x)
assert set(dict(y))==set(dict(z))
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R55: four modes, 23 negative-following terms, root 22 pairs 1/3/9 distribution, 21 each reciprocal count exceptions; 12 source anchors.")
