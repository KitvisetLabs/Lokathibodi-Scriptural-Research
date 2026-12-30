#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R194_T9_DISSOCIATION_CST_PRESENCE_SUMMARY.json").read_text(encoding="utf-8"))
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
x=sources["T9"]; m=p["comparison"]; e=p["edition_comparison"]
def row(i): return x[f"patthana1.9:{i}.1"]
def tok(s):
    ids={"dassanena":"D","bhāvanāya":"B","N":"N"}; return "".join(ids[k] for k in re.findall(r"dassanena|bhāvanāya|N",s.lower().replace("nevadassanena nabhāvanāya","N")))
def sig(s):
    a,b=re.split(r" dhammo | dhammā ",s,maxsplit=1); return tok(a)+">"+tok(re.split(r" dhammassa| …pe…| … tīṇi|… tīṇi",b)[0])
for attempt in range(5):
    try:
        with urlopen(e["url"],timeout=40) as f: raw=f.read()
        break
    except (HTTPError,URLError,TimeoutError):
        if attempt==4: raise
        sleep(2**attempt)
assert len(raw)==e["bytes"] and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==e["blob"]
s=raw.decode("utf-16"); ps=list(re.finditer(r"<p\b[^>]*>([\s\S]*?)</p>",s))
for rr in e["rows"]:
    tag=ps[rr["index"]].group(0); st=re.sub(r"<[^>]+>","",ps[rr["index"]].group(1)); bl=row(rr["bilara"])
    assert sig(st)==sig(bl)==rr["signature"] and rr["condition"] in st and rr["condition"] in bl
    if "n" in rr: assert 'n="'+str(rr["n"])+'"' in tag.split(">")[0] and 'n="'+rr["page"][1:]+'"' in tag
assert "cittasamuṭṭhānānaṃ rūpānaṃ" in ps[1270].group(0) and "cittasamuṭṭhānānaṃ rūpānaṃ" in ps[1277].group(0)
assert [[i,sig(row(i))] for i in range(232,242)]==m["presence"] and len(m["presence"])==m["presence_visible"]==10 and "tīṇi" in row(235) and "Dve pañhā kātabbā" in row(241) and 8+3+2==m["conditional_presence"]==m["presence_declared"]==13
assert [[i,re.findall(r"<b>(.*?)</b>",row(i))] for i in range(232,242)]==m["bold_tags"] and len(re.findall(r"<b>(.*?)</b>",row(236)))==5 and row(240).count("<b>Pacchājātā</b>")==2
nums={"ekaṁ":1,"tīṇi":3,"pañca":5,"satta":7,"aṭṭha":8,"nava":9,"dasa":10,"terasa":13}; z=[]; pending=[]
for w in re.sub(r"[,\.]","",row(243).split(" (")[0]).split():
    if w in nums: z.extend([[k,nums[w]] for k in pending]); pending=[]
    else: pending.append(w)
assert not pending and z==m["summary"] and len(z)==m["summary_count"]==24 and dict(z)["atthiyā"]==dict(z)["avigate"]==13 and dict(z)["vippayutte"]==5
assert e["matches_bilara"] and e["independent_manuscript"] is None and e["printed_witness_verified"] is None and e["original_reading"] is None and not e["source_emendation"]
assert m["physical_detection_verified"] is None and m["spirit_communication_verified"] is None and m["full_expansion_proven"] is None and m["empirical_causality"] is None and not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None and {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R194: CST agrees dissociation/presence contrast, 10 visible conditional13, 24 summary labels.")
