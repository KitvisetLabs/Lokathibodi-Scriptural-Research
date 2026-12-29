#!/usr/bin/env python3
"""Verify mixed polarity root tail lists and exact omitted affirmative labels."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R78_MIXED_ROOT_CONDITION_ENUMERATION.json").read_text(encoding="utf-8"))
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
assert items(1152)==items(1153)
for r in p["groups"]: assert [len(items(i)) for i in range(r["start"],r["end"]+1)]==r["counts"]
for i in range(1153,1162):
    x={v.split()[0] for v in items(i)}; y={v.split()[0] for v in items(i+9)}
    assert x-y==set(p["conditions"]["removed_tail_labels"]) and not y-x
for i in list(range(1157,1162))+list(range(1166,1171))+list(range(1174,1177)): assert all(x.split()[-1]=="ekaṁ" for x in items(i))
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R78: affirmative-negative boundary, paired root tail label deletions and group counts.")
