#!/usr/bin/env python3
"""Compare six direct negated root cases and distinct numeric summary."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R57_NEGATIVE_ROOT_CONTEXTS.json").read_text(encoding="utf-8"))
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
b=sources["T2"]
def code(s):
    return "".join(sorted(("A" if x.startswith("aku") else "U" if x.startswith("aby") else "K" for x in s.lower().split() if x!="ca"),key="KAU".index))
sets=[]
for r in p["rows"]:
    word=r["word"]; cases=[]
    pattern=rf"(?:^| )((?:akusalaṁ|kusalaṁ|abyākataṁ|akusalañca|kusalañca|abyākatañca)(?: (?:akusalañca|kusalañca|abyākatañca))*) dhammaṁ {word} ((?:akusalo|kusalo|abyākato)(?: ca (?:akusalo|kusalo|abyākato))*(?: ca)?) dhamm(?:o|ā) uppajj(?:ati|anti) na ?hetupaccayā"
    for i in range(r["start"],r["end"]+1): cases.extend([[code(a),code(b)] for a,b in re.findall(pattern,b[f"patthana1.2:{i}.1"],flags=re.I)])
    assert cases==r["pairs"],word
    sets.append(set(map(tuple,cases)))
assert list(map(len,sets))==p["conditions"]["direct_negative_sizes"]==[2,2,4,4,2,2]
assert sets[0]==sets[1]==sets[4]==sets[5] and sets[2]==sets[3] and sets[0]<sets[2]
assert "na hetupaccayā" in b["patthana1.2:396.1"]
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
r=next(x for x in p["maps"] if x["id"]=="B19"); prior=json.loads(read(r["url"],r["blob"])); positive=[set(map(tuple,x["pairs"])) for x in prior["rows"][:6]]
assert list(map(len,positive))==p["conditions"]["positive_sizes"] and all(a<b for a,b in zip(sets,positive))
nums={"pannarasa":15,"ekādasa":11,"terasa":13,"nava":9}
actual=[[term,nums[n]] for term,n in re.findall(r"(\w+) (pannarasa|ekādasa|terasa|nava)",b["patthana1.2:1056.1"])]
assert actual==p["summary_counts"] and len(actual)==24 and actual[0]==["Nahetuyā",15]
assert p["conditions"]["summary_not_pair_list"] and p["conditions"]["actual_empirical_validation"] is None and {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R57: six negated root sets 2/2/4/4/2/2, overlapping positive categories, separate 24 numeric summary; 12 exact anchors.")
