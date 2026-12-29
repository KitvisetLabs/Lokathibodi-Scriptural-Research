#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R126_BJT_VIPAKATTIKA_CONTROL.json").read_text(encoding="utf-8"))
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
import sys
sources={r["id"]:json.loads(read(r["url"],r["blob"])) for r in p["primary_sources"]}
for r in p["pinned_rows"]: assert all(v in sources[r["source"]][r["segment"]] for v in r["tokens"])
import html
from xml.etree import ElementTree as ET
def retrieve(url):
    for attempt in range(5):
        try:
            with urlopen(url,timeout=40) as response: return response.read()
        except (HTTPError,URLError,TimeoutError):
            if attempt==4: raise
            sleep(2**attempt)
b=p["bjt"]; raw=retrieve(b["url"])
assert len(raw)==b["bytes"] and hashlib.sha256(raw).hexdigest()==b["sha256"]
s=" ".join(html.unescape(re.sub("<[^>]*>"," ",raw.decode("utf-8"))).split())
v=s[s.index("3. Vipākattikaṃ."):s.index("Vipākattikaṃ niṭṭhitaṃ",s.index("3. Vipākattikaṃ."))]
assert re.search(r"^3\. Vipākattikaṃ\. \[BJT Page 277\].{0,20}Vipākadhammadhammaṃ paṭicca",v)
pos=v[v.index("Gaṇanā. Hetuyā terasa,")+len("Gaṇanā. "):].split(", hetupaccayā")[0]
neg=v[v.index("Gaṇanā. Na hetuyā dasa,")+len("Gaṇanā. "):].split(". Na hetupaccayā")[0]
assert len(pos.split(","))==b["positive"]["counts"]==23 and len(neg.split(","))==b["negative"]["counts"]==20
assert all(x in pos for x in ("āsevane dve","vipāke nava","athiyo terasa","avigate terasa"))
assert all(x in neg for x in ("napacchājāte terasa","na kamme dve","na vipāke pañca","naivdriye ekaṃ","samanantare pañca"))
assert "na samanantare" not in neg and "nasamanantare" not in neg
assert b["opening"]["printed_omission_confirmed"] is None and b["independent_manuscript"] is None and b["printed_edition_identity"] is None
c=p["cst"]; raw=retrieve(c["url"])
assert len(raw)==c["bytes"] and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==c["blob"]
ps=list(ET.fromstring(raw).iter("p"))
posc=" ".join("".join(ps[c["positive_index"]].itertext()).split()); negc=" ".join("".join(ps[c["negative_index"]].itertext()).split())
assert len(posc.split(","))==23 and len(negc.split(","))==20 and "atthiyā terasa" in posc and "nasamanantare pañca" in negc and "naindriye ekaṃ" in negc
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R126: actual BJT electronic count control, starting gap and spelling variation; CST root corroboration.")
