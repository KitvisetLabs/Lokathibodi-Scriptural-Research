#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R305_T23_SANIDASSANASAPPATIGHATTIKA_CLOSURE_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
x=json.loads(read(s["bilara"],s["bilara_blob"])); raw=read(s["cst"],s["cst_blob"]);assert len(raw)==s["cst_bytes"]
paras=re.findall(r"<p\b[^>]*>[\s\S]*?</p>",raw.decode("utf-16"))
def norm(z):
    z=re.sub(r"<note>[\s\S]*?</note>","",z)
    z=re.sub(r'<hi rend="paranum">.*?</hi><hi rend="dot">.*?</hi>',"",z)
    z=re.sub(r"<[^>]+>","",z)
    z=re.sub(r"\(\d+\)\.?\s*$","",z)
    return re.sub(r"[\s.,—–…()]","",z.replace("ṃ","ṁ")).lower()

from difflib import SequenceMatcher
t23=json.loads(read(s["t23"],s["t23_blob"]))
last=4229
print("R305DIAG_PARAS",len(paras))
for key in p["t23_closure_keys"][5:]:
    target=norm(t23[f"patthana1.23:{key}"])
    candidates=[(SequenceMatcher(None,norm(paras[i-1]),target,autojunk=False).ratio(),i) for i in range(last+1,min(last+16,len(paras)+1))]
    if not candidates:print("R305DIAG",key,"NO_CANDIDATE");continue
    ratio,i=max(candidates)
    base=norm(paras[i-1])
    edits=[(tag,a,b,c,d,base[a:b],target[c:d]) for tag,a,b,c,d in SequenceMatcher(None,base,target,autojunk=False).get_opcodes() if tag!="equal"]
    print("R305DIAG",key,i,ratio,repr(edits))
    if ratio>.8:last=i
for j in range(4230,len(paras)+1):print("R305TAIL",j,len(norm(paras[j-1])),norm(paras[j-1])[:70])
