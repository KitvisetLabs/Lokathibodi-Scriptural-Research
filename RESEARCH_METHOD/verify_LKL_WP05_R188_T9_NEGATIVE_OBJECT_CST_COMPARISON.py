#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R188_T9_NEGATIVE_OBJECT_CST_COMPARISON.json").read_text(encoding="utf-8"))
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
s=raw.decode("utf-16"); ps=list(re.finditer(r"<p\b[^>]*>([\s\S]*?)</p>",s)); assert e["chapter"] in s and s.index(e["chapter"])<ps[995].start()
def tok(s):
    ids={"dassanena":"D","bhāvanāya":"B","N":"N"}; return "".join(ids[k] for k in re.findall(r"dassanena|bhāvanāya|N",s.lower().replace("nevadassanena nabhāvanāya","N")))
def sig(s):
    a,b=re.split(r" dhamma(?:ṁ|ṃ) (?:paṭicca|paccayā) ",s,maxsplit=1); return tok(a)+">"+tok(b.split(" dhammo uppajjati")[0])
for rr in e["rows"]:
    tag=ps[rr["index"]].group(0); st=re.sub(r"<[^>]+>","",ps[rr["index"]].group(1)); bl=x[f'patthana1.9:{rr["bilara"]}.1']; want=rr["subject"]+">"+rr["outcome"]
    assert sig(st)==sig(bl)==want and "cittasamuṭṭhāna"+chr(0x1e43)+" rūpa"+chr(0x1e43) in st and "cittasamuṭṭhānaṁ rūpaṁ" in bl
    if "section" in rr: assert 'n="'+str(rr["section"])+'"' in tag.split(">")[0]
    if "page_marker" in rr:
        ed=rr["page_marker"][0]; page=rr["page_marker"][1:]; assert f'ed="{ed}" n="{page}"' in tag
assert [r["outcome"] for r in e["rows"]]==["N","D","N","N"] and e["matches_bilara"] and e["independent_manuscript"] is None and e["printed_witness_verified"] is None and e["original_reading"] is None and not e["source_emendation"]
assert p["conditions"]["actual_empirical_validation"] is None and {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R188: CST same DN>N / DN>D contrast, BN>N adjacent controls; no emendation.")
