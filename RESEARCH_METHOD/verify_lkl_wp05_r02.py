#!/usr/bin/env python3
"""Reproduce selected Vb18 textual counts; no empirical test or language interpretation."""
import hashlib
import json
import sys
from pathlib import Path

REGISTER = Path(__file__).with_name("LKL_WP05_R02_REGISTER.json")
def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python verify_lkl_wp05_r02.py /path/to/pinned/vb18_root-pli-ms.json")
    raw = Path(sys.argv[1]).read_bytes()
    reg = json.loads(REGISTER.read_text(encoding="utf-8"))
    vb = next(s for s in reg["sources"] if s["id"] == "VB-18")
    sha = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    assert sha == vb["blob"], ("Input not the pinned Git blob; do not normalize or reserialize source JSON.", sha)
    corpus = json.loads(raw)
    assert len(reg["enumeration_checks"]) == 4
    assert len(reg["claims"]) == 8 and len({r["id"] for r in reg["claims"]}) == 8
    assert {r["lane"] for r in reg["lane_progress"]} == set(range(1, 13))
    assert len(reg["sources"]) == 4 and len({r["id"] for r in reg["sources"]}) == 4
    checks = 0
    # Summary counts are recorded manually from the exact source segment.
    # Confirm details are the comma-separated explicit enumerations, not ellipses.
    for row in reg["enumeration_checks"]:
        assert row["summary_segment"] in corpus
        counts = []
        for key in row["list_segments"]:
            value = corpus[key]
            assert "…pe…" not in value and "..." not in value
            counts.append(len(value.split(",")))
        assert counts == row["summary_counts"] == row["list_counts"], row["name"]
        checks += len(counts)
    assert checks == 12
    print("12/12 selected source enumerations match; doctrinal/textual check only.")
if __name__ == "__main__":
    main()
