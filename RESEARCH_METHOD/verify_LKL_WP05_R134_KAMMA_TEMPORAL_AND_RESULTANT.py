#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R134_KAMMA_TEMPORAL_AND_RESULTANT.json").read_text(encoding="utf-8"))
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
x=sources["T4"]; c=p["comparison"]
def count(a,b,token):
    return sum(token in x[f"patthana1.4:{i}.1"] for i in range(a,b+1))
assert count(314,316,"pacchājātapaccayena")==c["post_rows"]==3
assert count(317,318,"āsevanapaccayena")==c["repetition_rows"]==2
assert count(319,327,"kammapaccayena")==c["kamma_rows"]==9
groups={"different_moment_only":[],"both":[],"no_bold_temporal_tag":[]}
for i in range(319,328):
    tags=set(re.findall(r"<b>([^<]+)</b>",x[f"patthana1.4:{i}.1"]))
    z={frozenset(["Nānākkhaṇikā"]):"different_moment_only",frozenset(["Sahajātā","Nānākkhaṇikā"]):"both",frozenset():"no_bold_temporal_tag"}[frozenset(tags)]
    groups[z].append(i)
assert groups==c["kamma_temporal_tags"]
a={i:x[f"patthana1.4:{i}.1"].split(" kammapaccayena")[0] for i in range(319,328)}
b={x[f"patthana1.4:{i}.1"].split(" vipākapaccayena")[0] for i in range(328,331)}
assert len(b)==c["resultant_rows"]==3 and [i for i,s in a.items() if s in b]==c["resultant_prefix_matches_kamma_rows"]
assert a[321] == x["patthana1.4:330.1"].split(" vipākapaccayena")[0] + " dhammassa"
assert c["resultant_third_header_difference"] == {"kamma_row":321,"resultant_row":330,"kamma_extra_word":"dhammassa","literal_match":False,"category_correspondence":True}
assert all(c[k] is None for k in ("tag_absence_means_type_absence","empirical_causality","full_expansion_proven"))
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R134: post/repetition/kamma scope and two literal matches and third documented lexical difference.")
