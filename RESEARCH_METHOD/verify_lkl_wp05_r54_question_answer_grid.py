#!/usr/bin/env python3
"""Check question/answer category grid without conflation."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R54_QUESTION_ANSWER_GRID.json").read_text(encoding="utf-8"))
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
for r in p["pinned_rows"]: assert all(t in sources[r["source"]][r["segment"]] for t in r["tokens"])
a=sources["T1"]; b=sources["T2"]
def target(s):
    vals={"kusalo":"K","akusalo":"A","abyākato":"U"}
    return "".join(sorted((vals[x] for x in re.findall(r"(?:^| )(akusalo|kusalo|abyākato)(?= |$)",s)),key="KAU".index))
for r in p["question_grid"]:
    raw=a[r["segment"]].strip(); assert raw.count("Siyā")==7
    assert len(re.findall(r"uppajj(?:eyya|eyyuṁ) hetupaccayā",raw))==7
    assert [target(s.split("paṭicca ")[1].split(" dhamm")[0]) for s in raw.split(". ")]==r["targets"]
    assert set(r["targets"])=={"K","A","U","KU","AU","KA","KAU"}
for r in p["answer_grid"]:
    actual=[] if r["segment"] is None else [target(m) for m in re.findall(r"paṭicca ((?:kusalo|akusalo|abyākato)(?: ca (?:kusalo|akusalo|abyākato))*(?: ca)?) dhamm(?:o|ā) uppajj(?:ati|anti) hetupaccayā",b[r["segment"]])]
    assert actual==r["targets"]
assert b["patthana1.2:6.0"].strip()=="Ārammaṇa"
assert sum(len(r["targets"]) for r in p["question_grid"])==49
assert sum(len(r["targets"]) for r in p["answer_grid"])==9
assert p["conditions"]["not_affirmed_here"]==49-9 and p["conditions"]["actual_empirical_validation"] is None
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R54: 49 question pairs versus 9 explicit root answer pairs; 40 unaffirmed here; 10 source anchors.")
