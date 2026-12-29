#!/usr/bin/env python3
"""Verify electronic PTS root variant with exact pinned bytes."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R100_PTS_ROOT_VARIANT.json").read_text(encoding="utf-8"))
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
import xml.etree.ElementTree as E
import html
def get(url):
    for attempt in range(5):
        try:
            with urlopen(url,timeout=30) as f: raw=f.read()
            return raw
        except (HTTPError,URLError,TimeoutError):
            if attempt==4: raise
            sleep(2**attempt)
s=p["pts"]; raw=get(s["url"])
assert len(raw)==s["bytes"] and hashlib.sha256(raw).hexdigest()==s["sha256"]
pts=" ".join(html.unescape(re.sub("<[^>]+>"," ",raw.decode("utf-8"))).split())
assert "Creative Commons Attribution-ShareAlike 4.0 International License" in pts and "scholarly purposes only" in pts
c=p["cst"]; cr=get(c["url"])
assert hashlib.sha1(b"blob "+str(len(cr)).encode()+b"\0"+cr).hexdigest()==c["blob"]
ps=list(E.fromstring(cr).iter("p"))
b=json.loads(read(p["primary_sources"][1]["url"],p["primary_sources"][1]["blob"]))
for r in p["comparisons"]:
    bil=b[f'patthana1.2:{r["bilara"]}.1']
    cst="".join(ps[r["cst_index"]].itertext())
    assert " "+r["bilara_cst_label"]+" vigatanti" in bil and "-"+r["bilara_cst_label"]+"-vigatanti" in cst
    page=f'[page {r["pts_page"]}]'
    snippet=pts.split(page,1)[1].split("[page ",1)[0]
    root=("Upanissaya-anantara-samanantara-āsevana-" if r["bilara"]==1274 else "Āsevana-anantara-samanantara-upanissaya-")+r["pts_label"]+"-vigatan ti"
    assert root+" Na-H "+str(r["pts_visible_count"])+" . . . pe . . ." in snippet
    assert not r["full_tail_comparison"]
assert p["comparisons"][0]["bilara_cst_label"]!=p["comparisons"][0]["pts_label"]
assert p["comparisons"][1]["bilara_cst_label"]==p["comparisons"][1]["pts_label"]
for r in p["maps"]: assert r["anchor"].lower() in read(r["url"],r["blob"]).lower(),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
assert not p["conditions"]["printed_edition_verified"] and p["conditions"]["independent_manuscript_witness"] is None and not p["conditions"]["source_emendation"]
print("R100: PTS electronic p210 competing root; p211 agreement; shorthand does not print full tail.")
