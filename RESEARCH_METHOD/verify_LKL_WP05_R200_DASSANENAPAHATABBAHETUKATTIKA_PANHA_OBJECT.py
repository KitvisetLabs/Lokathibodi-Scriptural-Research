#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R200_DASSANENAPAHATABBAHETUKATTIKA_PANHA_OBJECT.json").read_text(encoding="utf-8"))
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
m=p["comparison"]; x=sources["T10"]
def row(i): return x[f"patthana1.10:{i}.1"]
def tok(s):
    ids={"dassanena":"D","bhāvanāya":"B","N":"N"}; return "".join(ids[k] for k in re.findall(r"dassanena|bhāvanāya|N",s.lower().replace("nevadassanena nabhāvanāya","N")))
def head(s):
    a=re.split(" dhammo | dhammā ",s); b=(a[1] if len(a)>1 else "").split(" dhammassa"); return tok(a[0])+">"+tok(b[0])
def rows(a,b): return [[i,head(row(i))] for i in range(a,b+1)]
assert rows(214,222)==m["root"] and len(m["root"])==m["root_visible"]==9 and "tīṇi" in row(m["root_abbreviation"])
assert rows(223,243)==m["object"] and len(set(v for _,v in m["object"]))==m["object_visible_count"]==21 and dict(m["object"])[239]=="BN>D" and dict(m["object"])[242]=="BN>DN"
assert rows(245,259)==m["succession"] and len(m["succession"])==m["succession_visible"]==15 and "tīṇi" in row(m["succession_abbreviation"])
s=m["cst_reader"]
for attempt in range(5):
    try:
        with urlopen(s["url"],timeout=30) as f: raw=f.read()
        break
    except (HTTPError,URLError,TimeoutError):
        if attempt==4: raise
        sleep(2**attempt)
assert len(raw)==s["bytes"] and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==s["blob"]
xml=raw.decode("utf-16"); para=list(re.finditer(r"<p\b[^>]*>([\s\S]*?)</p>",xml)); assert s["chapter"] in xml
for r in s["paragraphs"]:
    z=para[r["global"]-1]; content=re.sub(r"<[^>]+>","",z[1]); assert all(n in content for n in r["needles"]) and z.start()>xml.index(s["chapter"])
assert 'n="81"' in para[1639][0] and 'n="2.0292"' in para[1642][0] and 'n="2.0214"' in para[1624][0] and 'n="2.0215"' in para[1628][0]
assert m["original_reading"] is None and m["empirical_causality"] is None and m["scm_communication_evidence"] is None and {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R200: Pañhā root9/object21/succession15 and four exact electronic-reader comparisons")
