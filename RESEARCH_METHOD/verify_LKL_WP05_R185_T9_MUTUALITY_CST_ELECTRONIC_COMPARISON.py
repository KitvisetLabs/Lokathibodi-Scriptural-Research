#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R185_T9_MUTUALITY_CST_ELECTRONIC_COMPARISON.json").read_text(encoding="utf-8"))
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
x=sources["T9"]; e=p["edition_comparison"]
for attempt in range(5):
    try:
        with urlopen(e["url"],timeout=40) as f: raw=f.read()
        break
    except (HTTPError,URLError,TimeoutError):
        if attempt==4: raise
        sleep(2**attempt)
assert len(raw)==e["bytes"] and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==e["blob"]
s=raw.decode("utf-16"); ps=list(re.finditer(r"<p\b[^>]*>([\s\S]*?)</p>",s))
assert e["chapter_label"] in s and s.index(e["chapter_label"])<ps[970].start()
for r in e["paragraphs"]:
    v=ps[r["index"]].group(0)
    assert all(k in v for k in r["tokens"])
    if r["n"] is not None: assert 'n="'+r["n"]+'"' in v.split(">")[0]
labels=["aññamaññapaccayā","sahajātapaccayā","aññamaññapaccayā"]
assert labels==e["condition_label_sequence"] and e["matches_bilara"]
for i,lab in enumerate(labels):
    assert re.findall(r"uppajjati (\w+paccayā)",ps[971+i].group(0))==[lab]
    assert re.findall(r"uppajjati (\w+paccayā)",x[f"patthana1.9:{24+i}.1"])==[lab]
assert 'n="2.0156"' in ps[969].group(0) and 'n="2.0192"' in ps[969].group(0) and 'n="2.0138"' in ps[968].group(0)
counts={"nava":9,"tīṇi":3,"ekaṃ":1}; text=re.sub(r"<[^>]+>","",ps[983].group(1)); text=text.split("Hetuyā ",1)[1].split(" (",1)[0]; z=[]; pending=[]
for w in ("Hetuyā "+re.sub(r"[,\.]","",text)).split():
    if w in counts: z.extend([[k,counts[w]] for k in pending]); pending=[]
    else: pending.append(w)
assert not pending and z==p["comparison"]["summary"] and len(z)==23
assert e["printed_witness_verified"] is None and e["manuscript_independence"] is None and e["original_reading"] is None and not e["source_emendation"]
assert p["conditions"]["actual_empirical_validation"] is None and {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R185: directly retrieved CST agrees exact mixed mutuality heading sequence, no emendation or independent manuscript claim.")
