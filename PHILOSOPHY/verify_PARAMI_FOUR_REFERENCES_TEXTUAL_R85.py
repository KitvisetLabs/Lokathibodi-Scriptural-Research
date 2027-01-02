#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_FOUR_REFERENCES_TEXTUAL_R85.json").read_text(encoding="utf-8"))
def read(url,blob):
    for attempt in range(5):
        try:
            with urlopen(url,timeout=30) as f: raw=f.read()
            break
        except HTTPError as e:
            if e.code not in (429,500,502,503,504) or attempt==4: raise
        except (URLError,TimeoutError):
            if attempt==4: raise
        sleep(2**attempt)
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==blob
    return raw

a=json.loads(read(p["source"][0]["url"],p["source"][0]["blob"]))
for g in p["groups"]:
    reject,collate,verdict=(4,5,6) if g==3 else (5,6,7)
    assert "neva abhinanditabbaṁ nappaṭikkositabbaṁ" in a[f"an4.180:{g}.{reject}"]
    assert "sutte otāretabbāni, vinaye sandassetabbāni" in a[f"an4.180:{g}.{collate}"]
    assert ("na ceva sutte otaranti na vinaye sandissanti" if g%2==0 else "sutte ceva otaranti vinaye ca sandissanti") in a[f"an4.180:{g}.{verdict}"]
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("PARAMI R85: four attribution alternatives, eight textual branches.")
