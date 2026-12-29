#!/usr/bin/env python3
"""Compare seven actual root condition context case sets."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R56_SEVEN_DEPENDENCY_CONTEXTS.json").read_text(encoding="utf-8"))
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
    if word=="pañha":
        pattern=r"(?:^| )(akusalo|kusalo|abyākato) dhammo ((?:akusalassa|kusalassa|abyākatassa)(?: ca (?:akusalassa|kusalassa|abyākatassa))*(?: ca)?) dhammassa hetupaccayena paccayo—"
    else:
        pattern=rf"(?:^| )((?:akusalaṁ|kusalaṁ|abyākataṁ|akusalañca|kusalañca|abyākatañca)(?: (?:akusalañca|kusalañca|abyākatañca))*) dhammaṁ {word} ((?:akusalo|kusalo|abyākato)(?: ca (?:akusalo|kusalo|abyākato))*(?: ca)?) dhamm(?:o|ā) uppajj(?:ati|anti) hetupaccayā"
    for i in range(r["start"],r["end"]+1): cases.extend([[code(a),code(b)] for a,b in re.findall(pattern,b[f"patthana1.2:{i}.1"],flags=re.I)])
    assert cases==r["pairs"],word
    sets.append(set(map(tuple,cases)))
assert list(map(len,sets))==p["conditions"]["unique_case_sizes"]==[9,9,17,17,3,3,7]
assert sets[0]==sets[1] and sets[2]==sets[3] and sets[4]==sets[5]
assert sets[4]<sets[6]<sets[0]<sets[2]
assert {("U","K"),("U","A")}<=sets[2]-sets[0]
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R56: seven root contexts 9/9/17/17/3/3/7, strict local subset sets; 12 exact anchors.")
