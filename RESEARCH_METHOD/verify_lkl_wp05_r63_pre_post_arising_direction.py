#!/usr/bin/env python3
"""Verify local pre/post arising directional sets and explicit time qualification."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R63_PRE_POST_ARISING_DIRECTION.json").read_text(encoding="utf-8"))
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
a=sources["T1"]; b=sources["T2"]
for r in p["pinned_rows"]: assert all(v in sources[r["source"]][r["segment"]] for v in r["tokens"]),r["segment"]
def code(x): return "A" if x.lower().startswith("aku") else "U" if x.lower().startswith("aby") else "K"
sets=[]
for name,relation in [("pre","purejāta"),("post","pacchājāta")]:
    result=set()
    for r in p[name]:
        raw=b[f"patthana1.2:{r['segment']}.1"]; m=re.match(rf"(akusalo|kusalo|abyākato) dhammo (akusalassa|kusalassa|abyākatassa) dhammassa {relation}paccayena",raw,flags=re.I)
        assert m and code(m[1])+code(m[2])==r["pair"]
        result.add(r["pair"])
        if name=="pre":
            assert "ārammaṇapurejātaṁ" in raw and "vatthupurejātaṁ" in raw
            assert "<b>Ārammaṇapurejātaṁ</b>" in b[f"patthana1.2:{r['object']}.1"] and "<b>Vatthupurejātaṁ</b>" in b[f"patthana1.2:{r['base']}.1"]
        else: assert "purejātassa imassa kāyassa" in raw
    sets.append(result)
assert list(map(len,sets))==[3,3] and {x[::-1] for x in sets[0]}==sets[1] and sets[0]&sets[1]=={"UU"}
assert a["patthana1.1:35.1"].count("purejātapaccayena paccayo")==5 and a["patthana1.1:36.1"].count("purejātapaccayena paccayo")==6
assert "kiñci kāle purejātapaccayena paccayo, kiñci kāle na purejātapaccayena" in a["patthana1.1:37.1"]
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R63: three pre and three post cases, reversed category sets not same event, 5/6 definition clauses and explicit timing exception, 12 anchors.")
