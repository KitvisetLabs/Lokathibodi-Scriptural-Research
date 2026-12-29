# Love Money ↔ โลกาธิบดี: cross-corpus evidence bridge

**Task:** LKL-WP01-LM-001 | **Date:** 2026-12-29 | **Status:** source triage + synthetic mathematics audit; independent review pending  
**Lanes:** 2–4, 6–12 (coordination through WP-01, WP-05, WP-11–WP-13, WP-16)  
**Canon invariant:** five books, 94 chapter slots, 12 research lanes; no chapter titles, order or principles changed. No chapter-level placement is inferred.

## 1. Source boundary / ขอบเขต

นำฐาน Love Money มาเชื่อมกับคำถามวิจัยเรื่องการเงิน ประวัติศาสตร์ เศรษฐกิจ การเมือง สังคม ศาสนา และกรอบอาถรรพ์คอนโทรล โดยใช้ข้อมูลอ้างอิงแบบไม่ทำสำเนาเนื้อหาข้าม repository. แหล่งต้นทางเป็น [manifest ที่ตรึง revision](https://github.com/KitvisetLabs/Love-Money-AI-GPTs/blob/6a58b3f03d14ec6a11d19d1a5a5c752a460698ad/datasets/drive-import/manifest.json) ซึ่งระบุ 29 แหล่ง และ 5,280 extracted records. งานรอบนี้ตรวจ **10 แหล่งคัดเลือก / 12 claim records** จากหน้า JSONL จริง ไม่ใช่การตรวจทุกแถวหรือการยืนยันว่าทุกข้ออ้างถูกต้อง. ดู [register แบบเครื่องอ่านได้](LOVE_MONEY_CROSS_CORPUS_REGISTER.json).

The source corpus records creator/project proposals, doctrinal excerpts, interpretations and estimates. The extraction is a research index, not equivalent to the original document: use the manifest's original hash, path/parts, and source page when validating. The source README flags Thai encoding/OCR limitations; the legacy encoding issue (LM-027) and image-only material are expressly outside this initial packet.

**Rights and attribution:** Source IDs, paths, exact pinned commit, original-file SHA-256 and known rights fields are retained per source. The source content is not relicensed by this bridge. Public access ≠ an open-source license or permission to redistribute. Before integrating external open-source work, register creator(s), project/title, original repository or DOI/URL, exact version/commit/publication, declared SPDX/license and scope, modifications, and required attribution/NOTICE; verify compatibility, retain license text if required, and link rather than copy unverified/restricted materials. No new external scientific or financial facts asserted here; the source corpus and synthetic arithmetic are the inputs. 

## 2. Claim and work-package map

| Claim | Source page(s) | Evidence class | Research pathway |
|---|---|---|---|
| LKL-001 | [LM-001](https://github.com/KitvisetLabs/Love-Money-AI-GPTs/blob/6a58b3f03d14ec6a11d19d1a5a5c752a460698ad/datasets/drive-import/records/finance/LM-001-love-money.jsonl) p.4 | INTERPRETATION | WP-12, WP-13, WP-14, WP-17 |
| LKL-002 | [LM-002](https://github.com/KitvisetLabs/Love-Money-AI-GPTs/blob/6a58b3f03d14ec6a11d19d1a5a5c752a460698ad/datasets/drive-import/records/finance/LM-002-chulamani-financial-plan.jsonl) p.2, 6 | HYPOTHESIS | WP-13, WP-14, WP-19 |
| LKL-003 | [LM-014](https://github.com/KitvisetLabs/Love-Money-AI-GPTs/blob/6a58b3f03d14ec6a11d19d1a5a5c752a460698ad/datasets/drive-import/records/dhamma/LM-014-dhamma-practice.jsonl) p.4, 5, 6, 7 | INTERPRETATION | WP-04, WP-05, WP-09 |
| LKL-004 | [LM-014](https://github.com/KitvisetLabs/Love-Money-AI-GPTs/blob/6a58b3f03d14ec6a11d19d1a5a5c752a460698ad/datasets/drive-import/records/dhamma/LM-014-dhamma-practice.jsonl) p.5, 6, 7 | HYPOTHESIS | WP-09, WP-12 |
| LKL-005 | [LM-017](https://github.com/KitvisetLabs/Love-Money-AI-GPTs/blob/6a58b3f03d14ec6a11d19d1a5a5c752a460698ad/datasets/drive-import/records/finance/LM-017-civilization-financial-infrastructure.jsonl) p.1, 3, 4 | INTERPRETATION | WP-05, WP-11, WP-16 |
| LKL-006 | [LM-017](https://github.com/KitvisetLabs/Love-Money-AI-GPTs/blob/6a58b3f03d14ec6a11d19d1a5a5c752a460698ad/datasets/drive-import/records/finance/LM-017-civilization-financial-infrastructure.jsonl) p.7 | HYPOTHESIS | WP-12, WP-13, WP-16 |
| LKL-007 | [LM-018](https://github.com/KitvisetLabs/Love-Money-AI-GPTs/blob/6a58b3f03d14ec6a11d19d1a5a5c752a460698ad/datasets/drive-import/records/finance/LM-018-global-economic-crisis.jsonl) p.3, 7 | HYPOTHESIS | WP-12, WP-13 |
| LKL-008 | [LM-019](https://github.com/KitvisetLabs/Love-Money-AI-GPTs/blob/6a58b3f03d14ec6a11d19d1a5a5c752a460698ad/datasets/drive-import/records/dhamma/LM-019-navakovada.jsonl) p.1, 3, 6 | DOCTRINAL | WP-04, WP-05 |
| LKL-009 | [LM-020](https://github.com/KitvisetLabs/Love-Money-AI-GPTs/blob/6a58b3f03d14ec6a11d19d1a5a5c752a460698ad/datasets/drive-import/records/dhamma/LM-020-wasana-barami.jsonl) p.1, 4, 5 | OPEN | WP-07, WP-10, WP-11 |
| LKL-010 | [LM-025](https://github.com/KitvisetLabs/Love-Money-AI-GPTs/blob/6a58b3f03d14ec6a11d19d1a5a5c752a460698ad/datasets/drive-import/records/business/LM-025-trade-innovation.jsonl) p.1, 2, 3 | HYPOTHESIS | WP-13, WP-14 |
| LKL-011 | [LM-028](https://github.com/KitvisetLabs/Love-Money-AI-GPTs/blob/6a58b3f03d14ec6a11d19d1a5a5c752a460698ad/datasets/drive-import/records/methods/LM-028-event-equation.jsonl) p.1, 2 | INTERPRETATION | WP-01, WP-09, WP-13 |
| LKL-012 | [LM-029](https://github.com/KitvisetLabs/Love-Money-AI-GPTs/blob/6a58b3f03d14ec6a11d19d1a5a5c752a460698ad/datasets/drive-import/records/methods/LM-029-sacred-ceiling-equation.jsonl) p.3, 4 | HYPOTHESIS | WP-09, WP-10, WP-12 |

Labels follow [the epistemic framework](EPISTEMIC_FRAMEWORK.md); source occurrence is not validation. Do not treat hypotheses as empirical findings, religious doctrine as physical science, or one local account as representative of a community.

## 3. First bounded research increment: two formula boundary audits

### A. LM-029, Sacred Ceiling model (pp. 3–4)

The source defines (e=b+c+d), (P=|ae|), (f=-ge), and (X=|af/e|). A symbolic consequence is (X=|ag|) **only on the domain (e ≠ 0)**. Nonzero b, c, d alone do not guarantee a nonzero sum. Its stated domain also excludes a=0 and requires g≥1, so X>0 for all finite values satisfying that domain. Any use of (n/(PX)) requires nonzero P and X; if n is finite and fixed, a divergence may be discussed as a limit, not a defined value at P·X=0. Aggregating institutional, purchasing and supernatural categories requires commensurable operational units before any empirical model; the source's variables are not validated measures.

Synthetic SCE-01 to SCE-04 check ordinary, signed and zero-sum cases. For example, b=2,c=-1,d=-1 gives e=0 and makes the original X undefined, even though |ag| would return 4 if cancellation were applied improperly. This is a boundary case excluded by the original stated domain, not a counterexample inside that domain. It exposes a data-validation requirement.

This is algebraic consistency work only. Do not apply the model to rank, diagnose, accuse, manipulate or punish people or groups; do not equate authority, lawful dissent or religious affiliation with moral or spiritual status.

### B. LM-017, economic-flow model (p. 7)

The source proposes (E=HDFm/S). If S is interpreted as a loss fraction, D is currency/person/payment and F is payments/time, the units of E are currency/time (assuming m and S dimensionless), but the result is undefined at S=0 and unbounded as positive S approaches zero for fixed H,D,F,m. If S denotes a cost amount instead, units differ; the source needs a precise definition. No real economic forecast follows from the formula alone.

We tested a **separate illustrative accounting benchmark**, not a correction attributed to the source: for gross amount per beneficiary (D_g), quantity (G=HD_gF) and fractional leakage (0 ≤ l ≤ 1), direct retained flow (R=G(1-l)) is bounded between 0 and G. Do not subtract leakage twice where a source amount is already net. Economic multipliers, effects on aggregate output, distributional consequences and exchange-rate claims need separate modelling and dated independent evidence.

| Leakage (synthetic) | Source form with H=100,D=10,F=1,m=1 | Accounting benchmark, gross G=1,000 |
|---:|---:|---:|
| 1 | 1,000 | 0 |
| 0.1 | 10,000 | 900 |
| 0.01 | 100,000 | 990 |
| 0 | undefined | 1,000 |

Eight synthetic numerical tests passed in a JavaScript arithmetic smoke test (4 SCE + 4 FLOW rows). They are not measurements, financial advice, validated forecasts, proof of a supernatural field, or any empirical result about behaviour. The field analogies in LM-014 pp.5–7 remain metaphors/unestablished hypotheses.

## 4. Reproduce and extend

1. Open the [pinned source manifest](https://github.com/KitvisetLabs/Love-Money-AI-GPTs/blob/6a58b3f03d14ec6a11d19d1a5a5c752a460698ad/datasets/drive-import/manifest.json); check each source record's path, extraction status, original-file hash, source-specific license and source count. Read the original page if possible and record edition/date/translation, missing text or discrepancies. 
2. Compare each claim in the machine-readable register against its **page field** (not assumed equal to JSONL line number). Correct the paraphrase or downgrade its classification rather than conflating doctrine, scenario, metaphor and observation.
3. Independently evaluate SCE and FLOW fixtures using the equations and domain rules in §3, noting JSON null as undefined. Run, for example, the following Python standard-library check from this directory (the equivalent arithmetic was run in JavaScript in this packet; Python execution has not been performed):
   
```python
import json, math
from pathlib import Path
r=json.loads(Path("LOVE_MONEY_CROSS_CORPUS_REGISTER.json").read_text(encoding="utf-8"))
assert len(r["sources"]) == 10 and len(r["claims"]) == 12
for q in r["synthetic_fixtures"]:
    if q["id"].startswith("SCE"):
        e=q["b"]+q["c"]+q["d"]; f=-q["g"]*e
        x=None if e==0 else abs(q["a"]*f/e)
        assert e==q["e"] and f==q["f"] and abs(q["a"]*e)==q["P"]
        assert (e!=0)==q["domain_ok"] and x==q["X"]
        if e!=0: assert x==abs(q["a"]*q["g"])
    else:
        G=q["H"]*q["D"]*q["F"]; l=q["loss"]
        y=None if l==0 else G*q["m"]/l
        assert y==q["source_formula"]
        R=G*(1-l)
        assert 0<=R<=G and math.isclose(R,q["bounded_net_benchmark"])
print("8 synthetic arithmetic fixtures passed; no empirical inference")
```

## 5. Cold-start handoff / ส่งต่อผู้วิจัย

- **Next packet LKL-WP12-LM-002:** define period/location for a historical money-and-institutions comparison, then add independently sourced claim rows. Start from [WP-12 and WP-13](../RESEARCH_ROADMAP.md), the [Cantillon bibliography](../SOURCES/README.md), and LKL-006/007/011/012. Do not infer historical causation from project scenarios.
- **Parallel WP-05/WP-11:** compare primary textual evidence for mindfulness, ethical conduct, Vessantara motifs and religious institutions using named traditions and dated editions; see [Lane 3 charter](LANE_03_RESEARCH_CHARTER.md) and LKL-003/005/008/009. Local fieldwork requires consent, privacy safeguards and community review.
- **Parallel WP-16:** verify contemporary identity/money-transfer claims against current primary technical documentation, independent evidence, and social/governance risks. No live transactions, biometric collection or monetary projections are authorized by this dossier.
- **Data/quality owner:** record page verification and rights/edition review, create claim correction history; coordinate source repairs with Love Money, not duplicates. Ketskaew owns engineering, Pangola owns agricultural datasets, LiMeiHua owns financial infrastructure. Leave any genuinely unknown chapter titles unassigned.
- **Completion gate:** every expanded claim has primary source/version/rights/locator, evidence label, method, alternatives, limitations, reproducible checks and next owner/work package; reviewer can restart without private chat history. Source triage and arithmetic checks are completed, independent original-page verification and empirical research remain open.

