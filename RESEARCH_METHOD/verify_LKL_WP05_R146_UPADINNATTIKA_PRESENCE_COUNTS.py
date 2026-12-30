#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R146_UPADINNATTIKA_PRESENCE_COUNTS.json").read_text(encoding="utf-8"))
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
h=[i for i in range(304,329) if not row(i).startswith("<b>")]
assert h==c["presence_header_rows"] and len(set(row(i).split(" atthipaccayena")[0] for i in h))==c["unique_presence_headers"]==23
assert [i for i in range(304,329) if row(i).startswith("<b>")]==c["continuation_rows"]==[305,306]
words={"satta":7,"cha":6,"pañca":5,"nava":9,"tīṇi":3,"ekādasa":11,"dve":2,"aṭṭha":8,"dvādasa":12,"dasa":10,"tevīsa":23}
table=[[z.rstrip(".").split()[-2],words[z.rstrip(".").split()[-1]]] for z in row(330).strip().split(", ")]
assert table==c["source_count_table"] and len(table)==c["total_labels"]==24
assert dict(table)["atthiyā"]==c["positive_presence_count"]==len(h)
assert dict(table)["vippayutte"]==c["positive_dissociation_count"]==10 and dict(table)["āhāre"]==c["positive_nutriment_count"]==12
assert row(317).count("<b>Sahajāto</b>")==c["repeat_bold_label_row317"]==2
assert all("sahajātaṁ, pacchājātaṁ" in row(i) and "<b>Sahajāto</b>" in row(i) and "<b>Pacchājātā</b>" not in row(i) for i in c["declared_post_vs_bold_coarising_rows"])
assert not c["emendation_proposed"] and all(c[k] is None for k in ("full_expansion_proven","empirical_causality"))
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R146: 23 unique presence headers, 24 counts and literal bold-label anomalies.")
