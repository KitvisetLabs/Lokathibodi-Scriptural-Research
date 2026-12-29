#!/usr/bin/env python3
"""Verify decisive support modes and immediate comparison bodies."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R62_DECISIVE_SUPPORT_THREE_MODE_GRID.json").read_text(encoding="utf-8"))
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
for r in p["pinned_rows"]: assert all(v in b[r["segment"]] for v in r["tokens"]),r["segment"]
def code(x): return "A" if x.lower().startswith("aku") else "U" if x.lower().startswith("aby") else "K"
mode_names=["ārammaṇūpanissayo","anantarūpanissayo","pakatūpanissayo"]
for r in p["rows"]:
    raw=b[r["segment"]]; m=re.match(r"(akusalo|kusalo|abyākato) dhammo (akusalassa|kusalassa|abyākatassa) dhammassa upanissayapaccayena",raw,flags=re.I)
    assert m and code(m[1])+code(m[2])==r["pair"]
    assert [x for x in mode_names if x in raw.lower()]==r["modes"]
sets=[{r["pair"] for r in p["rows"] if mode in r["modes"]} for mode in mode_names]
assert list(map(len,sets))==[7,7,9] and sets[2]-sets[0]=={"AK","AU"} and sets[2]-sets[1]=={"KA","AK"}
for r in p["immediate_comparisons"]:
    x=b[r["prior"]].split("—",1)[1].replace("anantarapaccayena","upanissayapaccayena"); y=b[r["local"]].split("—",1)[1]
    assert (x==y)==r["exact_after_relation_label"]
    if not r["exact_after_relation_label"]: assert x==y.replace("vipākābyākatā, kiriyābyākatā","vipākābyākatā kiriyābyākatā")
assert sum(x["exact_after_relation_label"] for x in p["immediate_comparisons"])==6
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R62: decisive support modes 7/7/9, six exact parallel body pairs and one comma variation; 12 source anchors.")
