#!/usr/bin/env python3
"""Verify explicit presence cases and abbreviated cross-reference distinctions."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R67_PRESENCE_ABSENCE_DISAPPEARANCE_REFERENCES.json").read_text(encoding="utf-8"))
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
for i in range(49,53):
    assert a[f"patthana1.1:{i}.1"].replace("Atthipaccayo","Avigatapaccayo").replace("atthipaccayena","avigatapaccayena")==a[f"patthana1.1:{i+6}.1"]
assert a["patthana1.1:53.1"].replace("Natthipaccayo","Vigatapaccayo").replace("natthipaccayena","vigatapaccayena").replace("samanantaraniruddhā","samanantaravigatā")==a["patthana1.1:54.1"]
def code(s): return "".join("A" if x.lower().startswith("aku") else "U" if x.lower().startswith("aby") else "K" for x in s.split() if x!="ca")
pairs=[]
for i in p["presence_heads"]:
    m=re.match(r"(.+?) dhamm(?:o|ā) (.+?) dhammassa atthipaccayena",b[f"patthana1.2:{i}.1"]); assert m,i
    pairs.append(code(m[1])+":"+code(m[2]))
assert pairs==p["presence_pairs"] and len(pairs)==13 and "<b>Purejātaṁ</b>" in b["patthana1.2:875.1"]
for r in p["crossrefs"]:
    assert "(Saṅkhittaṁ.)" in b[f"patthana1.2:{r['start']}.1"]
    assert b[f"patthana1.2:{r['ref']}.1"]==f"Yathā {r['target']}, evaṁ vitthāretabbaṁ. "
assert [x["count"] for x in p["crossrefs"]]==[7,7,13]
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R67: four definition parallels, 13 explicit presence heads, three abbreviated references and 13/7/7/13 summary.")
