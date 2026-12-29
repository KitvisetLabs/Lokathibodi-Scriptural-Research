#!/usr/bin/env python3
"""Check distinct association and disassociation categories/time conditions."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R66_ASSOCIATION_DISASSOCIATION_LOCAL_SCOPE.json").read_text(encoding="utf-8"))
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
code={"kusalo":"K","akusalo":"A","abyākato":"U","kusalassa":"K","akusalassa":"A","abyākatassa":"U"}
sets=[]
for r in p["grids"]:
    pairs=[]
    for i in range(r["start"],r["end"]+1):
        m=re.match(rf"(\w+) dhammo (\w+) dhammassa {r['relation']}paccayena",b[f"patthana1.2:{i}.1"]); assert m,i
        pairs.append(code[m[1].lower()]+":"+code[m[2].lower()])
    assert pairs==r["pairs"]; sets.append(set(pairs))
assert sorted(sets[0]&sets[1])==p["conditions"]["overlap"] and len(sets[0]|sets[1])==7
for i in (863,864): assert "sahajātaṁ, pacchājātaṁ" in b[f"patthana1.2:{i}.1"]
for i in (866,867): assert "<b>Purejātaṁ</b>" in b[f"patthana1.2:{i}.1"] and "<b>Pacchājātā</b>" not in b[f"patthana1.2:{i}.1"]
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R66: association three, disassociation five, one overlap; local time modes and exact source anchors.")
