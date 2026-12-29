#!/usr/bin/env python3
"""Verify actual conditional clauses and pinned base anchors; no empirical causation claims."""
import json
import hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError, URLError
from time import sleep
p = json.loads(Path(__file__).with_name("LKL_WP05_R11_CONDITIONS.json").read_text(encoding="utf-8"))
def read(url, blob):
    url = url.replace("https://github.com/", "https://raw.githubusercontent.com/").replace("/blob/", "/")
    for attempt in range(5):
        try:
            with urlopen(url, timeout=30) as f:
                raw = f.read()
            break
        except HTTPError as e:
            if e.code not in (429,500,502,503,504) or attempt == 4:
                raise
        except (URLError, TimeoutError):
            if attempt == 4:
                raise
        sleep(2 ** attempt)
    assert hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == blob, url
    return raw.decode("utf-8")
s = json.loads(read(p["source"]["url"],p["source"]["blob"]))
assert len(p["sequences"]) == 5
count = 0
for r in p["sequences"]:
    assert len(s[r["segment"]].split(",")) == r["edge_count"]
    for token in r["tokens"]:
        assert token in s[r["segment"]], r["id"]
        count += 1
assert count == p["checks"]["token_pairs"] == 14
assert len(p["reciprocal"]) == 8
assert all(r["marker"] in s[r["segment"]] for r in p["reciprocal"])
assert "paccayāpi" not in s[p["terminal_segment"]["id"]]
assert len({r["id"] for r in p["base_mappings"]}) == 7
for r in p["base_mappings"]:
    assert r["anchor"] in read(r["url"],r["blob"]), r["id"]
assert len(p["counterexamples"]) == 4
assert {r["lane"] for r in p["lane_status"]} == set(range(1,13))
print("R11: five clause counts, 14 directional tokens, 8 reciprocal markers, explicit unpaired terminal clause, 7 base anchors, 12 lanes.")
