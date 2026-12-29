#!/usr/bin/env python3
"""Verify nutriment kamma faculty reciprocal tails and negative countercases."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R87_MIXED_NUTRIMENT_KAMMA_FACULTY.json").read_text(encoding="utf-8"))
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
def items(i): return re.split(r"(?:paccayā |(?:anti|īti) )",row(i))[-1].split(" [")[0].strip().rstrip(".").split(", ")
for i,j in p["pairs"]: assert items(i)==items(j)
i,j=p["conditions"]["missing_mutuality_pair"]
assert items(i)!=items(j) and [x for x in items(i) if not x.startswith("naaññamaññe ")]==items(j)
assert "aññamañña" not in row(j).split("avigatanti")[0]
for i,j in p["facultyPairs"]: assert [x for x in items(i) if not x.startswith("naindriye ")]==items(j)
i,j=p["conditions"]["punctuation_pair"]
normalized=", ".join(items(i)).replace("napurejāte ekaṁ napacchājāte ekaṁ","napurejāte ekaṁ, napacchājāte ekaṁ").split(", ")
assert [x for x in normalized if not x.startswith("naindriye ")]==items(j)
for i,j in p["predPairs"]: assert [x for x in items(i) if not x.startswith("naadhipatiyā ")]==items(j)
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R87: eight literal reordered counterparts, one absent mutuality, nine faculty and six predominance filters.")
