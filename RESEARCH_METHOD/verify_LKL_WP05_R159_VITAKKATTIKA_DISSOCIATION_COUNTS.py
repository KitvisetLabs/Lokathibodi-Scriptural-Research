#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R159_VITAKKATTIKA_DISSOCIATION_COUNTS.json").read_text(encoding="utf-8"))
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
x=sources["T7"]; m=p["comparison"]
ids={"savitakkasavicār":"A","avitakkavicāramatt":"B","avitakkaavicār":"C"}
def row(i): return x[f"patthana1.7:{i}.1"]
def tokens(s): return "".join(ids[k] for k in re.findall(r"savitakkasavicār|avitakkavicāramatt|avitakkaavicār",s.lower()))
def sig(i):
    s=row(i).split(" paṭicca ",1)
    return tokens(s[0])+">"+tokens(re.split(r" dhammo | dhammā ",s[1])[0])
a=[[i,sig(i)] for i in range(2,39)]; b=[[i,sig(i)] for i in range(61,98)]
assert a==m["root"] and b==m["dissociation"] and [z[1] for z in a]==[z[1] for z in b] and len(b)==37
abbrev=[i for i,_ in b if not re.search(r"(?:dhammo uppajjati|dhammā uppajjanti) vippayuttapaccayā—",row(i))]
assert abbrev==m["abbreviated_header_rows"] and len(abbrev)==16 and len(b)-len(abbrev)==m["full_header_count"]==21
words={"sattatiṁsa":37,"ekavīsa":21,"tevīsa":23,"aṭṭhavīsa":28,"ekādasa":11}
groups=[[z.split()[:-1],words[z.split()[-1]]] for z in row(99).strip().rstrip(".").split(", ")]
assert groups==m["groups"] and len(groups)==m["displayed_group_count"]
labels={k:v for ks,v in groups for k in ks}
assert len(labels)==m["displayed_label_count"]==23 and ["pacchājāte"]==m["not_displayed"] and "pacchājāte" not in labels
assert [["āhāre","indriye","jhāne","magge"],37] in groups
assert labels["Hetuyā"]==labels["vippayutte"]==37 and labels["ārammaṇe"]==21
assert m["full_expansion_proven"] is None and m["empirical_causality"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R159: dissociation headers and grouped count label scope.")
