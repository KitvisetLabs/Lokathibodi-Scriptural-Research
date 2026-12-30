#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R144_UPADINNATTIKA_TEMPORAL_RESULTANT.json").read_text(encoding="utf-8"))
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
import sys
sources={r["id"]:json.loads(read(r["url"],r["blob"])) for r in p["primary_sources"]}
for r in p["pinned_rows"]: assert all(v in sources[r["source"]][r["segment"]] for v in r["tokens"])
x=sources["T5"]; c=p["comparison"]
def row(i): return x[f"patthana1.5:{i}.1"]
def headers(start,end,cond): return [row(i).split(" "+cond)[0] for i in range(start,end+1)]
a,b,d,e,f,g=headers(244,251,"kammapaccayena"),headers(252,257,"vipākapaccayena"),headers(188,194,"anantarapaccayena"),headers(242,243,"āsevanapaccayena"),headers(233,241,"pacchājātapaccayena"),headers(258,269,"āhārapaccayena")
assert [len(set(v)) for v in (a,b,e,f,g)]==[c["kamma_rows"],c["resultant_rows"],c["repetition_rows"],c["post_rows"],c["nutriment_rows"]]==[8,6,2,9,12]
assert [d.index(v)+1 for v in e]==c["repetition_immediate_mapping"]==[3,5]
assert [a.index(v)+1 for v in b]==c["resultant_kamma_mapping"]==[1,2,3,6,7,8]
assert [i for i in range(244,252) if "—nānākkhaṇikā" in row(i)]==c["kamma_explicit_plain_temporal"]==[248]
assert [i for i in range(244,252) if "<b>Sahajātā</b>" in row(i) and "<b>Nānākkhaṇikā</b>" in row(i)]==c["kamma_explicit_bold_both"]==[249]
assert [i for i in range(244,252) if "nānākkhaṇikā" not in row(i).lower()]==c["kamma_no_explicit_temporal"]
assert [i for i in range(258,270) if "kabaḷīkāro āhāro" in row(i)]==c["material_food_rows"] and len(c["material_food_rows"])==9
assert all(c[k] is None for k in ("unmarked_means_absence","measured_time","empirical_causality","full_expansion_proven"))
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R144: temporal and resultant headers, formatted distinctions and nine material-food rows.")
