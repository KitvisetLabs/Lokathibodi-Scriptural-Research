#!/usr/bin/env python3
"""Verify textual term/heading/question and pinned foundation checks only."""
import json
import hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError, URLError
from time import sleep
p = json.loads(Path(__file__).with_name("LKL_WP05_R07_SACRED_METHOD.json").read_text(encoding="utf-8"))
def read(url, blob):
    url = url.replace("https://github.com/", "https://raw.githubusercontent.com/").replace("/blob/", "/")
    for attempt in range(5):
        try:
            with urlopen(url, timeout=30) as f:
                raw = f.read()
            break
        except HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt == 4:
                raise
        except (URLError, TimeoutError):
            if attempt == 4:
                raise
        sleep(2 ** attempt)
    assert hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == blob, url
    return raw.decode("utf-8")
s = {r["id"]:json.loads(read(r["url"],r["blob"])) for r in p["sources"]}
assert len(s) == 3
assert len(p["site_records"]) == 4
for r in p["site_records"]:
    assert r["token"] in s[r["source"]][r["segment"]]
assert len(p["stupa_records"]) == 1
for r in p["stupa_records"]:
    assert len(r["tokens"]) == 4
    assert all(t.casefold() in s[r["source"]][r["segment"]].casefold() for t in r["tokens"])
assert {r["segment"] for r in p["dt_headings"]} == {f"dt1.1:{i}.1" for i in range(2,16)}
assert all(s["DT11"][r["segment"]].strip() for r in p["dt_headings"])
assert len(p["yamaka_pairs"]) == 6
for r in p["yamaka_pairs"]:
    assert "?" in s["YA111"][r["forward"]] and "?" in s["YA111"][r["reverse"]]
    assert "vā pana" in s["YA111"][r["reverse"]]
assert len({r["id"] for r in p["maps"]}) == 7
for r in p["maps"]:
    assert r["anchor"] in read(r["url"],r["blob"]), r["id"]
assert len(set(p["seven_book_contact"])) == 7
assert {r["lane"] for r in p["lane_status"]} == set(range(1,13))
print("R07: 4 pilgrimage tokens, 4 stupa tokens, 14 headings, 6 question pairs, 7 base anchors, 12 lane statuses. No historical artefact authentication or empirical test.")
