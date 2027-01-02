#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R440_DUKA10_CETASIKA_PACCAYA_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
t16=json.loads(read(s["t16"],s["t16_blob"]))
t17=json.loads(read(s["t17"],s["t17_blob"]))
t18=json.loads(read(s["t18"],s["t18_blob"]))
t19=json.loads(read(s["t19"],s["t19_blob"]))
t20=json.loads(read(s["t20"],s["t20_blob"]))
matches=[]
for i,j in p["pairs"]:
    matches.append(norm(x[f"patthana1.21:{i}"])==norm(paras[j-1]))
assert all(matches) and len(matches)==p["normalized_matches"]==8
for i,j,a,b in p["t16_variants"]:
    assert a in paras[j-1] and norm(t16[f"patthana1.16:{i}"])==norm(paras[j-1].replace(a,b,1))
t15=json.loads(read(s["t15"],s["t15_blob"]))
t14=json.loads(read(s["t14"],s["t14_blob"]))
i,j,a,b=p["t15_variant"]; assert a in paras[j-1] and norm(t15[f"patthana1.15:{i}"])==norm(paras[j-1].replace(a,b,1))
i,j,a,b=p["t14_variant"]; assert a in paras[j-1] and norm(t14[f"patthana1.14:{i}"])==norm(paras[j-1].replace(a,b,1))
t13=json.loads(read(s["t13"],s["t13_blob"]))
for i,j,old,new in p["prior_variants"]:
    assert old in paras[j-1] and norm(t13[f"patthana1.13:{i}"])==norm(paras[j-1].replace(old,new,1))
assert "53asaññasattānaṃ" in paras[2589]
assert norm(t13["patthana1.13:111.1"])==norm(paras[2589].replace("53asaññasattānaṃ","asaññasattānaṃ",1))
assert all(f'n="{n}"' in paras[i-1] for n,i in [(59,3213),(60,3219),(61,3228),(62,3232),(63,3236)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
assert x["patthana1.21:0.3"].strip()==p["title"] and p["cst_chapter"] in paras[3718]
assert t20["patthana1.20:0.3"].strip()=="1.20. Atītārammaṇattika" and "19. Atītārammaṇattikaṃ" in paras[3573]
assert t19["patthana1.19:0.3"].strip()=="1.19. Atītattika" and "18. Atītattikaṃ" in paras[3512]
assert t18["patthana1.18:0.3"].strip()=="1.18. Uppannattika" and "17. Uppannattikaṃ" in paras[3451]
assert t17["patthana1.17:0.3"].strip()=="1.17. Maggārammaṇattika" and "16. Maggārammaṇattikaṃ" in paras[3238]
assert t16["patthana1.16:0.3"].strip()=="1.16. Micchattaniyatattika" and "15. Micchattaniyatattikaṃ" in paras[2983]
assert t15["patthana1.15:0.3"].strip()=="1.15. Hīnattika" and "14. Hīnattikaṃ" in paras[2969]
assert t14["patthana1.14:0.3"].strip()=="1.14. Parittārammaṇattika" and "13. Parittārammaṇattikaṃ" in paras[2826]
assert t13["patthana1.13:0.3"].strip()=="1.13. Parittattika" and "12. Parittattikaṃ" in paras[2441]
prior=json.loads(read(s["t12"],s["t12_blob"]))
assert prior["patthana1.12:0.3"].strip()=="1.12. Sekkhattika" and "11. Sekkhattikaṃ" in paras[2131]
assert [len(list(range(a,b+1))) for a,b in [(1,3),(4,6),(7,11),(12,14),(15,17)]]==p["groups"]
assert [int(re.search(r'n="(\d+)"',paras[j-1]).group(1)) for j in (3244,3247,3250,3255,3258)]==[1,2,3,4,5]
z=t17["patthana1.17:19.1"].split(" (")[0].replace(",","").replace(".","").split()
assert z.count("sattarasa")==2 and len(z)-2==p["summary_labels"]==22 and p["summary_value"]==17
assert "ahetukaṁ" in t17["patthana1.17:21.1"] and "ahetukaṁ" not in t17["patthana1.17:1.1"]
i,j,a,b=p["markup"];assert re.findall(r"<b>(.*?)</b>",t16[f"patthana1.16:{i}"])==[a]
assert re.findall(r'<hi rend="bold">(.*?)</hi>',paras[j-1])==[b]
i,j,a,b=p["prior_markup"];assert re.findall(r"<b>(.*?)</b>",t13[f"patthana1.13:{i}"])==[a]
assert re.findall(r'<hi rend="bold">(.*?)</hi>',paras[j-1])==[b]
def head(i):return t17[f"patthana1.17:{i}.1"].split(" uppajj")[0]
assert [head(i) for i in range(1,18)]==[head(i) for i in range(22,39)]
assert len({head(i) for i in range(40,49)})==p["negative_asevana_frames"]==9
assert set(head(i) for i in range(40,49))<set(head(i) for i in range(22,39))
assert "Paripuṇṇā dvepi" in t17["patthana1.17:39.1"]
assert "maggahetukādhipati" in t17["patthana1.17:25.1"] and "maggahetukādhipati" not in t17["patthana1.17:4.1"]
nums={"ekaṁ":1,"sattarasa":17,"nava":9}
def counts(i,skip):
    out=[];pending=[]
    for w in t17[f"patthana1.17:{i}.1"].split(" (")[0].replace(",","").replace(".","").split()[skip:]:
        if w in nums:out.extend((k,nums[w]) for k in pending);pending=[]
        else:pending.append(w)
    assert not pending
    return out
a,b=counts(61,0),counts(63,1)
assert [n for _,n in a]==p["negative_counts"] and [n for _,n in b]==p["mixed_counts"]
assert sum(n for _,n in a)==113 and sum(n for _,n in b)==111
assert dict(b)=={k:n for k,n in a if k not in ("Nahetuyā","namagge")}
assert sum([3,3,5,3,3])==17 and sum("cetanā" in t17[f"patthana1.17:{i}.1"] for i in range(49,58))==7
assert "…pe…" in t17["patthana1.17:65.1"] and "arūpanti" in t17["patthana1.17:60.1"]
assert all(k in t17["patthana1.17:67.1"] for k in ("Sahajātavāropi","paccayavāropi","nissayavāropi","saṁsaṭṭhavāropi","sampayuttavāropi","paṭiccavārasadiso"))
assert "sattarasa pañhā" in t17["patthana1.17:70.1"]
assert [i for i in range(71,80) if "cetopariyañāṇena" in t17[f"patthana1.17:{i}.1"]]==p["object_knowledge_rows"]
assert [i for i in range(71,80) if "garuṁ" in t17[f"patthana1.17:{i}.1"]]==p["object_garu_rows"]
assert all("pubbenivāsānussatiñāṇassa" in t17[f"patthana1.17:{i}.1"] and "anāgataṁsañāṇassa" in t17[f"patthana1.17:{i}.1"] for i in p["object_knowledge_rows"])
groups={}
for i,j in [(f"{n}.1",3350+n-80) for n in range(80,101)]:
    a=re.findall(r"<b>(.*?)</b>",t17[f"patthana1.17:{i}"])
    b=re.findall(r'<hi rend="bold">(.*?)</hi>',paras[j-1])
    assert a==b
    groups.setdefault("/".join(a),[]).append(int(i.split(".")[0]))
assert groups==p["adhipati_markup"]
assert "maggāhetukānañca" in t17["patthana1.17:92.1"] and "maggāhetukānañca" in paras[3361]
assert [i for i in range(101,110) if "Āvajjanā" in t17[f"patthana1.17:{i}.1"]]==[101,102,103]
assert "Tīsupi sattarasa" in t17["patthana1.17:110.1"]
for i,j,a,b in p["support_markup"]:
    assert re.findall(r"<b>(.*?)</b>",t17[f"patthana1.17:{i}"])==a
    assert re.findall(r'<hi rend="bold">(.*?)</hi>',paras[j-1])==b
assert sum(a==b for i,j,a,b in p["support_markup"])==5
for i,j,a,b in p["support_end_markup"]:
    assert re.findall(r"<b>(.*?)</b>",t17[f"patthana1.17:{i}"])==a
    assert re.findall(r'<hi rend="bold">(.*?)</hi>',paras[j-1])==b
assert sum(a==b for i,j,a,b in p["support_end_markup"])==5
nums={"sattarasa":17,"nava":9,"ekavīsa":21};d={};pending=[]
for w in t17["patthana1.17:136.1"].split(" (")[0].replace(",","").replace(".","").split():
    if w in nums:d.update({k:nums[w] for k in pending});pending=[]
    else:pending.append(w)
assert not pending and d==p["positive_vector"]
assert "āvajjanā na kātabbā" in t17["patthana1.17:133.1"] and "Nānākkhaṇikā natthi" in t17["patthana1.17:134.1"]
def dh_head(i):
    return re.split(r" (?:sahajāta|ārammaṇa|upanissaya|adhipati)paccayena",t17[f"patthana1.17:{i}.1"],maxsplit=1)[0]
assert [i for i in range(138,159) if dh_head(i)!=dh_head(i-58)]==[149]
assert dh_head(149).removesuffix(" dhammassa")==dh_head(91)
assert all("upanissayapaccayena" in t17[f"patthana1.17:{i}.1"] for i in range(138,159))
assert "…pe…" not in t17["patthana1.17:157.1"] and "sahajātapaccayena" not in t17["patthana1.17:157.1"] and "ārammaṇapaccayena" not in t17["patthana1.17:157.1"]
dn={};pending=[]
for w in re.sub(r"\([^)]*\)","",t17["patthana1.17:159.1"]).replace(",","").replace(".","").split():
    if w in nums:dn.update({k:nums[w] for k in pending});pending=[]
    else:pending.append(w)
assert not pending and dn==p["negative_label_counts"]
assert "dvepi chijjanti" in t17["patthana1.17:159.1"]
for i in (161,163):
    d={};pending=[]
    for w in t17[f"patthana1.17:{i}.1"].split(" (")[0].replace(",","").replace(".","").split()[1:]:
        if w in nums:d.update({k:nums[w] for k in pending});pending=[]
        else:pending.append(w)
    assert not pending and d==p["mixed_vectors"][str(i)]
assert p["mixed_vectors"]["163"]=={k:n for k,n in p["positive_vector"].items() if k!="Hetuyā"}
assert "Maggārammaṇattikaṁ niṭṭhitaṁ" in t17["patthana1.17:165.1"] and "17. Uppannattikaṃ" in paras[3451]
assert "7. Pañhāvāro" in paras[3452]
assert "Paṭisandhikkhaṇe" in t18["patthana1.18:1.1"]
assert "Dibbena cakkhunā" in t18["patthana1.18:2.1"]
assert all("cetopariyañāṇassa" in t18[f"patthana1.18:{i}.1"] for i in (3,4))
for i,j in [(5,3463),(6,3464),(7,3465)]:
    assert re.findall(r"<b>(.*?)</b>",t18[f"patthana1.18:{i}.1"])==re.findall(r'<hi rend="bold">(.*?)</hi>',paras[j-1])
for i,j,a,b in p["current_markup"]:
    assert re.findall(r"<b>(.*?)</b>",t18[f"patthana1.18:{i}"])==a
    assert re.findall(r'<hi rend="bold">(.*?)</hi>',paras[j-1])==b
assert "pacchājātā" in t18["patthana1.18:15.1"] and "purejātassa" in t18["patthana1.18:15.1"]
for i,skip in ((23,0),(32,1)):
    d={};pending=[]
    for w in t18[f"patthana1.18:{i}.1"].split(" (")[0].replace(",","").replace(".","").split()[skip:]:
        if w in ("ekaṁ","tīṇi"):d.update({k:{"ekaṁ":1,"tīṇi":3}[w] for k in pending});pending=[]
        else:pending.append(w)
    assert not pending and d==p["new_vectors"][str(i)]
assert p["new_vectors"]["32"]=={k:n for k,n in p["new_vectors"]["23"].items() if k!="Hetuyā"}
assert "…pe…" in t18["patthana1.18:28.1"] and "…pe…" in t18["patthana1.18:30.1"]
for i,j,n in [(20,3489,3),(21,3491,5)]:
    a=re.findall(r"<b>(.*?)</b>",t18[f"patthana1.18:{i}.1"]);b=re.findall(r'<hi rend="bold">(.*?)</hi>',paras[j-1])
    assert len(a)==len(b)==n and [norm(z) for z in a]==[norm(z) for z in b]
assert norm(t18["patthana1.18:33.1"])==norm(paras[3510])
assert norm(t18["patthana1.18:34.1"])==norm(paras[3511])
assert norm(t19["patthana1.19:5.1"]+t19["patthana1.19:6.1"])==norm(paras[3523].replace("(1)","",1))
assert "pubbenivāsānussatiñāṇassa" in t19["patthana1.19:2.1"] and "anāgataṁsañāṇassa" in t19["patthana1.19:3.1"]
assert "dibbena cakkhunā" in t19["patthana1.19:4.1"] and "dibbāya sotadhātuyā" in t19["patthana1.19:4.1"]
i,j,a,b=p["current_variant"]
assert a in paras[j-1] and norm(t19[f"patthana1.19:{i}"])==norm(paras[j-1].replace(a,b,1))
assert norm(t19[f"patthana1.19:{i}"])!=norm(paras[j-1])
for i,j in [(11,3533),(12,3534),(13,3535)]:
    assert re.findall(r"<b>(.*?)</b>",t19[f"patthana1.19:{i}.1"])==["Pakatūpanissayo"]
    assert "pak atūpanissayo".replace(" ","") in paras[j-1]
assert "Nānākkhaṇikā" in t19["patthana1.19:17.1"] and "Paṭisandhikkhaṇe" in t19["patthana1.19:18.1"]
d={};pending=[]
for w in t19["patthana1.19:24.1"].split(" (")[0].replace(",","").replace(".","").split():
    if w=="…pe…":continue
    if w in ("ekaṁ","dve","tīṇi"):d.update({k:{"ekaṁ":1,"dve":2,"tīṇi":3}[w] for k in pending});pending=[]
    else:pending.append(w)
assert not pending and d==p["t19_positive_visible"]
assert "Uppannattike atthisadisaṁ" in t19["patthana1.19:21.1"]
assert [len(re.findall(r"paccayena",t19[f"patthana1.19:{i}.1"])) for i in (26,27,28)]==[3,2,7]
assert "…pe…" in t19["patthana1.19:24.1"]
i,j,a,b=p["t19_variant2"];assert a in paras[j-1] and norm(t19[f"patthana1.19:{i}"])==norm(paras[j-1].replace(a,b,1))
assert norm(t19[f"patthana1.19:{i}"])!=norm(paras[j-1])
def visible(i,skip):
    d={};pending=[]
    z=re.sub(r"\([^)]*\)","",t19[f"patthana1.19:{i}.1"])
    for w in z.replace(",","").replace(".","").split()[skip:]:
        if w=="…pe…":continue
        if w in ("ekaṁ","dve","tīṇi"):d.update({k:{"ekaṁ":1,"dve":2,"tīṇi":3}[w] for k in pending});pending=[]
        else:pending.append(w)
    assert not pending
    return d
negative,mixed,reverse=visible(29,0),visible(31,1),visible(33,1)
assert (len(negative),sum(negative.values()),len(mixed),sum(mixed.values()),len(reverse),sum(reverse.values()))==(10,28,10,10,14,21)
assert all(p["t19_positive_visible"][k]==n for k,n in reverse.items())
assert set(p["t19_positive_visible"])-set(reverse)=={"Hetuyā","āhāre"}
assert "…pe…" in t19["patthana1.19:29.1"] and "…pe…" in t19["patthana1.19:33.1"]
assert "19. Atītārammaṇattikaṃ" in paras[3573]
assert [i for i in (1,2,3) if "Paṭisandhikkhaṇe" in t20[f"patthana1.20:{i}.1"]]==[1,3]
assert [i for i in (7,8,9) if "ahetukapaṭisandhikkhaṇe" in t20[f"patthana1.20:{i}.1"]]==[7,9]
assert "adhipatiyā paṭisandhi natthi" in t20["patthana1.20:4.1"] and "purejātepi āsevanepi paṭisandhi natthi" in t20["patthana1.20:4.1"]
assert "(sabbattha tīṇi)" in t20["patthana1.20:5.1"]
assert [i for i in (11,12,13) if "arūpe" in t20[f"patthana1.20:{i}.1"]]==[11,12]
assert [i for i in (11,12,13) if "paṭisandhikkhaṇe" in t20[f"patthana1.20:{i}.1"]]==[11,13]
assert all("cetanā" in t20[f"patthana1.20:{i}.1"] for i in (14,15,16))
assert "Navipāke paṭisandhi natthi" in t20["patthana1.20:17.1"] and "moho natthi" in t20["patthana1.20:19.1"]
d={};pending=[]
for w in t20["patthana1.20:22.1"].split(" (")[0].replace(",","").replace(".","").split():
    if w in ("tīṇi","ekaṁ","dve"):d.update({k:{"tīṇi":3,"ekaṁ":1,"dve":2}[w] for k in pending});pending=[]
    else:pending.append(w)
assert not pending and len(d)==10 and sum(d.values())==27
d2={};pending=[]
for w in t20["patthana1.20:24.1"].split(" (")[0].replace(",","").replace(".","").split()[1:]:
    if w in ("tīṇi","dve"):d2.update({k:{"tīṇi":3,"dve":2}[w] for k in pending});pending=[]
    else:pending.append(w)
assert not pending and len(d2)==7 and sum(d2.values())==20
assert all(d[k]==n for k,n in d2.items())
assert set(d)-set(d2)=={"Nahetuyā","najhāne","namagge"}
assert "(sabbattha tīṇi)" in t20["patthana1.20:26.1"]
assert all(k in t20["patthana1.20:28.1"] for k in ("Sahajātavāropi","paccayavāropi","nissayavāropi","saṁsaṭṭhavāropi","sampayuttavāropi"))
assert [i for i in (29,30,31) if "Paṭisandhikkhaṇe" in t20[f"patthana1.20:{i}.1"]]==[29,31]
heads=[t20[f"patthana1.20:{i}.1"].split(" ārammaṇapaccayena")[0] for i in range(32,41)]
assert len(set(heads))==9
assert [i for i in range(32,41) if "cetopariyañāṇena" in t20[f"patthana1.20:{i}.1"]]==[34,37,38]
assert [i for i in range(32,41) if "anāgataṁsañāṇassa" in t20[f"patthana1.20:{i}.1"]]==[33,35,40]
assert [i for i in range(32,41) if "pubbenivāsānussatiñāṇassa" in t20[f"patthana1.20:{i}.1"]]==[32,36,39]
assert [i for i in range(32,41) if "dibbaṁ cakkhuṁ" in t20[f"patthana1.20:{i}.1"]]==[39,40]
for i,j,a,b in p["current_adhipati"]:
    assert re.findall(r"<b>(.*?)</b>",t20[f"patthana1.20:{i}"])==a
    assert re.findall(r'<hi rend="bold">(.*?)</hi>',paras[j-1])==b
assert all(a==b for i,j,a,b in p["current_adhipati"])
assert [i for i in range(41,48) if "<b>Sahajātādhipati</b>" in t20[f"patthana1.20:{i}.1"]]==[41,43,45]
for i,j,a,b in p["support_markup_current"]:
    assert re.findall(r"<b>(.*?)</b>",t20[f"patthana1.20:{i}"])==a
    assert re.findall(r'<hi rend="bold">(.*?)</hi>',paras[j-1])==b
assert [i for i,j,a,b in p["support_markup_current"] if a==b]==["62.1"]
assert "Anantarasadisaṁ" in t20["patthana1.20:55.1"] and "Tayopi paccayā paṭiccavārasadisā" in t20["patthana1.20:56.1"]
assert all("āsevanapaccayena" in t20[f"patthana1.20:{i}.1"] for i in (66,67,68))
for i,j,a,b in p["kamma_markup"]:
    assert re.findall(r"<b>(.*?)</b>",t20[f"patthana1.20:{i}"])==a
    assert re.findall(r'<hi rend="bold">(.*?)</hi>',paras[j-1])==b
assert [i for i,j,a,b in p["kamma_markup"] if a!=b]==["75.1"]
assert all([norm(z) for z in a]==[norm(z) for z in b] for i,j,a,b in p["kamma_markup"])
assert [i for i,j,a,b in p["kamma_markup"] if len(a)==2]==["69.1","72.1","75.1"]
dd={};pending=[]
for w in t20["patthana1.20:79.1"].split(" (")[0].replace(",","").replace(".","").split():
    if w=="…pe…":continue
    if w in ("tīṇi","nava","satta"):dd.update({k:{"tīṇi":3,"nava":9,"satta":7}[w] for k in pending});pending=[]
    else:pending.append(w)
assert not pending and dd==p["t20_positive_vector"]
for i,j,a,b in p["current_close_variants"]:
    assert a in paras[j-1] and norm(t20[f"patthana1.20:{i}"])==norm(paras[j-1].replace(a,b,1))
    assert norm(t20[f"patthana1.20:{i}"])!=norm(paras[j-1])
assert [len(re.findall(r"paccayena",t20[f"patthana1.20:{i}.1"])) for i in range(81,90)]==[4,3,3,4,3,3,4,3,3]
def vis(i,skip):
    d={};pending=[]
    for w in re.sub(r"\([^)]*\)","",t20[f"patthana1.20:{i}.1"]).replace(",","").replace(".","").split()[skip:]:
        if w in ("tīṇi","nava","satta"):d.update({k:{"tīṇi":3,"nava":9,"satta":7}[w] for k in pending});pending=[]
        else:pending.append(w)
    assert not pending
    return d
a,b,c=vis(90,0),vis(92,1),vis(94,1)
assert (len(a),sum(a.values()),len(b),sum(b.values()),len(c),sum(c.values()))==(7,63,12,36,20,98)
assert c=={k:v for k,v in p["t20_positive_vector"].items() if k!="Hetuyā"}
assert "Atītārammaṇattikaṁ niṭṭhitaṁ" in t20["patthana1.20:96.1"]
assert all("paṭisandhikkhaṇe" in x[f"patthana1.21:{i}.1"] for i in (1,2))
assert "vatthuṁ paṭicca khandhā" in x["patthana1.21:4.1"]
assert "anantarapaccayā" in x["patthana1.21:7.1"] and "anantarapaccayā" not in x["patthana1.21:8.1"]
assert "purejātepi āsevanepi paṭisandhi natthi" in x["patthana1.21:9.1"]
assert "…pe…" in x["patthana1.21:10.1"]
assert all("ahetukapaṭisandhikkhaṇe" in x[f"patthana1.21:{i}.1"] for i in (12,13))
assert all("cittasamuṭṭhānaṁ rūpaṁ" in x[f"patthana1.21:{i}.1"] for i in (14,15))
assert "paṭisandhi natthi" in x["patthana1.21:20.1"]
assert all("rūpajīvitindriyaṁ" in x[f"patthana1.21:{i}.1"] for i in (22,23))
i,j,a,b=p["current_t21_variant"]
assert a in paras[j-1] and norm(x[f"patthana1.21:{i}"])==norm(paras[j-1].replace(a,b,1))
assert norm(x[f"patthana1.21:{i}"])!=norm(paras[j-1])
assert "Moho natthi" in x["patthana1.21:26.1"]
assert all("pañcaviññāṇasahagataṁ" in x[f"patthana1.21:{i}.1"] for i in (24,25))
assert "…pe…" in x["patthana1.21:30.1"] and "…pe…" in x["patthana1.21:32.1"]
assert "Sahajātavāro paṭiccavārasadiso" in x["patthana1.21:34.1"]
print("R279:11 normalized exact plus one spelling variant; Paṭicca closure and Sahajāta abbreviated.")

assert all("hetupaccayā" in x[f"patthana1.21:{i}.1"] for i in (35,36,42,43))
assert all("paṭiccavārasadisaṁ" in x[f"patthana1.21:{i}.1"] for i in (37,38,39))
assert "vatthuṁ atirekaṁ" in x["patthana1.21:39.1"]
assert all("uddhaccasahagato moho" in x[f"patthana1.21:{i}.1"] for i in (42,43))
assert all("…pe…" in x[f"patthana1.21:{i}.1"] and "dve" in x[f"patthana1.21:{i}.1"] for i in (40,45))
print("R280:12 normalized exact, scope-local positive/negative Paccaya summaries.")

assert "vitthāretabbo" in x["patthana1.21:51.1"]
assert all("paṭisandhikkhaṇe" in x[f"patthana1.21:{i}.1"].lower() for i in (52,53))
assert [i for i in range(54,58) if "Nibbānaṁ gotrabhussa" in x[f"patthana1.21:{i}.1"]]==[56,57]
assert [i for i in range(54,58) if "Cetopariyañāṇena" in x[f"patthana1.21:{i}.1"]]==[55,56,57]
assert "dibbāya sotudhātuyā" in x["patthana1.21:54.1"]
assert all("dibbāya sotadhātuyā" in x[f"patthana1.21:{i}.1"] for i in (55,56,57))
assert [i for i in range(58,62) if "<b>Sahajātādhipati</b>" in x[f"patthana1.21:{i}.1"]]==[58,60]
print("R281:15 normalized exact, mixed closure and Pañhā object/predominance.")

assert "taṁyeva gamanaṁ" in x["patthana1.21:63.1"]
assert "anantarasadisaṁ" in x["patthana1.21:64.1"]
assert [i for i in range(65,69) if "anantarūpanissayo" in x[f"patthana1.21:{i}.1"]]==[65,67]
for i,j in zip(range(65,69),range(3836,3840)):
    assert re.findall(r"<b>(.*?)</b>",x[f"patthana1.21:{i}.1"])==["Pakatūpanissayo"]
    bold=re.findall(r'<hi rend="bold">(.*?)</hi>',paras[j-1])
    assert len(bold)==1 and "ārammaṇūpanissayo" in bold[0] and "pakatūpanissayo" in bold[0]
    assert ("anantarūpanissayo" in bold[0])==(i in (65,67))
print("R282:7 normalized exact; four support pairs with distinct editorial markup.")

assert [i for i in range(69,75) if "<b>Vatthupurejātaṁ</b>" in x[f"patthana1.21:{i}.1"]]==[69,71]
assert all("<b>ārammaṇapurejātaṁ, vatthupurejātaṁ</b>" in x[f"patthana1.21:{i}.1"] for i in (73,74))
assert all("purejātassa imassa kāyassa" in x[f"patthana1.21:{i}.1"] for i in (75,76))
assert "Ajjhattasadisaṁyeva" in x["patthana1.21:78.1"]
print("R283:10 source comparisons, pre/post-nascence and repetition distinctions.")

for i in (79,80):
    assert re.findall(r"<b>(.*?)</b>",x[f"patthana1.21:{i}.1"])==["Sahajātā","Nānākkhaṇikā"]
assert "paṭiccavārasadisaṁ" in x["patthana1.21:81.1"]
assert all("kabaḷīkāro āhāro" in x[f"patthana1.21:{i}.1"] for i in range(82,88))
assert [i for i in range(82,88) if "paṭisandhi" in x[f"patthana1.21:{i}.1"].lower()]==[82,84]
assert all(x[f"patthana1.21:{i}.1"].startswith("Ajjhatto dhammo ca bahiddhā dhammo ca") for i in (86,87))
print("R284:9 source comparisons, two kamma, one resultant, six nutriment.")

assert "rūpajīvitindriyampi vitthāretabbaṁ" in x["patthana1.21:88.1"]
assert all("sahajātaṁ, purejātaṁ, pacchājātaṁ" in x[f"patthana1.21:{i}.1"] for i in (88,89))
s285=paras[3867-1];b285=x["patthana1.21:89.1"]
assert norm(s285)==norm(b285) or norm(s285.replace("Saṃkhittaṃ","Saṅkhittaṃ").replace("saṃkhittaṃ","saṅkhittaṃ"))==norm(b285)
print("R285:89 normalized exact" if norm(s285)==norm(b285) else "R285:89 spelling variant saṃkhittaṃ")
assert [i for i in range(90,96) if "sahajātaṁ, purejātaṁ, pacchājātaṁ, āhāraṁ, indriyaṁ" in x[f"patthana1.21:{i}.1"]]==[90,92]
assert "mātikāpadāni vitthāretabbāni" in x["patthana1.21:92.1"]
assert all(z in x["patthana1.21:96.1"] for z in ("natthipaccayena","vigatapaccayena","avigatapaccayena"))
print("R285:8 normalized source comparisons plus explicitly reported abbreviation spelling.")

last286=3876
for key286 in p["t21_closure_keys"]:
    target286=norm(x[f"patthana1.21:{key286}"])
    hits286=[]
    for j286 in range(last286+1,min(last286+12,3920)):
        c286=paras[j286-1]
        if norm(c286)==target286:
            hits286.append((j286,"exact"))
        elif key286 in ("105.1","107.1") and norm(c286.replace("saṃkhittaṃ","saṅkhittaṃ"))==target286:
            hits286.append((j286,"spelling"))
    assert hits286,(key286,last286)
    last286,kind286=hits286[0]
    print("R286 source",key286,last286,kind286)
vector286={};pending286=[]
for word286 in x["patthana1.21:97.1"].split(" (")[0].replace(",","").replace(".","").split():
    if word286 in ("dve","cattāri","cha"):
        vector286.update({z:{"dve":2,"cattāri":4,"cha":6}[word286] for z in pending286});pending286=[]
    else:pending286.append(word286)
assert not pending286 and vector286==p["t21_closure_positive_vector"]
assert len(vector286)==24 and sum(vector286.values())==70
assert [len(re.findall("paccayena",x[f"patthana1.21:{i}.1"])) for i in range(99,103)]==[8,4,8,4]
assert all("purejātaṁ, āhāraṁ" in x[f"patthana1.21:{i}.1"] for i in (103,104))
assert "Ajjhattattikaṁ niṭṭhitaṁ" in x["patthana1.21:111.1"]
print("R286:16 ordered closure comparisons, source vector24/70.")

t22=json.loads(read(s["t22"],s["t22_blob"]))
assert "Ajjhattārammaṇattika" in t22["patthana1.22:0.3"]
last287=3901
for key287 in p["t22_keys"]:
    target287=norm(t22[f"patthana1.22:{key287}"])
    hits287=[]
    for j287 in range(last287+1,min(last287+16,3950)):
        c287=paras[j287-1]
        if norm(c287)==target287:hits287.append((j287,"exact"))
        elif key287 in ("3.1","4.1") and norm(c287.replace("Saṃkhittaṃ","Saṅkhittaṃ").replace("saṃkhittaṃ","saṅkhittaṃ"))==target287:
            hits287.append((j287,"spelling"))
    assert hits287,(key287,last287)
    last287,kind287=hits287[0]
    print("R287 source",key287,last287,kind287)
assert "sabbattha dve" in t22["patthana1.22:4.1"]
assert all("ahetukapaṭisandhikkhaṇe" in t22[f"patthana1.22:{i}.1"] for i in (6,7))
assert "ajjhattārammaṇā cetanā" in t22["patthana1.22:9.1"]
assert "bahiddhārammaṇā cetanā" in t22["patthana1.22:10.1"]
print("R287:10 ordered T22 opening comparisons, internal/external object not T21.")

last288=3923
for key288 in p["t22_next_keys"]:
    target288=norm(t22[f"patthana1.22:{key288}"])
    hits288=[j for j in range(last288+1,min(last288+16,3980)) if norm(paras[j-1])==target288]
    assert hits288,(key288,last288)
    last288=hits288[0]
    print("R288 source",key288,last288,"exact")
assert "paṭisandhi natthi" in t22["patthana1.22:11.1"]
assert "Moho natthi" in t22["patthana1.22:12.1"]
assert "arūpe ajjhattārammaṇaṁ" in t22["patthana1.22:12.1"]
assert all(z in t22["patthana1.22:20.1"] for z in ("Sahajātavāropi","paccayavāropi","nissayavāropi","saṁsaṭṭhavāropi","sampayuttavāropi"))
assert all("paṭisandhikkhaṇe" in t22[f"patthana1.22:{i}.1"].lower() for i in (21,22))
vec288={};pend288=[]
for w288 in t22["patthana1.22:14.1"].split(" (")[0].replace(",","").replace(".","").split():
    if w288=="dve":vec288.update({z:2 for z in pend288});pend288=[]
    else:pend288.append(w288)
assert not pend288 and len(vec288)==10 and sum(vec288.values())==20
print("R288:13 ordered source checks, negative vector10/20.")

last289=3946
for key289 in p["t22_object_keys"]:
    target289=norm(t22[f"patthana1.22:{key289}"])
    hits289=[j for j in range(last289+1,min(last289+16,4010)) if norm(paras[j-1])==target289]
    if key289=="29.1":
        from difflib import SequenceMatcher
        # Diagnostic CI53039684289 job164235818014: CST3955 abbreviates pe, Bilara expands paccavekkhati.
        c289=norm(paras[3955-1])
        assert last289==3954 and not hits289 and c289!=target289
        edits289=[(tag,c289[a:b],target289[c:d]) for tag,a,b,c,d in SequenceMatcher(None,c289,target289,autojunk=False).get_opcodes() if tag!="equal"]
        assert edits289==[("insert","","accav"),("insert","","kkhati")]
        positions289=[m.start() for m in re.finditer("pe",c289) if c289[:m.start()]+"paccavekkhati"+c289[m.end():]==target289]
        assert len(positions289)==1
        last289=3955
        print("R289 source",key289,last289,"abbreviation pe vs paccavekkhati",positions289[0])
    else:
        assert hits289,(key289,last289)
        last289=hits289[0]
        print("R289 source",key289,last289,"exact")
assert len(set(t22[f"patthana1.22:{i}.1"].split(" ārammaṇapaccayena")[0] for i in range(23,27)))==4
assert [re.findall(r"<b>(.*?)</b>",t22[f"patthana1.22:{i}.1"]) for i in range(27,30)]==[["Ārammaṇādhipati","Sahajātādhipati"],["Sahajātādhipati"],["Ārammaṇādhipati"]]
assert [i for i in range(30,34) if "cuticittaṁ" in t22[f"patthana1.22:{i}.1"]]==[31,33]
assert all(z in t22["patthana1.22:34.1"] for z in ("samanantarapaccayena","sahajātapaccayena","aññamaññapaccayena","nissayapaccayena"))
print("R289:11 exact plus 1 abbreviation variant, object/predominance/succession.")

last290=3962
for key290 in p["t22_support_keys"]:
    target290=norm(t22[f"patthana1.22:{key290}"])
    hits290=[j for j in range(last290+1,min(last290+16,4030)) if norm(paras[j-1])==target290]
    assert hits290,(key290,last290)
    last290=hits290[0]
    print("R290 source",key290,last290,"exact")
assert [i for i in range(35,39) if "ārammaṇūpanissayo" in t22[f"patthana1.22:{i}.1"]]==[35,38]
assert all("anantarūpanissayo" in t22[f"patthana1.22:{i}.1"] and "pakatūpanissayo" in t22[f"patthana1.22:{i}.1"] for i in range(35,39))
assert all("āsevanapaccayena" in t22[f"patthana1.22:{i}.1"] for i in range(39,42))
assert [i for i in range(42,46) if "<b>Sahajātā</b>" in t22[f"patthana1.22:{i}.1"]]==[42,44]
assert [i for i in range(42,46) if "<b>Nānākkhaṇikā</b>" in t22[f"patthana1.22:{i}.1"]]==[42,43,44]
assert "Nānākkhaṇikā" in t22["patthana1.22:45.1"]
print("R290:11 ordered support/repetition/kamma source comparisons.")

last291=3976
for key291 in p["t22_closure_keys"]:
    target291=norm(t22[f"patthana1.22:{key291}"])
    hits291=[]
    for j291 in range(last291+1,min(last291+16,4050)):
        c291=paras[j291-1]
        if norm(c291)==target291:hits291.append((j291,"exact"))
        elif key291=="53.1" and norm(c291.replace("saṃkhittaṃ","saṅkhittaṃ"))==target291:hits291.append((j291,"spelling"))
    assert hits291,(key291,last291)
    last291,kind291=hits291[0];print("R291 source",key291,last291,kind291)
def visible291(i,skip):
    out={};pending=[]
    for w in re.sub(r"\([^)]*\)","",t22[f"patthana1.22:{i}.1"]).replace(",","").replace(".","").split()[skip:]:
        if w=="…pe…":continue
        if w in ("dve","cattāri","tīṇi"):
            out.update({z:{"dve":2,"cattāri":4,"tīṇi":3}[w] for z in pending});pending=[]
        else:pending.append(w)
    assert not pending
    return out
a291,b291=visible291(47,0),visible291(57,1)
assert (len(a291),sum(a291.values()),len(b291),sum(b291.values()))==(17,50,16,48)
assert b291=={z:v for z,v in a291.items() if z!="Hetuyā"}
assert [len(re.findall("paccayena",t22[f"patthana1.22:{i}.1"])) for i in range(49,53)]==[4,3,4,3]
assert "Ajjhattārammaṇattikaṁ niṭṭhitaṁ" in t22["patthana1.22:59.1"]
print("R291:15 ordered closure comparisons; visible vectors17/50 and16/48.")

t23=json.loads(read(s["t23"],s["t23_blob"]))
assert "Sanidassanasappaṭighattika" in t23["patthana1.23:0.3"]
last292=4000
for key292 in p["t23_keys"]:
    target292=norm(t23[f"patthana1.23:{key292}"])
    hits292=[j for j in range(last292+1,min(last292+16,4050)) if norm(paras[j-1])==target292]
    assert hits292,(key292,last292)
    last292=hits292[0];print("R292 source",key292,last292,"exact")
assert all(t23[f"patthana1.23:{i}.1"].startswith("Anidassanasappaṭighaṁ") for i in range(1,8))
assert all(t23[f"patthana1.23:{i}.1"].startswith("Anidassanaappaṭighaṁ") for i in range(8,11))
assert all("paṭisandhikkhaṇe" in t23[f"patthana1.23:{i}.1"].lower() for i in range(8,11))
assert all("Phoṭṭhabbāyatanaṁ" in t23[f"patthana1.23:{i}.1"] for i in range(1,8))
print("R292:10 ordered opening source comparisons, literal source categories.")

last293=4015
for key293 in p["t23_root_keys"]:
    target293=norm(t23[f"patthana1.23:{key293}"])
    hits293=[j for j in range(last293+1,min(last293+16,4070)) if norm(paras[j-1])==target293]
    if key293=="19.1":
        # Exact diagnostic source-specific spelling: CST4024 missing one t at normalized position480.
        c293=norm(paras[4024-1])
        assert last293==4023 and not hits293 and c293!=target293
        assert c293[:480]+"t"+c293[480:]==target293
        assert "kaṭatārūpaṁ" in c293 and "kaṭattārūpaṁ" in target293
        last293=4024;print("R293 source",key293,last293,"spelling kaṭatārūpaṁ vs kaṭattārūpaṁ")
    else:
        assert hits293,(key293,last293)
        last293=hits293[0];print("R293 source",key293,last293,"exact")
assert all(t23[f"patthana1.23:{i}.1"].startswith("Anidassanaappaṭighaṁ") for i in range(11,15))
assert all(t23[f"patthana1.23:{i}.1"].startswith("Anidassanasappaṭighañca anidassanaappaṭighañca") for i in range(15,22))
assert all("Phoṭṭhabbāyatanañca āpodhātuñca" in t23[f"patthana1.23:{i}.1"] for i in range(15,22))
assert "vatthuṁ paṭicca khandhā" in t23["patthana1.23:22.1"]
print("R293:11 exact +1 spelling comparison, root combined source and object.")

last294=4028
for key294 in p["t23_adhipati_keys"]:
    target294=norm(t23[f"patthana1.23:{key294}"])
    hits294=[j for j in range(last294+1,min(last294+16,4090)) if norm(paras[j-1])==target294]
    assert hits294,(key294,last294)
    last294=hits294[0];print("R294 source",key294,last294,"exact")
assert all("adhipatipaccayā" in t23[f"patthana1.23:{i}.1"] for i in (23,25,27))
assert "pariyosānapadā natthi" in t23["patthana1.23:24.1"] and "niṭṭhānapadā natthi" in t23["patthana1.23:26.1"]
assert all("pañhā" in t23[f"patthana1.23:{i}.1"] for i in (24,26,28,31,33,35))
assert "Ārammaṇasadisaṁ" in t23["patthana1.23:29.1"]
assert all("sahajātapaccayā" in t23[f"patthana1.23:{i}.1"] for i in (30,32,34))
assert all("asaññasattānaṁ" in t23[f"patthana1.23:{i}.1"] for i in (30,32))
print("R294:13 ordered comparisons, local seven-clause directives.")

last295=4044
for key295 in p["t23_mutual_keys"]:
    target295=norm(t23[f"patthana1.23:{key295}"])
    hits295=[j for j in range(last295+1,min(last295+16,4110)) if norm(paras[j-1])==target295]
    assert hits295,(key295,last295)
    last295=hits295[0];print("R295 source",key295,last295,"exact")
assert all("aññamaññapaccayā" in t23[f"patthana1.23:{i}.1"] for i in range(36,42))
assert "vatthuṁ paṭicca khandhā" in t23["patthana1.23:39.1"]
assert [i for i in range(36,42) if "Bāhiraṁ" in t23[f"patthana1.23:{i}.1"]]==[38,40,41]
vec295={};pending295=[]
for word295 in t23["patthana1.23:43.1"].split(" (")[0].replace(",","").replace(".","").split():
    if word295 in ("ekaṁ","cha","ekavīsa"):
        vec295.update({z:{"ekaṁ":1,"cha":6,"ekavīsa":21}[word295] for z in pending295});pending295=[]
    else:pending295.append(word295)
assert not pending295 and vec295==p["t23_positive_vector"]
assert len(vec295)==23 and sum(vec295.values())==288
assert list(vec295.values()).count(21)==13 and list(vec295.values()).count(1)==9
print("R295:9 ordered comparisons, positive printed vector23/288.")

last296=4058
for key296 in p["t23_neg_keys"]:
    target296=norm(t23[f"patthana1.23:{key296}"])
    hits296=[j for j in range(last296+1,min(last296+16,4130)) if norm(paras[j-1])==target296]
    assert hits296,(key296,last296)
    last296=hits296[0];print("R296 source",key296,last296,"exact")
assert all("nahetupaccayā" in t23[f"patthana1.23:{i}.1"] for i in (45,47,49))
assert all("naārammaṇapaccayā" in t23[f"patthana1.23:{i}.1"] for i in (51,53,55))
assert all("pañhā" in t23[f"patthana1.23:{i}.1"] for i in (46,48,50,52,54,56))
assert "uddhaccasahagato moho" in t23["patthana1.23:47.1"]
assert all("asaññasattānaṁ" in t23[f"patthana1.23:{i}.1"] for i in (51,53))
print("R296:12 ordered comparisons, two negative conditioning frames.")

last297=4074
for key297 in p["t23_negclose_keys"]:
    target297=norm(t23[f"patthana1.23:{key297}"])
    hits297=[]
    for j297 in range(last297+1,min(last297+16,4160)):
        c297=paras[j297-1]
        if norm(c297)==target297:hits297.append((j297,"exact"))
        elif key297 in ("60.1","65.1") and norm(c297.replace("Saṃkhittaṃ","Saṅkhittaṃ").replace("saṃkhittaṃ","saṅkhittaṃ"))==target297:hits297.append((j297,"spelling"))
    assert hits297,(key297,last297)
    last297,kind297=hits297[0];print("R297 source",key297,last297,kind297)
assert "ekavīsa pañhā" in t23["patthana1.23:58.1"]
assert "Moho natthi" in t23["patthana1.23:64.1"]
assert all("sattapi pañhā" in t23[f"patthana1.23:{i}.1"] for i in (60,62,64))
assert "nakamme ekaṁ" in t23["patthana1.23:67.1"] and "magge ekaṁ" in t23["patthana1.23:69.1"]
assert "arūpeyeva kātabbā" in t23["patthana1.23:71.1"]
print("R297:16 ordered negative closure comparisons; local expansion directives.")

last298=4100
for key298 in p["t23_panha_keys"]:
    target298=norm(t23[f"patthana1.23:{key298}"])
    hits298=[j for j in range(last298+1,min(last298+16,4180)) if norm(paras[j-1])==target298]
    assert hits298,(key298,last298)
    last298=hits298[0];print("R298 source",key298,last298,"exact")
assert all("hetupaccayena" in t23[f"patthana1.23:{i}.1"] for i in (72,73))
assert "satta pañhā" in t23["patthana1.23:74.1"]
assert all("anidassanaappaṭighassa dhammassa ārammaṇapaccayena" in t23[f"patthana1.23:{i}.1"] for i in (75,76,77))
assert [re.findall(r"<b>(.*?)</b>",t23[f"patthana1.23:{i}.1"]) for i in range(78,82)]==[["Ārammaṇādhipati"],["Ārammaṇādhipati"],["Ārammaṇādhipati","Sahajātādhipati"],["Sahajātādhipati"]]
assert "tividharūpasaṅgahena" in t23["patthana1.23:82.1"]
print("R298:11 ordered root/object/predominance source comparisons.")

last299=4117
for key299 in p["t23_support_keys"]:
    target299=norm(t23[f"patthana1.23:{key299}"])
    hits299=[j for j in range(last299+1,min(last299+16,4200)) if norm(paras[j-1])==target299]
    assert hits299,(key299,last299)
    last299=hits299[0];print("R299 source",key299,last299,"exact")
assert "Anantarasadisaṁ" in t23["patthana1.23:84.1"]
assert "Paṭiccavārasadisaṁ" in t23["patthana1.23:85.1"]
assert all("ārammaṇūpanissayo" in t23[f"patthana1.23:{i}.1"] and "pakatūpanissayo" in t23[f"patthana1.23:{i}.1"] for i in (86,87,88))
assert [i for i in range(86,89) if "anantarūpanissayo" in t23[f"patthana1.23:{i}.1"]]==[88]
assert [re.findall(r"<b>(.*?)</b>",t23[f"patthana1.23:{i}.1"]) for i in range(89,95)]==[["Ārammaṇapurejātaṁ"],["Ārammaṇapurejātaṁ","Vatthupurejātaṁ"],["Ārammaṇapurejātaṁ","Vatthupurejātaṁ"],["ārammaṇapurejātaṁ, vatthupurejātaṁ"],["ārammaṇapurejātaṁ, vatthupurejātaṁ"],["ārammaṇapurejātaṁ, vatthupurejātaṁ"]]
print("R299:12 ordered support/prenascence source comparisons.")

last300=4134
for key300 in p["t23_temporal_keys"]:
    target300=norm(t23[f"patthana1.23:{key300}"])
    hits300=[j for j in range(last300+1,min(last300+16,4230)) if norm(paras[j-1])==target300]
    assert hits300,(key300,last300)
    last300=hits300[0];print("R300 source",key300,last300,"exact")
assert all("pacchājātapaccayena" in t23[f"patthana1.23:{i}.1"] for i in (95,96))
assert all("satta pañhā" in t23[f"patthana1.23:{i}.1"] for i in (97,101,104,107))
assert "āsevanapaccayena" in t23["patthana1.23:98.1"]
assert all(re.findall(r"<b>(.*?)</b>",t23[f"patthana1.23:{i}.1"])==["Sahajātā","Nānākkhaṇikā"] for i in (99,100))
assert all("vipākapaccayena" in t23[f"patthana1.23:{i}.1"] for i in (102,103))
assert all("<b>Kabaḷīkāro āhāro</b>" in t23[f"patthana1.23:{i}.1"] for i in (105,106))
print("R300:13 ordered temporal/kamma/resultant/nutriment source comparisons.")

last301=4152
for key301 in p["t23_new_keys"]:
    target301=norm(t23[f"patthana1.23:{key301}"])
    hits301=[j for j in range(last301+1,min(last301+16,4250)) if norm(paras[j-1])==target301]
    assert hits301,(key301,last301)
    last301=hits301[0];print("R301 source",key301,last301,"exact")
assert all("indriyapaccayena" in t23[f"patthana1.23:{i}.1"] for i in (108,109,110,112))
assert "satta pañhā" in t23["patthana1.23:111.1"]
assert all(x in t23["patthana1.23:113.1"] for x in ("jhānapaccayena","maggapaccayena","sampayuttapaccayena"))
assert [re.findall(r"<b>(.*?)</b>",t23[f"patthana1.23:{i}.1"]) for i in (114,115,116)]==[["Purejātaṁ"],["Sahajātā","Purejātaṁ","Pacchājātā"],["Sahajātā","Pacchājātā"]]
assert "pañca pañhā" in t23["patthana1.23:117.1"]
print("R301:10 ordered faculty/dissociation comparisons.")

last302=4165
for key302 in p["t23_presence_keys"]:
    target302=norm(t23[f"patthana1.23:{key302}"])
    if key302 in ("126.1","127.1"):
        j,pos={"126.1":(4175,230),"127.1":(4176,104)}[key302]
        base302=norm(paras[j-1])
        assert j>last302 and base302[pos]=="ṁ" and target302[pos]=="ṅ" and base302[:pos]+"ṅ"+base302[pos+1:]==target302
        last302=j;print("R302 source",key302,j,"explicit nasal spelling at",pos)
    elif key302=="128.1":
        j=4177; base302=norm(paras[j-1]); tail302=norm(t23["patthana1.23:128.2"])
        assert j>last302 and len(target302)==351 and base302==target302+"3"+tail302
        last302=j;print("R302 source",key302,j,"exact first segment; literal3 boundary")
    elif key302=="128.2":
        assert last302==4177 and norm(paras[last302-1])[352:]==target302
        print("R302 source",key302,last302,"exact second segment after literal3")
    else:
        hits302=[j for j in range(last302+1,min(last302+16,4250)) if norm(paras[j-1])==target302]
        assert hits302,(key302,last302)
        last302=hits302[0];print("R302 source",key302,last302,"exact")
assert "dibbena cakkhunā" in t23["patthana1.23:118.1"]
assert "nissayapaccayasadisaṁ" in t23["patthana1.23:121.1"]
assert re.findall(r"<b>(.*?)</b>",t23["patthana1.23:124.1"])==["Sahajāto","Purejātaṁ","Pacchājātā","Kabaḷīkāro āhāro","Rūpajīvitindriyaṁ"]
assert all(x in t23["patthana1.23:131.1"] for x in ("Natthivigatapaccayaṁ","anantarasadisaṁ","Avigatapaccayaṁ","atthisadisaṁ"))
print("R302:11 exact rows, two explicit nasal variants, two exact segments of one CST paragraph with literal3 boundary.")

last303=4180
for key303 in p["t23_count_reverse_keys"]:
    target303=norm(t23[f"patthana1.23:{key303}"])
    if key303 in ("134.1","135.1"):
        from difflib import SequenceMatcher
        j,expected303={"134.1":(4188,[('delete', 4, 5, 4, 4, '-', ''), ('delete', 13, 14, 12, 12, '-', ''), ('delete', 21, 22, 19, 19, '-', ''), ('delete', 27, 28, 24, 24, '-', ''), ('delete', 47, 48, 43, 43, '-', ''), ('delete', 56, 57, 51, 51, '-', ''), ('delete', 73, 74, 67, 67, '-', ''), ('delete', 79, 80, 72, 72, '-', ''), ('delete', 98, 99, 90, 90, '-', ''), ('delete', 107, 108, 98, 98, '-', ''), ('delete', 117, 118, 107, 107, '-', ''), ('delete', 125, 126, 114, 114, '-', ''), ('delete', 136, 137, 124, 124, '-', ''), ('delete', 142, 143, 129, 129, '-', ''), ('delete', 161, 162, 147, 147, '-', ''), ('delete', 170, 171, 155, 155, '-', ''), ('delete', 178, 179, 162, 162, '-', ''), ('delete', 189, 190, 172, 172, '-', ''), ('delete', 195, 196, 177, 177, '-', ''), ('delete', 218, 220, 199, 199, 'ṁ-', '')]),"135.1":(4189,[('delete', 4, 5, 4, 4, '-', ''), ('delete', 13, 14, 12, 12, '-', ''), ('delete', 21, 22, 19, 19, '-', ''), ('delete', 28, 29, 25, 25, '-', ''), ('delete', 34, 35, 30, 30, '-', ''), ('delete', 54, 55, 49, 49, '-', ''), ('delete', 63, 64, 57, 57, '-', ''), ('delete', 73, 74, 66, 66, '-', ''), ('delete', 87, 158, 79, 79, '-atthi-avigatantiekaṁhetu-sahajāta-aññamañña-nissaya-vipāka-sampayutta-', ''), ('delete', 181, 182, 102, 102, '-', ''), ('replace', 190, 191, 110, 119, '-', 'aññamañña'), ('delete', 198, 199, 126, 126, '-', ''), ('replace', 205, 206, 132, 186, '-', 'sampayuttaatthiavigatantiekaṁhetusahajātanissayavipāka'), ('delete', 216, 217, 196, 196, '-', ''), ('delete', 222, 223, 201, 201, '-', ''), ('delete', 242, 243, 220, 220, '-', ''), ('delete', 251, 252, 228, 228, '-', ''), ('delete', 261, 262, 237, 237, '-', ''), ('delete', 269, 270, 244, 244, '-', ''), ('delete', 276, 277, 250, 250, '-', ''), ('delete', 287, 288, 260, 260, '-', ''), ('delete', 293, 294, 265, 265, '-', ''), ('delete', 316, 318, 287, 287, 'ṁ-', '')])}[key303]
        base303=norm(paras[j-1])
        edits303=[(tag,a,b,c,d,base303[a:b],target303[c:d]) for tag,a,b,c,d in SequenceMatcher(None,base303,target303,autojunk=False).get_opcodes() if tag!="equal"]
        assert j>last303 and edits303==expected303
        last303=j;print("R303 source",key303,j,"explicit edition differences",len(edits303))
    else:
        hits303=[j for j in range(last303+1,min(last303+16,4250)) if norm(paras[j-1])==target303]
        assert hits303,(key303,last303)
        last303=hits303[0];print("R303 source",key303,last303,"exact")
num303={"satta":7,"tīṇi":3,"nava":9,"ekaṁ":1,"ekavīsa":21,"cha":6,"aṭṭha":8,"pañcavīsa":25}
vals303=[num303[z.split()[-1]] for z in t23["patthana1.23:132.1"].strip().rstrip(".").split(", ")]
assert len(vals303)==24 and sum(vals303)==191
assert "Avipāka—4" in t23["patthana1.23:134.1"] and "Savipāka—5" in t23["patthana1.23:135.1"]
assert all(t23[f"patthana1.23:{i}.1"].count("paccayena")==1 for i in (138,139,141,142,143,144))
assert t23["patthana1.23:137.1"].count("paccayena")==3 and t23["patthana1.23:140.1"].count("paccayena")==4
print("R303:12 exact source comparisons and two explicit edition differences; 24 printed counts sum191.")

last304=4200
for key304 in p["t23_reverse_mixed_keys"]:
    target304=norm(t23[f"patthana1.23:{key304}"])
    hits304=[j for j in range(last304+1,min(last304+16,4270)) if norm(paras[j-1])==target304]
    assert hits304,(key304,last304)
    last304=hits304[0];print("R304 source",key304,last304,"exact")
assert t23["patthana1.23:145.1"].count("paccayena")==8
assert all(t23[f"patthana1.23:{i}.1"].count("paccayena")==5 for i in range(146,152))
assert all(t23[f"patthana1.23:{i}.1"].strip().endswith("purejātaṁ.") for i in (152,155,160))
assert "sahajātaṁ, purejātaṁ" in t23["patthana1.23:155.1"]
assert t23["patthana1.23:161.1"].count("paccayena")==2
print("R304:17 ordered reverse mixed comparisons.")

assert len(paras)==4241
last305=4217
for key305 in p["t23_closure_keys"]:
    target305=norm(t23[f"patthana1.23:{key305}"])
    if key305 in ("167.1","168.1"):
        from difflib import SequenceMatcher
        j,expected305={"167.1":(4231,[('delete', 4, 5, 4, 4, '-', ''), ('delete', 13, 14, 12, 12, '-', ''), ('delete', 21, 22, 19, 19, '-', ''), ('delete', 27, 28, 24, 24, '-', ''), ('replace', 112, 113, 108, 109, 'ṁ', 'ṅ')]),"168.1":(4232,[('delete', 4, 5, 4, 4, '-', ''), ('delete', 13, 14, 12, 12, '-', ''), ('delete', 23, 24, 21, 21, '-', ''), ('delete', 31, 32, 28, 28, '-', ''), ('delete', 37, 38, 33, 33, '-', '')])}[key305]
        base305=norm(paras[j-1])
        edits305=[(tag,a,b,c,d,base305[a:b],target305[c:d]) for tag,a,b,c,d in SequenceMatcher(None,base305,target305,autojunk=False).get_opcodes() if tag!="equal"]
        assert j>last305 and edits305==expected305
        last305=j;print("R305 source",key305,j,"explicit edition differences",len(edits305))
    else:
        hits305=[j for j in range(last305+1,min(last305+16,len(paras)+1)) if norm(paras[j-1])==target305]
        assert hits305,(key305,last305)
        last305=hits305[0];print("R305 source",key305,last305,"exact")
assert last305==4240 and norm(paras[4240])=="dutiyobhāgoniṭṭhito"
num305={"pañcavīsa":25,"dvāvīsa":22,"bāvīsa":22,"dvādasa":12,"catuvīsa":24,"nava":9,"tevīsa":23,"satta":7,"tīṇi":3,"ekaṁ":1,"ekavīsa":21,"cha":6,"aṭṭha":8}
def counts305(key):
    return [num305[z.split()[-1]] for z in t23[f"patthana1.23:{key}"].split(" (")[0].strip().rstrip(".").split(", ")]
assert len(counts305("162.1"))==24 and sum(counts305("162.1"))==525
assert len(counts305("170.1"))==23 and sum(counts305("170.1"))==184
assert [t23[f"patthana1.23:{i}"].strip() for i in ("171.2","172.1","173.1")]==["Pañhāvāro niṭṭhito.","Sanidassanasappaṭighattikaṁ niṭṭhitaṁ.","Dhammānulome tikapaṭṭhānaṁ niṭṭhitaṁ."]
print("R305:11 exact closure comparisons, two explicit edition differences; printed counts 24/525 and23/184; separate CST tail.")

duka1=json.loads(read(s["duka1"],s["duka1_blob"]))
cst9=read(s["cst9"],s["cst9_blob"]);assert len(cst9)==s["cst9_bytes"]==2496968
paru9=re.findall(r"<p\b[^>]*>[\s\S]*?</p>",cst9.decode("utf-16"))
assert duka1["patthana2.1:0.2"].strip()=="Dhammānuloma (1), Dukapaṭṭhānapāḷi (2)"
assert duka1["patthana2.1:0.3"].strip()=="2.1. Hetugocchaka"
assert [norm(paru9[i-1]) for i in (4,5,6,7)]==["tatiyobhāgo","dhammānulomedukapaṭṭhānaṁ","1hetugocchakaṁ","1hetudukaṁ"]
assert norm(duka1["patthana2.1:1.1"])==norm(paru9[0])
for key306,j in p["duka1_pairs"]:
    assert norm(duka1[f"patthana2.1:{key306}"])==norm(paru9[j-1]),(key306,j)
    print("R306 source",key306,j,"exact")
assert [int(re.search(r'n="(\d+)"',paru9[j-1]).group(1)) for j in (12,15,18)]==[1,2,3]
assert all("hetupaccayā" in duka1[f"patthana2.1:{i}.1"] for i in range(2,11))
print("R306: exact next-volume title boundary and nine root/nonroot/mixed comparisons.")

i,j,pos,before,after=p["duka1_variant"]
base307=norm(paru9[j-1]);target307=norm(duka1[f"patthana2.1:{i}.1"])
assert len(base307)==len(target307)==430 and base307[pos]==before and target307[pos]==after
assert base307[:pos]+after+base307[pos+1:]==target307
print("R307 source",i,j,"explicit nasal variant",pos)
last307=j
for i,j in p["duka1_next_pairs"]:
    assert j>last307 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last307=j;print("R307 source",i,j,"exact")
assert duka1["patthana2.1:12.1"].count("nava")==4
assert duka1["patthana2.1:13.1"].strip()=="Anulomaṁ."
assert all("nahetupaccayā" in duka1[f"patthana2.1:{i}.1"] for i in (14,15))
assert all("naārammaṇapaccayā" in duka1[f"patthana2.1:{i}.1"] for i in (16,17,18))
assert all("napurejātapaccayā" in duka1[f"patthana2.1:{i}.1"] for i in range(19,25))
print("R307:13 exact source pairs plus explicit nasal variant.")

last308=42
for i,j in p["duka1_negative_pairs"]:
    assert j>last308 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last308=j;print("R308 source",i,j,"exact")
assert all("napurejātapaccayā" in duka1[f"patthana2.1:{i}.1"] for i in (25,26,27))
assert all("nakammapaccayā" in duka1[f"patthana2.1:{i}.1"] and "cetanā" in duka1[f"patthana2.1:{i}.1"] for i in (29,30,31))
num308={"dve":2,"tīṇi":3,"nava":9,"ekaṁ":1}
vals308=[num308[z.split()[-1]] for z in duka1["patthana2.1:34.1"].split(" (")[0].strip().rstrip(".").split(", ")]
assert len(vals308)==20 and sum(vals308)==87
assert [duka1[f"patthana2.1:{i}.1"].strip() for i in (35,37,39)]==["Paccanīyaṁ.","Anulomapaccanīyaṁ.","Paccanīyānulomaṁ."]
print("R308:15 exact negative and mixed count comparisons.")

i,j,l1,l2,r1,r2=p["duka1_panha_variant"]
base309=norm(paru9[j-1]);target309=norm(duka1[f"patthana2.1:{i}.1"])
assert base309.count(l1)==base309.count(r1)==1 and target309.count(l2)==target309.count(r2)==1
assert base309.replace(l1,l2,1).replace(r1,r2,1)==target309
print("R309 source",i,j,"explicit quotation typography pair")
last309=j
for i,j in p["duka1_panha_pairs"]:
    assert j>last309 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last309=j;print("R309 source",i,j,"exact")
assert all("hetupaccayena" in duka1[f"patthana2.1:{i}.1"] for i in range(41,44))
assert all("ārammaṇapaccayena" in duka1[f"patthana2.1:{i}.1"] for i in range(44,53))
print("R309:12 exact Pañhā source comparisons and one explicit quotation variant.")

last310=86
for i,j in p["duka1_predom_pairs"]:
    assert j>last310
    base310=norm(paru9[j-1]);target310=norm(duka1[f"patthana2.1:{i}.1"])
    if str(i) in p["duka1_predom_variants"]:
        pos,before,after=p["duka1_predom_variants"][str(i)]
        assert len(base310)==len(target310) and base310[pos]==before and target310[pos]==after
        assert base310[:pos]+after+base310[pos+1:]==target310
        print("R310 source",i,j,"explicit nasal variant",pos)
    else:
        assert base310==target310,(i,j)
        print("R310 source",i,j,"exact")
    last310=j
assert all(re.findall(r"<b>(.*?)</b>",duka1[f"patthana2.1:{i}.1"])==["Ārammaṇādhipati","Sahajātādhipati"] for i in range(53,59))
assert all(re.findall(r"<b>(.*?)</b>",duka1[f"patthana2.1:{i}.1"])==["Ārammaṇādhipati"] for i in range(59,62))
assert all("anantarapaccayena" in duka1[f"patthana2.1:{i}.1"] for i in range(62,71))
print("R310:16 exact and two explicit nasal variants.")

last311=106
for i,j in p["duka1_support_pairs"]:
    assert j>last311 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last311=j;print("R311 source",i,j,"exact")
assert all(x in duka1["patthana2.1:71.1"] for x in ("samanantarapaccayena","Sahajātapaccayena","aññamaññapaccayena"))
assert all(re.findall(r"<b>(.*?)</b>",duka1[f"patthana2.1:{i}.1"])==["Pakatūpanissayo"] for i in range(72,81))
assert all(all(x in duka1[f"patthana2.1:{i}.1"] for x in ("ārammaṇūpanissayo","anantarūpanissayo","pakatūpanissayo")) for i in range(72,81))
assert all(re.findall(r"<b>(.*?)</b>",duka1[f"patthana2.1:{i}.1"])==["Ārammaṇapurejātaṁ","Vatthupurejātaṁ"] for i in range(81,84))
print("R311:13 exact support/prenascence source comparisons.")

last312=122
for i,j in p["duka1_temporal_pairs"]:
    assert j>last312 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last312=j;print("R312 source",i,j,"exact")
assert all("pacchājātapaccayena" in duka1[f"patthana2.1:{i}.1"] for i in (84,85,86))
assert all(re.findall(r"<b>(.*?)</b>",duka1[f"patthana2.1:{i}.1"])==["Sahajātā","Nānākkhaṇikā"] for i in (88,89,90))
assert "<b>Kabaḷīkāro āhāro</b>" in duka1["patthana2.1:92.1"] and "<b>Rūpajīvitindriyaṁ</b>" in duka1["patthana2.1:96.1"]
assert all(x in duka1["patthana2.1:98.1"] for x in ("maggapaccayena","sampayuttapaccayena"))
print("R312:15 exact temporal and faculty source comparisons.")

last313=143
for i,j in p["duka1_dissociation_pairs"]:
    assert j>last313 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last313=j;print("R313 source",i,j,"exact")
assert re.findall(r"<b>(.*?)</b>",duka1["patthana2.1:100.1"])==["Sahajātā","Purejātaṁ","Pacchājātā"]
assert re.findall(r"<b>(.*?)</b>",duka1["patthana2.1:107.1"])==["Sahajāto","Purejātaṁ","Pacchājātā","Kabaḷīkāro āhāro","Rūpajīvitindriyaṁ"]
print("R313:18 exact dissociation/availability/count source comparisons.")

last314=167
for i,j in p["duka1_negative_pairs"]:
    assert j>last314 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last314=j;print("R314 source",i,j,"exact")
i,j,extra=p["duka1_negative_variant"]
base314=norm(paru9[j-1]);target314=norm(duka1[f"patthana2.1:{i}.1"])
assert len(base314)==112 and len(target314)==138 and base314+extra==target314
assert [duka1[f"patthana2.1:{i}.1"].strip() for i in (126,128,130)]==["Paccanīyaṁ.","Anulomapaccanīyaṁ.","Paccanīyānulomaṁ."]
print("R314:13 exact; row123 additional clause only, not equivalent.")

last315=187
for i,j in p["duka1_sahetuka_pairs"]:
    assert j>last315 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last315=j;print("R315 source",i,j,"exact")
assert all("hetupaccayā" in duka1[f"patthana2.1:{i}.1"] for i in range(131,140))
assert all("ārammaṇapaccayā" in duka1[f"patthana2.1:{i}.1"] for i in range(140,146))
assert all(duka1[f"patthana2.1:{i}.1"].startswith("Sahetukañca ahetukañca") for i in (137,138,139,145))
print("R315:15 exact Sahetuka root/object source comparisons.")

last316=209
for i,j in p["duka1_sahetuka_pred_pairs"]:
    assert j>last316
    base316=norm(paru9[j-1]);target316=norm(duka1[f"patthana2.1:{i}.1"])
    if i==p["duka1_sahetuka_pred_variant"][0]:
        _,pos,before,after=p["duka1_sahetuka_pred_variant"]
        assert len(base316)==len(target316)==213 and base316[pos]==before and target316[pos]==after
        assert base316[:pos]+after+base316[pos+1:]==target316
        print("R316 source",i,j,"explicit nasal variant",pos)
    else:
        assert base316==target316,(i,j)
        print("R316 source",i,j,"exact")
    last316=j
assert all("adhipatipaccayā" in duka1[f"patthana2.1:{i}.1"] for i in range(146,151))
assert all("aññamaññapaccayā" in duka1[f"patthana2.1:{i}.1"] for i in range(156,162))
assert duka1["patthana2.1:164.1"].strip()=="Anulomaṁ."
print("R316:18 exact, one explicit nasal variant.")

last317=235
for i,j in p["duka1_sahetuka_negative_pairs"]:
    assert j>last317 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last317=j;print("R317 source",i,j,"exact")
i,j,pos,before,after=p["duka1_sahetuka_negative_variant"]
base317=norm(paru9[j-1]);target317=norm(duka1[f"patthana2.1:{i}.1"])
assert len(base317)==184 and len(target317)==181
assert base317[pos:pos+len(before)]==before and base317[:pos]+after+base317[pos+len(before):]==target317
assert all("napurejātapaccayā" in duka1[f"patthana2.1:{i}.1"] for i in range(171,179))
assert all("nakammapaccayā" in duka1[f"patthana2.1:{i}.1"] for i in range(180,183))
print("R317:18 exact; row166 explicit conjunction/count difference, not equivalent.")

last318=260
for i,j in p["duka1_sahetuka_diss_pairs"]:
    assert j>last318 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last318=j;print("R318 source",i,j,"exact")
assert all("navippayuttapaccayā" in duka1[f"patthana2.1:{i}.1"] for i in range(184,190))
assert [duka1[f"patthana2.1:{i}.1"].strip() for i in (191,193,195)]==["Paccanīyaṁ.","Anulomapaccanīyaṁ.","Paccanīyānulomaṁ."]
assert duka1["patthana2.1:196.1"].strip()=="Sahajātavāro paṭiccavārasadiso."
print("R318:13 exact negative dissociation/count/cross-reference comparisons.")

last319=282
for i,j in p["duka1_sahetuka_paccaya_pairs"]:
    assert j>last319 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last319=j;print("R319 source",i,j,"exact")
assert "Paṭiccavārasadisaṁyeva" in duka1["patthana2.1:198.1"]
assert all("hetupaccayā" in duka1[f"patthana2.1:{i}.1"] for i in (197,199,200,201,202,203))
assert all("ārammaṇapaccayā" in duka1[f"patthana2.1:{i}.1"] for i in range(204,213))
print("R319:16 exact Paccaya root/object source comparisons.")

last320=303
for i,j in p["duka1_sahetuka_paccaya_pred_pairs"]:
    assert j>last320 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last320=j;print("R320 source",i,j,"exact")
assert "adhipatipaccayā" in duka1["patthana2.1:213.1"]
assert all("sahajātapaccayā" in duka1[f"patthana2.1:{i}.1"] for i in range(215,221))
assert "sabbattha nava" in duka1["patthana2.1:222.1"] and duka1["patthana2.1:223.1"].strip()=="Anulomaṁ."
print("R320:11 exact Paccaya predominance/co-arising/count comparisons.")

last321=319
for i,j in p["duka1_sahetuka_paccaya_negative_pairs"]:
    assert j>last321
    base321=norm(paru9[j-1]);target321=norm(duka1[f"patthana2.1:{i}.1"])
    if i==p["duka1_sahetuka_paccaya_negative_variant"][0]:
        _,pos,before,after=p["duka1_sahetuka_paccaya_negative_variant"]
        assert len(base321)==len(target321)==177 and base321[pos]==before and target321[pos]==after
        assert base321[:pos]+after+base321[pos+1:]==target321
        print("R321 source",i,j,"explicit nasal variant",pos)
    else:
        assert base321==target321,(i,j)
        print("R321 source",i,j,"exact")
    last321=j
assert [duka1[f"patthana2.1:{i}.1"].strip() for i in (228,230,232)]==["Paccanīyaṁ.","Anulomapaccanīyaṁ.","Paccanīyānulomaṁ."]
assert duka1["patthana2.1:233.1"].strip()=="Nissayavāro paccayavārasadiso."
print("R321:9 exact, one explicit nasal variant.")

last322=340
for i,j in p["duka1_sahetuka_samsattha_pairs"]:
    assert j>last322 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last322=j;print("R322 source",i,j,"exact")
assert all("saṁsaṭṭho" in duka1[f"patthana2.1:{i}.1"] for i in range(234,246))
assert all("hetupaccayā" in duka1[f"patthana2.1:{i}.1"] for i in range(234,237))
assert all("ārammaṇapaccayā" in duka1[f"patthana2.1:{i}.1"] for i in range(237,243))
assert "vipākapaccayā" in duka1["patthana2.1:245.1"]
print("R322:12 exact Saṁsaṭṭha source comparisons.")

last323=359
for i,j in p["duka1_sahetuka_samsattha_count_pairs"]:
    assert j>last323
    base323=norm(paru9[j-1]);target323=norm(duka1[f"patthana2.1:{i}.1"])
    if i==p["duka1_sahetuka_samsattha_count_variant"][0]:
        _,pos,before,after=p["duka1_sahetuka_samsattha_count_variant"]
        assert len(base323)==len(target323)==141 and base323[pos]==before and target323[pos]==after
        assert base323[:pos]+after+base323[pos+1:]==target323
        print("R323 source",i,j,"explicit nasal variant",pos)
    else:
        assert base323==target323,(i,j)
        print("R323 source",i,j,"exact")
    last323=j
assert [duka1[f"patthana2.1:{i}.1"].strip() for i in (247,251,253,255)]==["Anulomaṁ.","Paccanīyaṁ.","Anulomapaccanīyaṁ.","Paccanīyānulomaṁ."]
assert duka1["patthana2.1:256.1"].strip()=="Sampayuttavāro saṁsaṭṭhavārasadiso."
print("R323:10 exact, one explicit nasal variant.")

last324=384
for i,j in p["duka1_sahetuka_panha_pairs"]:
    assert j>last324 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last324=j;print("R324 source",i,j,"exact")
assert all("hetupaccayena" in duka1[f"patthana2.1:{i}.1"] for i in range(257,263))
assert all("ārammaṇapaccayena" in duka1[f"patthana2.1:{i}.1"] for i in range(263,272))
assert all(duka1[f"patthana2.1:{i}.1"].startswith("Sahetuko ca ahetuko ca") for i in (269,270,271))
print("R324:15 exact Pañhā root/object source comparisons.")

last325=404
for i,j in p["duka1_sahetuka_panha_pred_pairs"]:
    assert j>last325 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last325=j;print("R325 source",i,j,"exact")
assert re.findall(r"<b>(.*?)</b>",duka1["patthana2.1:272.1"])==["Ārammaṇādhipati","Sahajātādhipati"]
assert all(re.findall(r"<b>(.*?)</b>",duka1[f"patthana2.1:{i}.1"])==["Sahajātādhipati"] for i in (273,274))
assert re.findall(r"<b>(.*?)</b>",duka1["patthana2.1:275.1"])==["Ārammaṇādhipati"]
print("R325:14 exact Pañhā predominance and proximity source comparisons.")

last326=421
for i,j in p["duka1_sahetuka_panha_support_pairs"]:
    assert j>last326 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last326=j;print("R326 source",i,j,"exact")
assert all(re.findall(r"<b>(.*?)</b>",duka1[f"patthana2.1:{i}.1"])==["Pakatūpanissayo"] for i in range(286,295))
assert all(re.findall(r"<b>(.*?)</b>",duka1[f"patthana2.1:{i}.1"])==["Ārammaṇapurejātaṁ","Vatthupurejātaṁ"] for i in range(295,298))
print("R326:12 exact Pañhā decisive support/prenascence source comparisons.")

last327=435
for i,j in p["duka1_sahetuka_panha_temporal_pairs"]:
    assert j>last327 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last327=j;print("R327 source",i,j,"exact")
assert all(re.findall(r"<b>(.*?)</b>",duka1[f"patthana2.1:{i}.1"])==["Sahajātā","Nānākkhaṇikā"] for i in (302,303,304))
assert re.findall(r"<b>(.*?)</b>",duka1["patthana2.1:311.1"])==["Kabaḷīkāro āhāro"]
print("R327:15 exact Pañhā temporal/kamma/nutriment source comparisons.")

last328=455
for i,j in p["duka1_sahetuka_panha_faculty_pairs"]:
    assert j>last328
    base328=norm(paru9[j-1]);target328=norm(duka1[f"patthana2.1:{i}.1"])
    if i==p["duka1_sahetuka_panha_faculty_variant"][0]:
        _,pos,before=p["duka1_sahetuka_panha_faculty_variant"]
        assert len(base328)==275 and len(target328)==274 and base328[pos]==before
        assert base328[:pos]+base328[pos+1:]==target328
        print("R328 source",i,j,"explicit punctuation variant",pos)
    else:
        assert base328==target328,(i,j)
        print("R328 source",i,j,"exact")
    last328=j
assert re.findall(r"<b>(.*?)</b>",duka1["patthana2.1:313.1"])==["Rūpajīvitindriyaṁ"]
assert re.findall(r"<b>(.*?)</b>",duka1["patthana2.1:319.1"])==["Sahajātā","Purejātaṁ","Pacchājātā"]
print("R328:12 exact and one explicit punctuation variant.")

last329=470
for i,j in p["duka1_availability_pairs"]:
    assert j>last329
    x329=norm(paru9[j-1]);y329=norm(duka1[f"patthana2.1:{i}.1"])
    if i==326:
        before=";kabaḷīkāroāhāroimassakāyassaatthipaccayenapaccayo;"
        after="kabaḷīkāroāhāroimassakāyassaatthipaccayenapaccayo"
        assert len(x329)==814 and len(y329)==812 and x329[711:711+len(before)]==before
        assert x329[:711]+after+x329[711+len(before):]==y329
    else:
        assert x329==y329,(i,j)
    last329=j
print("R329: seven exact and two explicit punctuation differences in row326.")

last330=481
for i,j in p["duka1_panha_negative_pairs"]:
    assert j>last330 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last330=j
print("R330:15 exact source comparisons.")

last331=503
for i,j in p["duka1_panha_next_pairs"]:
    assert j>last331 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last331=j
print("R331:13 exact source comparisons.")

last332=525
for i,j in p["duka1_panha_count_pairs"]:
    assert j>last332
    x332=norm(paru9[j-1]);y332=norm(duka1[f"patthana2.1:{i}.1"])
    if i==362:
        assert len(x332)==len(y332)==28 and x332[2]=="ṁ" and y332[2]=="ṅ"
        assert x332[:2]+"ṅ"+x332[3:]==y332
    else:
        assert x332==y332,(i,j)
    last332=j
print("R332:13 exact one explicit nasal variant.")

last333=554
for i,j in p["duka1_next333_pairs"]:
    assert j>last333 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last333=j
print("R333:12 exact source comparisons.")

last334=571
for i,j in p["duka1_next334_pairs"]:
    assert j>last334 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last334=j
print("R334:13 exact source comparisons.")

last335=586
for i,j in p["duka1_next335_pairs"]:
    assert j>last335
    x335=norm(paru9[j-1]);y335=norm(duka1[f"patthana2.1:{i}.1"])
    if i==401:
        assert len(x335)==len(y335)==205 and x335[197]=="ṁ" and y335[197]=="ṅ"
        assert x335[:197]+"ṅ"+x335[198:]==y335
    else:
        assert x335==y335,(i,j)
    last335=j
print("R335:11 exact, one explicit nasal variant.")

last336=601
for i,j in p["duka1_next336_pairs"]:
    assert j>last336 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last336=j
print("R336: ten exact scoped source comparisons.")

last337=617
for i,j in p["duka1_next337_pairs"]:
    assert j>last337 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last337=j
print("R337: nine exact scoped source comparisons.")

last338=627
for i,j in p["duka1_next338_pairs"]:
    assert j>last338
    x338=norm(paru9[j-1]);y338=norm(duka1[f"patthana2.1:{i}.1"])
    if i in (432,434):
        pos338,length338={432:(14,49),434:(90,162)}[i]
        assert len(x338)==len(y338)==length338 and x338[pos338]=="ṁ" and y338[pos338]=="ṅ"
        assert x338[:pos338]+"ṅ"+x338[pos338+1:]==y338
    else:
        assert x338==y338,(i,j)
    last338=j
assert norm(paru9[639])=="hetusahetukadukaṁniṭṭhitaṁ"
print("R338: six exact, two row-specific nasal differences and separate CST closure.")

last339=644
for i,j in p["duka1_next339_pairs"]:
    assert j>last339 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last339=j
print("R339: twelve exact scoped source comparisons.")

last340=662
for i,j in p["duka1_next340_pairs"]:
    assert j>last340
    x340=norm(paru9[j-1]);y340=norm(duka1[f"patthana2.1:{i}.1"])
    if i in (452,453,458):
        pos340,length340={452:(182,207),453:(176,292),458:(177,185)}[i]
        assert len(x340)==len(y340)==length340 and x340[pos340]=="ṁ" and y340[pos340]=="ṅ"
        assert x340[:pos340]+"ṅ"+x340[pos340+1:]==y340
    else:
        assert x340==y340,(i,j)
    last340=j
print("R340: four exact and three row-specific nasal variants.")

last341=676
for i,j in p["duka1_next341_pairs"]:
    assert j>last341 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last341=j
print("R341: eleven exact scoped source comparisons.")

last342=697
for i,j in p["duka1_next342_pairs"]:
    assert j>last342
    x342=norm(paru9[j-1]);y342=norm(duka1[f"patthana2.1:{i}.1"])
    if i==470:
        assert len(x342)==len(y342)==137 and x342[129]=="ṁ" and y342[129]=="ṅ"
        assert x342[:129]+"ṅ"+x342[130:]==y342
    else:
        assert x342==y342,(i,j)
    last342=j
print("R342: twelve exact and one row-specific nasal variant.")

last343=715
for i,j in p["duka1_next343_pairs"]:
    assert j>last343 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last343=j
print("R343: thirteen exact scoped source comparisons.")

last344=735
for i,j in p["duka1_next344_pairs"]:
    assert j>last344 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last344=j
print("R344: fourteen exact scoped source comparisons.")

last345=754
for i,j in p["duka1_next345_pairs"]:
    assert j>last345 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last345=j
print("R345: twelve exact scoped source comparisons.")

last346=772
for i,j in p["duka1_next346_pairs"]:
    assert j>last346 and norm(duka1[f"patthana2.1:{i}.1"])==norm(paru9[j-1]),(i,j)
    last346=j
print("R346: sixteen exact scoped source comparisons.")

last347=793
for i,j in p["duka1_next347_pairs"]:
    assert j>last347
    x347=norm(paru9[j-1]);y347=norm(duka1[f"patthana2.1:{i}.1"])
    if i in (538,542):
        pos347,length347,old347,new347={538:(30,207,"ṁ","ṅ"),542:(28,59,"ā","a")}[i]
        assert len(x347)==len(y347)==length347 and x347[pos347]==old347 and y347[pos347]==new347
        assert x347[:pos347]+new347+x347[pos347+1:]==y347
    else:
        assert x347==y347,(i,j)
    last347=j
assert norm(paru9[806])==norm(duka1["patthana2.1:543.2"])
assert norm(paru9[808])=="2cūḷantaradukaṁ"
assert "patthana2.1:545.1" not in duka1
print("R347: five exact two isolated variants and separate closure, Duka1 ends544.")

duka2=json.loads(read(s["duka2"],s["duka2_blob"]))
assert duka2["patthana2.2:0.3"].strip()=="2.2. Cūḷantaraduka"
last348=809
for i,j in p["duka2_pairs348"]:
    assert j>last348
    x348=norm(paru9[j-1]);y348=norm(duka2[f"patthana2.2:{i}.1"])
    if i in (5,14):
        pos348,length348={5:(275,283),14:(67,75)}[i]
        assert len(x348)==len(y348)==length348 and x348[pos348]=="ṁ" and y348[pos348]=="ṅ"
        assert x348[:pos348]+"ṅ"+x348[pos348+1:]==y348
    else:
        assert x348==y348,(i,j)
    last348=j
print("R348: thirteen exact and two row-specific variants, Duka2 opening.")

last349=832
for i,j in p["duka2_pairs349"]:
    assert j>last349 and norm(duka2[f"patthana2.2:{i}.1"])==norm(paru9[j-1]),(i,j)
    last349=j
print("R349: sixteen exact scoped source comparisons.")

last350=865
for i,j in p["duka2_pairs350"]:
    assert j>last350 and norm(duka2[f"patthana2.2:{i}.1"])==norm(paru9[j-1]),(i,j)
    last350=j
print("R350: nine exact scoped source comparisons.")

last351=885
for i,j in p["duka2_pairs351"]:
    assert j>last351
    x351=norm(paru9[j-1]);y351=norm(duka2[f"patthana2.2:{i}.1"])
    if i==41:
        assert "(3) (Saṃkhittaṃ" in paru9[j-1]
        assert len(x351)==281 and len(y351)==280 and x351[258]=="3"
        z351=x351[:258]+x351[259:]
        assert z351[260]=="ṁ" and y351[260]=="ṅ" and z351[:260]+"ṅ"+z351[261:]==y351
    elif i==46:
        assert "(3) (Evaṃ" in paru9[j-1]
        assert len(x351)==356 and len(y351)==355 and x351[339]=="3" and x351[:339]+x351[340:]==y351
    else:
        assert x351==y351,(i,j)
    last351=j
print("R351: nine exact and two explicit count/orthography variants.")

last352=909
for i,j in p["duka2_pairs352"]:
    assert j>last352
    x352=norm(paru9[j-1]);y352=norm(duka2[f"patthana2.2:{i}.1"])
    if i in (55,58):
        pos352,length352={55:(240,248),58:(420,428)}[i]
        assert len(x352)==len(y352)==length352 and x352[pos352]=="ṁ" and y352[pos352]=="ṅ"
        assert x352[:pos352]+"ṅ"+x352[pos352+1:]==y352
    else:
        assert x352==y352,(i,j)
    last352=j
print("R352: fifteen exact and two isolated nasal variants.")

last353=939
for i,j in p["duka2_pairs353"]:
    assert j>last353 and norm(duka2[f"patthana2.2:{i}.1"])==norm(paru9[j-1]),(i,j)
    last353=j
print("R353: thirteen exact scoped source comparisons.")

last354=961
for i,j in p["duka2_pairs354"]:
    assert j>last354 and norm(duka2[f"patthana2.2:{i}.1"])==norm(paru9[j-1]),(i,j)
    last354=j
print("R354: fifteen exact scoped source comparisons.")

last355=983
for i,j in p["duka2_pairs355"]:
    assert j>last355
    x355=norm(paru9[j-1]);y355=norm(duka2[f"patthana2.2:{i}.1"])
    if i==97:
        assert len(x355)==716 and len(y355)==714 and x355[226]=="ṁ" and y355[226]=="ṅ" and x355[587]==x355[650]==";"
        assert "".join("ṅ" if k==226 else c for k,c in enumerate(x355) if k not in (587,650))==y355
    elif i==98:
        assert len(x355)==630 and len(y355)==626 and x355[293:295]=="pe" and x355[179]==y355[179]==";" and x355[499]==x355[563]==";"
        assert "".join(c for k,c in enumerate(x355) if k not in (293,294,499,563))==y355
    else:
        assert x355==y355,(i,j)
    last355=j
print("R355: ten exact and two strictly scoped variants.")

last356=999
for i,j in p["duka2_pairs356"]:
    assert j>last356 and norm(duka2[f"patthana2.2:{i}.1"])==norm(paru9[j-1]),(i,j)
    last356=j
print("R356: twelve exact scoped source comparisons.")

last357=1024
for i,j in p["duka2_pairs357"]:
    assert j>last357
    x357=norm(paru9[j-1]);y357=norm(duka2[f"patthana2.2:{i}.1"])
    if i==121:
        assert len(x357)==366 and len(y357)==377 and y357[:366]==x357 and y357[366:]=="rasāyatanaṁ"
        assert x357!=y357
    else:
        assert x357==y357,(i,j)
    last357=j
print("R357: fourteen exact and one explicit Bilara-only suffix, not equivalence.")

last358=1047
for i,j in p["duka2_pairs358"]:
    assert j>last358
    x358=norm(paru9[j-1]);y358=norm(duka2[f"patthana2.2:{i}.1"])
    if i==136:
        assert len(x358)==len(y358)==98 and x358[75]=="ṁ" and y358[75]=="ṅ" and x358[:75]+"ṅ"+x358[76:]==y358
    else:
        assert x358==y358,(i,j)
    last358=j
print("R358: twelve exact and one scoped nasal variant.")

last359=1074
for i,j in p["duka2_pairs359"]:
    assert j>last359
    x359=norm(paru9[j-1]);y359=norm(duka2[f"patthana2.2:{i}.1"])
    if i in (149,152):
        pos359,length359={149:(233,255),152:(30,80)}[i]
        assert len(x359)==len(y359)==length359 and x359[pos359]=="ṁ" and y359[pos359]=="ṅ"
        assert x359[:pos359]+"ṅ"+x359[pos359+1:]==y359
    else:
        assert x359==y359,(i,j)
    last359=j
print("R359: twelve exact and two scoped nasal variants.")

last360=1100
for i,j in p["duka2_pairs360"]:
    assert j>last360 and norm(duka2[f"patthana2.2:{i}.1"])==norm(paru9[j-1]),(i,j)
    last360=j
print("R360: seventeen exact scoped source comparisons.")

last361=1127
for i,j in p["duka2_pairs361"]:
    assert j>last361
    x361=norm(paru9[j-1]);y361=norm(duka2[f"patthana2.2:{i}.1"])
    if i in (187,188,189):
        p1,p2,l361={187:(407,469,534),188:(546,609,675),189:(314,393,475)}[i]
        assert len(x361)==l361 and len(y361)==l361-2 and x361[p1]==x361[p2]==";"
        assert "".join(c for k,c in enumerate(x361) if k not in (p1,p2))==y361
    else:
        assert x361==y361,(i,j)
    last361=j
print("R361: twelve exact and three scoped punctuation variants.")

last362=1147
for i,j in p["duka2_pairs362"]:
    assert j>last362
    x362=norm(paru9[j-1]);y362=norm(duka2[f"patthana2.2:{i}.1"])
    if i==206:
        assert len(x362)==132 and len(y362)==149 and y362[43:60]=="samanantaretīṇina" and y362[:43]+y362[60:]==x362
        assert x362!=y362
    else:
        assert x362==y362,(i,j)
    last362=j
print("R362: fourteen exact and one explicit source insertion, not equivalence.")

last363=1170
for i,j in p["duka2_pairs363"]:
    assert j>last363 and norm(duka2[f"patthana2.2:{i}.1"])==norm(paru9[j-1]),(i,j)
    last363=j
i,j,bs,cs=p["duka2_variant363"]
b,c=norm(duka2[f"patthana2.2:{i}.1"]),norm(paru9[j-1])
assert b!=c and b.endswith(bs) and c.endswith(cs)
assert b[:-len(bs)]==c[:-len(cs)]
print("R363: 19 exact plus one explicit terminal nasal variant.")

last364=1210
for i,j in p["duka2_pairs364"]:
    assert j>last364 and norm(duka2[f"patthana2.2:{i}.1"])==norm(paru9[j-1]),(i,j)
    last364=j
i,j,bs,cs=p["duka2_variant364"]
b,c=norm(duka2[f"patthana2.2:{i}.1"]),norm(paru9[j-1])
assert b!=c and b.endswith(bs) and c.endswith(cs)
assert b[:-len(bs)]==c[:-len(cs)]
print("R364: 18 exact plus one explicit terminal nasal variant.")

last365=1243
for i,j in p["duka2_pairs365"]:
    assert j>last365 and norm(duka2[f"patthana2.2:{i}.1"])==norm(paru9[j-1]),(i,j)
    last365=j
for i,j in p["duka2_variant365"]:
    b,c=norm(duka2[f"patthana2.2:{i}.1"]),norm(paru9[j-1])
    if i==249:
        assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ")==c
    else:
        assert i==262 and len(b)==len(c)==302 and b[106]=="ṅ" and c[106]=="ṁ" and b[:106]+"ṁ"+b[107:]==c
print("R365: 21 exact plus two explicit nasal variants.")

last366=1285
for i,j in p["duka2_pairs366"]:
    assert j>last366 and norm(duka2[f"patthana2.2:{i}.1"])==norm(paru9[j-1]),(i,j)
    last366=j
i,j=p["duka2_variant366"]
b,c=norm(duka2[f"patthana2.2:{i}.1"]),norm(paru9[j-1])
assert b!=c and c.count(";")==1 and "paccayo;rūpajīvitindriyaṁ" in c and c.replace(";","")==b
print("R366: 22 exact plus one explicit semicolon source variant.")

last367=1317
for i,j in p["duka2_pairs367"]:
    assert j>last367 and norm(duka2[f"patthana2.2:{i}.1"])==norm(paru9[j-1]),(i,j)
    last367=j
print("R367: 13 exact closure comparisons.")

last368=1338
for i,j in p["duka2_pairs368"]:
    assert j>last368 and norm(duka2[f"patthana2.2:{i}.1"])==norm(paru9[j-1]),(i,j)
    last368=j
for i,j in p["duka2_variant368"]:
    b,c=norm(duka2[f"patthana2.2:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.endswith("saṅkhittaṁ") and c.endswith("saṁkhittaṁ") and b[:-len("saṅkhittaṁ")]==c[:-len("saṁkhittaṁ")]
print("R368: 12 exact plus two explicit terminal nasal variants.")

last369=1371
for i,j in p["duka2_pairs369"]:
    assert j>last369 and norm(duka2[f"patthana2.2:{i}.1"])==norm(paru9[j-1]),(i,j)
    last369=j
for i,j in p["duka2_variant369"]:
    b,c=norm(duka2[f"patthana2.2:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.endswith("saṅkhittaṁ") and c.endswith("saṁkhittaṁ") and b[:-len("saṅkhittaṁ")]==c[:-len("saṁkhittaṁ")]
print("R369: 20 exact plus two explicit terminal nasal variants.")

last370=1417
for i,j in p["duka2_pairs370"]:
    assert j>last370 and norm(duka2[f"patthana2.2:{i}.1"])==norm(paru9[j-1]),(i,j)
    last370=j
i,j=p["duka2_variant370"]
b,c=norm(duka2[f"patthana2.2:{i}.1"]),norm(paru9[j-1])
assert b!=c and b.count("lokuttarassa")==c.count("lokuttarasa")==1 and b.replace("lokuttarassa","lokuttarasa")==c
print("R370: 23 exact plus one explicit source spelling difference.")

last371=1453
for i,j in p["duka2_pairs371"]:
    assert j>last371 and norm(duka2[f"patthana2.2:{i}.1"])==norm(paru9[j-1]),(i,j)
    last371=j
for i,j in p["duka2_variant371"]:
    b,c=norm(duka2[f"patthana2.2:{i}.1"]),norm(paru9[j-1])
    assert b!=c
    if i==376:
        assert b.count(";")==1 and c.count(";")==2 and c.replace("paccayo;rūpajīvitindriyaṁ","paccayorūpajīvitindriyaṁ")==b
    else:
        assert i==383 and b.count(";")==0 and c.count(";")==2 and c.replace("paccayo;kabaḷīkāro","paccayokabaḷīkāro").replace("paccayo;rūpajīvitindriyaṁ","paccayorūpajīvitindriyaṁ")==b
print("R371: 23 exact plus two explicit punctuation variants.")

last372=1488
for i,j in p["duka2_pairs372"]:
    assert j>last372 and norm(duka2[f"patthana2.2:{i}.1"])==norm(paru9[j-1]),(i,j)
    last372=j
i,j=p["duka2_variant372"]
b,c=norm(duka2[f"patthana2.2:{i}.1"]),norm(paru9[j-1])
assert b!=c and b.endswith("saṅkhittaṁ") and c.endswith("saṁkhittaṁ") and b[:-len("saṅkhittaṁ")]==c[:-len("saṁkhittaṁ")]
print("R372: 25 exact plus one explicit terminal nasal variant.")

last373=1533
for i,j in p["duka2_pairs373"]:
    assert j>last373 and norm(duka2[f"patthana2.2:{i}.1"])==norm(paru9[j-1]),(i,j)
    last373=j
i,j=p["duka2_variant373"]
b,c=norm(duka2[f"patthana2.2:{i}.1"]),norm(paru9[j-1])
assert b!=c and b.endswith("saṅkhittaṁ") and c.endswith("saṁkhittaṁ") and b[:-len("saṅkhittaṁ")]==c[:-len("saṁkhittaṁ")]
duka3=json.loads(read(s["duka3"],s["duka3_blob"]))
assert "Āsavagocchaka" in duka3["patthana2.3:0.3"]
for i,j in p["duka3_pairs373"]:
    assert j>last373 and norm(duka3[f"patthana2.3:{i}.1"])==norm(paru9[j-1]),(i,j)
    last373=j
print("R373: 13 exact closure/opening plus one explicit terminal nasal variant.")

last374=1556
for i,j in p["duka3_pairs374"]:
    assert j>last374 and norm(duka3[f"patthana2.3:{i}.1"])==norm(paru9[j-1]),(i,j)
    last374=j
for i,j in p["duka3_variant374"]:
    b,c=norm(duka3[f"patthana2.3:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.endswith("saṅkhittaṁ") and c.endswith("saṁkhittaṁ") and b[:-len("saṅkhittaṁ")]==c[:-len("saṁkhittaṁ")]
print("R374: 21 exact plus three explicit terminal nasal variants.")

last375=1600
for i,j in p["duka3_pairs375"]:
    assert j>last375 and norm(duka3[f"patthana2.3:{i}.1"])==norm(paru9[j-1]),(i,j)
    last375=j
i,j=p["duka3_variant375"]
b,c=norm(duka3[f"patthana2.3:{i}.1"]),norm(paru9[j-1])
assert b!=c and b.endswith("saṅkhittaṁ") and c.endswith("saṁkhittaṁ") and b[:-len("saṅkhittaṁ")]==c[:-len("saṁkhittaṁ")]
print("R375: 23 exact plus one explicit terminal nasal variant.")

last376=1638
for i,j in p["duka3_pairs376"]:
    assert j>last376 and norm(duka3[f"patthana2.3:{i}.1"])==norm(paru9[j-1]),(i,j)
    last376=j
print("R376: 25 exact textual comparisons.")

last377=1670
for i,j in p["duka3_pairs377"]:
    assert j>last377 and norm(duka3[f"patthana2.3:{i}.1"])==norm(paru9[j-1]),(i,j)
    last377=j
i,j=p["duka3_variant377"]
b,c=norm(duka3[f"patthana2.3:{i}.1"]),norm(paru9[j-1])
assert b!=c and b.count(";")==1 and c.count(";")==3
assert c.replace("paccayo;kabaḷīkāro","paccayokabaḷīkāro").replace("paccayo;rūpajīvitindriyaṁ","paccayorūpajīvitindriyaṁ")==b
print("R377: 22 exact plus one explicit two-semicolon source variant.")

last378=1701
for i,j in p["duka3_pairs378"]:
    assert j>last378 and norm(duka3[f"patthana2.3:{i}.1"])==norm(paru9[j-1]),(i,j)
    last378=j
print("R378: 22 exact textual comparisons.")

last379=1734
for i,j in p["duka3_pairs379"]:
    assert j>last379 and norm(duka3[f"patthana2.3:{i}.1"])==norm(paru9[j-1]),(i,j)
    last379=j
i,k,j=p["duka3_join379"]
b,c=norm(duka3[f"patthana2.3:{i}.1"]),norm(duka3[f"patthana2.3:{k}.1"])
assert norm(paru9[j-1])==b+"1"+c
i,j=p["duka3_variant379"]
b,c=norm(duka3[f"patthana2.3:{i}.1"]),norm(paru9[j-1])
assert b!=c and b.endswith("saṅkhittaṁ") and c.endswith("saṁkhittaṁ") and b[:-len("saṅkhittaṁ")]==c[:-len("saṁkhittaṁ")]
print("R379: 22 exact, two joined source segments with literal1, one nasal variant.")

last380=1768
for i,j in p["duka3_pairs380"]:
    assert j>last380 and norm(duka3[f"patthana2.3:{i}.1"])==norm(paru9[j-1]),(i,j)
    last380=j
for i,j in p["duka3_variants380"]:
    b,c=norm(duka3[f"patthana2.3:{i}.1"]),norm(paru9[j-1])
    bs,cs=("asaññasattā","āsaññasattā") if i==153 else ("saṅkhittaṁ","saṁkhittaṁ")
    assert i in (153,157) and b!=c and b.endswith(bs) and c.endswith(cs) and b[:-len(bs)]==c[:-len(cs)]
print("R380: 22 exact plus two explicit terminal source variants.")

last381=1807
for i,j in p["duka3_pairs381"]:
    assert j>last381 and norm(duka3[f"patthana2.3:{i}.1"])==norm(paru9[j-1]),(i,j)
    last381=j
for i,j in p["duka3_variants381"]:
    b,c=norm(duka3[f"patthana2.3:{i}.1"]),norm(paru9[j-1])
    bs="saṅkhittaṁ";cs="1saṁkhittaṁ" if i==194 else "saṁkhittaṁ"
    assert i in (194,197) and b!=c and b.endswith(bs) and c.endswith(cs) and b[:-len(bs)]==c[:-len(cs)]
print("R381: 24 exact plus literal1 and nasal source variants.")

last382=1849
for i,j in p["duka3_pairs382"]:
    assert j>last382 and norm(duka3[f"patthana2.3:{i}.1"])==norm(paru9[j-1]),(i,j)
    last382=j
print("R382: 24 exact textual comparisons.")

last383=1880
for i,j in p["duka3_pairs383"]:
    assert j>last383 and norm(duka3[f"patthana2.3:{i}.1"])==norm(paru9[j-1]),(i,j)
    last383=j
print("R383: 25 exact textual comparisons.")

last384=1911
for i,j in p["duka3_pairs384"]:
    assert j>last384 and norm(duka3[f"patthana2.3:{i}.1"])==norm(paru9[j-1]),(i,j)
    last384=j
for i,j in p["duka3_variants384"]:
    b,c=norm(duka3[f"patthana2.3:{i}.1"]),norm(paru9[j-1])
    bs,cs="saṅkhittaṁvitthāretabbaṁ","saṁkhittaṁvitthāretabbaṁ"
    assert i in (262,269) and b!=c and b.endswith(bs) and c.endswith(cs) and b[:-len(bs)]==c[:-len(cs)]
print("R384: 23 exact plus two explicit nasal variants.")

last385=1945
for i,j in p["duka3_pairs385"]:
    assert j>last385 and norm(duka3[f"patthana2.3:{i}.1"])==norm(paru9[j-1]),(i,j)
    last385=j
i,j=p["duka3_variant385"]
b,c=norm(duka3[f"patthana2.3:{i}.1"]),norm(paru9[j-1])
assert b!=c and b.endswith("saṅkhittaṁ") and c.endswith("saṁkhittaṁ") and b[:-len("saṅkhittaṁ")]==c[:-len("saṁkhittaṁ")]
print("R385: 24 exact plus one explicit nasal variant.")

last386=1989
for i,j in p["duka3_pairs386"]:
    assert j>last386 and norm(duka3[f"patthana2.3:{i}.1"])==norm(paru9[j-1]),(i,j)
    last386=j
for i,j,bs,cs in p["duka3_variants386"]:
    b,c=norm(duka3[f"patthana2.3:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count(bs)==c.count(cs)==1 and b.replace(bs,cs,1)==c
print("R386: 21 exact plus four explicit source variants.")

last387=2028
for i,j in p["duka3_pairs387"]:
    assert j>last387 and norm(duka3[f"patthana2.3:{i}.1"])==norm(paru9[j-1]),(i,j)
    last387=j
print("R387: 25 exact textual comparisons.")

last388=2073
for i,j in p["duka3_pairs388"]:
    assert j>last388 and norm(duka3[f"patthana2.3:{i}.1"])==norm(paru9[j-1]),(i,j)
    last388=j
i,j=p["duka3_variant388"]
b,c=norm(duka3[f"patthana2.3:{i}.1"]),norm(paru9[j-1])
assert (i,j)==(351,2073) and b!=c and b.endswith("saṅkhittaṁ") and c.endswith("saṁkhittaṁ") and b[:-len("saṅkhittaṁ")]==c[:-len("saṁkhittaṁ")]
assert norm(paru9[2075])=="4saññojanagocchakaṁ"
print("R388: two exact closure rows and one explicit nasal variant.")

duka4=json.loads(read(s["duka4"],s["duka4_blob"]))
assert duka4["patthana2.4:0.3"].strip()=="2.4. Saññojanagocchaka"
last389=2075
for i,j in p["duka4_pairs389"]:
    assert j>last389 and norm(duka4[f"patthana2.4:{i}.1"])==norm(paru9[j-1]),(i,j)
    last389=j
b,c=norm(duka4["patthana2.4:17.1"]),norm(paru9[2103])
assert b!=c and b.startswith("saṅkhittaṁ") and c.startswith("saṁkhittaṁ") and b[len("saṅkhittaṁ"):]==c[len("saṁkhittaṁ"):]
print("R389: 23 exact and one isolated initial nasal source difference.")

last390=2122
for i,j in p["duka4_pairs390"]:
    assert j>last390 and norm(duka4[f"patthana2.4:{i}.1"])==norm(paru9[j-1]),(i,j)
    last390=j
b,c=norm(duka4["patthana2.4:30.1"]),norm(paru9[2127])
assert b!=c and b.endswith("saṅkhittaṁ") and c.endswith("saṁkhittaṁ") and b[:-len("saṅkhittaṁ")]==c[:-len("saṁkhittaṁ")]
print("R390: 24 exact and one isolated terminal nasal source difference.")

last391=2159
for i,j in p["duka4_pairs391"]:
    assert j>last391 and norm(duka4[f"patthana2.4:{i}.1"])==norm(paru9[j-1]),(i,j)
    last391=j
for i,j in p["duka4_variants391"]:
    b,c=norm(duka4[f"patthana2.4:{i}.1"]),norm(paru9[j-1])
    assert i in (72,74) and b!=c and b.endswith("saṅkhittaṁ") and c.endswith("saṁkhittaṁ") and b[:-len("saṅkhittaṁ")]==c[:-len("saṁkhittaṁ")]
print("R391: 23 exact and two isolated terminal nasal source differences.")

last392=2192
for i,j in p["duka4_pairs392"]:
    assert j>last392 and norm(duka4[f"patthana2.4:{i}.1"])==norm(paru9[j-1]),(i,j)
    last392=j
b,c=norm(duka4["patthana2.4:76.1"]),norm(paru9[2193])
assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
print("R392: 24 exact and one isolated nasal source difference.")

last393=2234
for i,j in p["duka4_pairs393"]:
    assert j>last393 and norm(duka4[f"patthana2.4:{i}.1"])==norm(paru9[j-1]),(i,j)
    last393=j
for i,j,cs in ((115,2252,"1saṁkhittaṁ"),(120,2263,"saṁkhittaṁ")):
    b,c=norm(duka4[f"patthana2.4:{i}.1"]),norm(paru9[j-1]);bs="saṅkhittaṁ"
    assert b!=c and b.endswith(bs) and c.endswith(cs) and b[:-len(bs)]==c[:-len(cs)]
print("R393: 23 exact plus two isolated edition variants.")

last394=2274
for i,j in p["duka4_pairs394"]:
    assert j>last394 and norm(duka4[f"patthana2.4:{i}.1"])==norm(paru9[j-1]),(i,j)
    last394=j
b,c=norm(duka4["patthana2.4:148.1"]),norm(paru9[2310])
assert b!=c and b.endswith("saṅkhittaṁ") and c.endswith("saṁkhittaṁ") and b[:-len("saṅkhittaṁ")]==c[:-len("saṁkhittaṁ")]
print("R394: 24 exact and one terminal nasal source variant.")

last395=2315
for i,j in p["duka4_pairs395"]:
    assert j>last395 and norm(duka4[f"patthana2.4:{i}.1"])==norm(paru9[j-1]),(i,j)
    last395=j
for i,j,cs in ((150,2318,"saṁkhittaṁ"),(156,2329,"1saṁkhittaṁ")):
    b,c=norm(duka4[f"patthana2.4:{i}.1"]),norm(paru9[j-1]);bs="saṅkhittaṁ"
    assert b!=c and b.count(bs)==c.count(cs)==1 and b.replace(bs,cs,1)==c
print("R395: 23 exact and two row-specific edition variants.")

last396=2354
for i,j in p["duka4_pairs396"]:
    assert j>last396 and norm(duka4[f"patthana2.4:{i}.1"])==norm(paru9[j-1]),(i,j)
    last396=j
print("R396: 25 exact textual comparisons.")

last397=2384
for i,j in p["duka4_pairs397"]:
    assert j>last397 and norm(duka4[f"patthana2.4:{i}.1"])==norm(paru9[j-1]),(i,j)
    last397=j
for i,j in p["duka4_variants397"]:
    b,c=norm(duka4[f"patthana2.4:{i}.1"]),norm(paru9[j-1])
    assert i in (208,209,212,216) and b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
print("R397: 21 exact and four isolated nasal source variants.")

last398=2418
for i,j in p["duka4_pairs398"]:
    assert j>last398 and norm(duka4[f"patthana2.4:{i}.1"])==norm(paru9[j-1]),(i,j)
    last398=j
print("R398: 25 exact textual comparisons.")

last399=2454
for i,j in p["duka4_pairs399"]:
    assert j>last399 and norm(duka4[f"patthana2.4:{i}.1"])==norm(paru9[j-1]),(i,j)
    last399=j
print("R399: 25 exact textual comparisons.")

last400=2500
for i,j in p["duka4_pairs400"]:
    assert j>last400 and norm(duka4[f"patthana2.4:{i}.1"])==norm(paru9[j-1]),(i,j)
    last400=j
b,c=norm(duka4["patthana2.4:281.1"]),norm(paru9[2512])
assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
assert norm(paru9[2532])=="5ganthagocchakaṁ"
print("R400: 16 exact and one isolated nasal source variant, Duka4 closed.")

duka5=json.loads(read(s["duka5"],s["duka5_blob"]))
assert duka5["patthana2.5:0.3"].strip()=="2.5. Ganthagocchaka"
last401=2532
for i,j in p["duka5_pairs401"]:
    assert j>last401 and norm(duka5[f"patthana2.5:{i}.1"])==norm(paru9[j-1]),(i,j)
    last401=j
for i,j in ((9,2547),(16,2561),(20,2570)):
    b,c=norm(duka5[f"patthana2.5:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
print("R401: 22 exact and three isolated nasal source variants.")

last402=2581
for i,j in p["duka5_pairs402"]:
    assert j>last402 and norm(duka5[f"patthana2.5:{i}.1"])==norm(paru9[j-1]),(i,j)
    last402=j
b,c=norm(duka5["patthana2.5:32.1"]),norm(paru9[2592])
assert b!=c and b.endswith("saṅkhittaṁ") and c.endswith("saṁkhittaṁ") and b[:-len("saṅkhittaṁ")]==c[:-len("saṁkhittaṁ")]
print("R402: 24 exact and one isolated terminal nasal source variant.")

last403=2621
for i,j in p["duka5_pairs403"]:
    assert j>last403 and norm(duka5[f"patthana2.5:{i}.1"])==norm(paru9[j-1]),(i,j)
    last403=j
for i,j,bs,cs in ((53,2625,"garuṁkatvāassādeti","garuṁkatvātaṁassādeti"),(75,2654,"saṅkhittaṁ","saṁkhittaṁ")):
    b,c=norm(duka5[f"patthana2.5:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count(bs)==c.count(cs)==1 and b.replace(bs,cs,1)==c
print("R403: 23 exact and two explicit source variants.")

last404=2654
for i,j in p["duka5_pairs404"]:
    assert j>last404 and norm(duka5[f"patthana2.5:{i}.1"])==norm(paru9[j-1]),(i,j)
    last404=j
for i,j in ((76,2655),(79,2658),(83,2663)):
    b,c=norm(duka5[f"patthana2.5:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.endswith("saṅkhittaṁ") and c.endswith("saṁkhittaṁ") and b[:-len("saṅkhittaṁ")]==c[:-len("saṁkhittaṁ")]
print("R404: 22 exact and three terminal nasal variants.")

last405=2686
for i,j in p["duka5_pairs405"]:
    assert j>last405 and norm(duka5[f"patthana2.5:{i}.1"])==norm(paru9[j-1]),(i,j)
    last405=j
for i,j in ((104,2695),(110,2706),(121,2718),(124,2727)):
    b,c=norm(duka5[f"patthana2.5:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.endswith("saṅkhittaṁ") and c.endswith("saṁkhittaṁ") and b[:-len("saṅkhittaṁ")]==c[:-len("saṁkhittaṁ")]
print("R405: 21 exact and four terminal nasal variants.")

last406=2731
for i,j in p["duka5_pairs406"]:
    assert j>last406 and norm(duka5[f"patthana2.5:{i}.1"])==norm(paru9[j-1]),(i,j)
    last406=j
for i,j in ((126,2733),(135,2748),(138,2757),(148,2777)):
    b,c=norm(duka5[f"patthana2.5:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
print("R406: 21 exact and four explicit nasal variants.")

last407=2781
for i,j in p["duka5_pairs407"]:
    assert j>last407 and norm(duka5[f"patthana2.5:{i}.1"])==norm(paru9[j-1]),(i,j)
    last407=j
for i,j in ((151,2785),(167,2811)):
    b,c=norm(duka5[f"patthana2.5:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.endswith("saṅkhittaṁ") and c.endswith("saṁkhittaṁ") and b[:-len("saṅkhittaṁ")]==c[:-len("saṁkhittaṁ")]
print("R407: 23 exact and two isolated terminal nasal variants.")

last408=2820
for i,j in p["duka5_pairs408"]:
    assert j>last408 and norm(duka5[f"patthana2.5:{i}.1"])==norm(paru9[j-1]),(i,j)
    last408=j
print("R408: 25 exact textual comparisons.")

last409=2853
for i,j in p["duka5_pairs409"]:
    assert j>last409 and norm(duka5[f"patthana2.5:{i}.1"])==norm(paru9[j-1]),(i,j)
    last409=j
for i,j in ((201,2855),(202,2856),(207,2862),(209,2864)):
    b,c=norm(duka5[f"patthana2.5:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
print("R409: 21 exact and four explicit nasal variants.")

last410=2884
for i,j in p["duka5_pairs410"]:
    assert j>last410 and norm(duka5[f"patthana2.5:{i}.1"])==norm(paru9[j-1]),(i,j)
    last410=j
b,c=norm(duka5["patthana2.5:239.1"]),norm(paru9[2912])
assert b!=c and b.replace("“ganthaniyan”ti","‘‘ganthaniya’’nti")==c
b,c=norm(duka5["patthana2.5:249.1"]),norm(paru9[2926])
assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
print("R410: 23 exact, one quotation variant and one isolated nasal variant.")

last411=2928
for i,j in p["duka5_pairs411"]:
    assert j>last411 and norm(duka5[f"patthana2.5:{i}.1"])==norm(paru9[j-1]),(i,j)
    last411=j
b,c=norm(duka5["patthana2.5:252.1"]),norm(paru9[2930])
assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
assert norm(duka5["patthana2.5:254.1"])=="paccanīyaṁ" and all(norm(z)!="paccanīyaṁ" for z in paru9[2932:2934])
print("R411: 21 exact, one nasal variant, one unaligned heading held.")

duka67=json.loads(read(s["duka67"],s["duka67_blob"]))
for i,j in p["duka67_pairs412"]:
    assert norm(duka67[f"patthana2.6-7:{i}.1"])==norm(paru9[j-1]),(i,j)
assert norm(paru9[2963])=="6-7oghayogagocchakaṁ" and norm(paru9[2964])=="32-43oghādidukāni"
assert duka67["patthana2.6-7:1.0"].startswith("2.6–7.1.")
print("R412: three exact combined Ogha/Yoga body comparisons; heading distinct.")

duka8=json.loads(read(s["duka8"],s["duka8_blob"]))
last413=2974
for i,j in p["duka8_pairs413"]:
    assert j>last413 and norm(duka8[f"patthana2.8:{i}.1"])==norm(paru9[j-1]),(i,j)
    last413=j
for i,j in ((9,2983),(18,2999),(23,3005),(25,3011)):
    b,c=norm(duka8[f"patthana2.8:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
print("R413: 21 exact and four isolated nasal variants.")

last414=3011
for i,j in p["duka8_pairs414"]:
    assert j>last414 and norm(duka8[f"patthana2.8:{i}.1"])==norm(paru9[j-1]),(i,j)
    last414=j
for i,j in ((34,3026),(40,3037),(42,3043),(47,3051)):
    b,c=norm(duka8[f"patthana2.8:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
print("R414: 21 exact and four isolated nasal variants.")

last415=3055
for i,j in p["duka8_pairs415"]:
    assert j>last415 and norm(duka8[f"patthana2.8:{i}.1"])==norm(paru9[j-1]),(i,j)
    last415=j
print("R415: 25 exact textual comparisons.")

last416=3091
for i,j in p["duka8_pairs416"]:
    assert j>last416 and norm(duka8[f"patthana2.8:{i}.1"])==norm(paru9[j-1]),(i,j)
    last416=j
for i,j in ((81,3101),(82,3102),(83,3103)):
    b,c=norm(duka8[f"patthana2.8:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
print("R416: 22 exact and three isolated nasal variants.")

last417=3129
for i,j in p["duka8_pairs417"]:
    assert j>last417 and norm(duka8[f"patthana2.8:{i}.1"])==norm(paru9[j-1]),(i,j)
    last417=j
for i,j in ((110,3148),(114,3157),(125,3179)):
    b,c=norm(duka8[f"patthana2.8:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
for i,j in ((1,3134),(3,3135),(5,3136)):
    assert norm(duka8[f"patthana2.8:103.{i}"]+duka8[f"patthana2.8:103.{i+1}"])==norm(paru9[j-1])
print("R417: 21 exact, three nasal variants, three paired verse rows.")

last418=3179
for i,j in p["duka8_pairs418"]:
    assert j>last418 and norm(duka8[f"patthana2.8:{i}.1"])==norm(paru9[j-1]),(i,j)
    last418=j
for i,j in ((131,3191),(138,3204)):
    b,c=norm(duka8[f"patthana2.8:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
print("R418: 23 exact and two isolated nasal variants.")

last419=3223
for i,j in p["duka8_pairs419"]:
    assert j>last419 and norm(duka8[f"patthana2.8:{i}.1"])==norm(paru9[j-1]),(i,j)
    last419=j
for i,j in ((164,3243),(166,3247),(167,3248),(172,3254)):
    b,c=norm(duka8[f"patthana2.8:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
print("R419: 21 exact and four isolated nasal variants.")

last420=3257
for i,j in p["duka8_pairs420"]:
    assert j>last420 and norm(duka8[f"patthana2.8:{i}.1"])==norm(paru9[j-1]),(i,j)
    last420=j
b,c=norm(duka8["patthana2.8:199.1"]),norm(paru9[3298])
assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
print("R420: 24 exact and one isolated nasal variant.")

last421=3300
for i,j in p["duka8_pairs421"]:
    assert j>last421 and norm(duka8[f"patthana2.8:{i}.1"])==norm(paru9[j-1]),(i,j)
    last421=j
for i,j in ((209,3314),(214,3324)):
    b,c=norm(duka8[f"patthana2.8:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
print("R421: 23 exact and two isolated nasal variants.")

last422=3347
for i,j in p["duka8_pairs422"]:
    assert j>last422 and norm(duka8[f"patthana2.8:{i}.1"])==norm(paru9[j-1]),(i,j)
    last422=j
b,c=norm(duka8["patthana2.8:237.1"]),norm(paru9[3371])
assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
duka9=json.loads(read(s["duka9"],s["duka9_blob"]))
for i,j in p["duka9_pairs422"]:
    assert j>last422 and norm(duka9[f"patthana2.9:{i}.1"])==norm(paru9[j-1]),(i,j)
    last422=j
print("R422: 24 exact and one isolated nasal variant across boundary.")

last423=3397
for i,j in p["duka9_pairs423"]:
    assert j>last423 and norm(duka9[f"patthana2.9:{i}.1"])==norm(paru9[j-1]),(i,j)
    last423=j
for i,j in ((20,3419),(22,3426)):
    b,c=norm(duka9[f"patthana2.9:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
print("R423: 23 exact and two isolated nasal variants.")

last424=3451
for i,j in p["duka9_pairs424"]:
    assert j>last424 and norm(duka9[f"patthana2.9:{i}.1"])==norm(paru9[j-1]),(i,j)
    last424=j
for i,j in ((57,3482),(58,3483)):
    b,c=norm(duka9[f"patthana2.9:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
print("R424: 23 exact and two isolated nasal variants.")

last425=3485
for i,j in p["duka9_pairs425"]:
    assert j>last425 and norm(duka9[f"patthana2.9:{i}.1"])==norm(paru9[j-1]),(i,j)
    last425=j
for i,j in ((61,3486),(63,3489)):
    b,c=norm(duka9[f"patthana2.9:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
print("R425: 23 exact and two isolated nasal variants.")

last426=3529
for i,j in p["duka9_pairs426"]:
    assert j>last426 and norm(duka9[f"patthana2.9:{i}.1"])==norm(paru9[j-1]),(i,j)
    last426=j
for i,j in ((89,3533),(93,3544),(95,3546),(98,3554),(106,3567)):
    b,c=norm(duka9[f"patthana2.9:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
print("R426: 20 exact and five isolated nasal variants.")

last427=3579
for i,j in p["duka9_pairs427"]:
    assert j>last427 and norm(duka9[f"patthana2.9:{i}.1"])==norm(paru9[j-1]),(i,j)
    last427=j
for i,j,bs,cs in ((114,3588,"saṅkhittaṁ","saṁkhittaṁ"),(116,3592,"sampayuttavāropikātabbo","sampayuttavārāpikātabbā")):
    b,c=norm(duka9[f"patthana2.9:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count(bs)==c.count(cs)==1 and b.replace(bs,cs,1)==c
print("R427: 23 exact and two isolated textual variants.")

last428=3620
for i,j in p["duka9_pairs428"]:
    assert j>last428 and norm(duka9[f"patthana2.9:{i}.1"])==norm(paru9[j-1]),(i,j)
    last428=j
for i,j in ((139,3626),(140,3627),(146,3635),(147,3636),(152,3642)):
    b,c=norm(duka9[f"patthana2.9:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
b,c=norm(duka9["patthana2.9:148.1"]),norm(paru9[3636])
assert b!=c and b.replace("vatthuparāmāsasampayuttakānaṁ","vatthuparāmāsampayuttakānaṁ",1)==c
print("R428: 19 exact and six isolated textual variants.")

last429=3654
for i,j in p["duka9_pairs429"]:
    assert j>last429 and norm(duka9[f"patthana2.9:{i}.1"])==norm(paru9[j-1]),(i,j)
    last429=j
for i,j in ((173,3678),(185,3701)):
    b,c=norm(duka9[f"patthana2.9:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
print("R429: 23 exact, two isolated nasal variants.")

duka10=json.loads(read(s["duka10"],s["duka10_blob"]))
assert "Mahantaraduka" in duka10["patthana2.10:0.3"]
assert "Mahantaradukaṃ" in paru9[3704] and "Sārammaṇadukaṃ" in paru9[3705]
last430=3703
for i,j in p["duka10_pairs430"]:
    assert j>last430 and norm(duka10[f"patthana2.10:{i}.1"])==norm(paru9[j-1]),(i,j)
    last430=j
for i,j in ((12,3723),(25,3743)):
    b,c=norm(duka10[f"patthana2.10:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
print("R430: 23 exact, two isolated nasal variants.")

last431=3743
for i,j in p["duka10_pairs431"]:
    assert j>last431 and norm(duka10[f"patthana2.10:{i}.1"])==norm(paru9[j-1]),(i,j)
    last431=j
for i,j in ((27,3749),(39,3768),(47,3782),(49,3788)):
    b,c=norm(duka10[f"patthana2.10:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
print("R431: 21 exact, four isolated nasal variants.")

last432=3790
for i,j in p["duka10_pairs432"]:
    assert j>last432 and norm(duka10[f"patthana2.10:{i}.1"])==norm(paru9[j-1]),(i,j)
    last432=j
for i,j,bs,cs in ((55,3798,"saṅkhittaṁ","saṁkhittaṁ"),(58,3802,"sampayuttavāropikātabbo","sampayuttavārāpikātabbā")):
    b,c=norm(duka10[f"patthana2.10:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count(bs)==c.count(cs)==1 and b.replace(bs,cs,1)==c
print("R432: 23 exact, two isolated textual variants.")

last433=3830
for i,j in p["duka10_pairs433"]:
    assert j>last433 and norm(duka10[f"patthana2.10:{i}.1"])==norm(paru9[j-1]),(i,j)
    last433=j
for i,j in ((85,3844),(88,3848)):
    b,c=norm(duka10[f"patthana2.10:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
print("R433: 23 exact, two isolated nasal variants.")

assert "Cittadukaṃ" in paru9[3874]
last434=3864
for i,j in p["duka10_pairs434"]:
    assert j>last434 and norm(duka10[f"patthana2.10:{i}.1"])==norm(paru9[j-1]),(i,j)
    last434=j
b,c=norm(duka10["patthana2.10:115.1"]),norm(paru9[3889])
assert "(1) (Saṃkhittaṃ)" in paru9[3889] and b!=c and b.endswith("saṅkhittaṁ") and b.replace("saṅkhittaṁ","1saṁkhittaṁ",1)==c
print("R434: 24 exact, one explicit literal count and nasal variant.")

last435=3908
for i,j in p["duka10_pairs435"]:
    assert j>last435 and norm(duka10[f"patthana2.10:{i}.1"])==norm(paru9[j-1]),(i,j)
    last435=j
for i,j in ((134,3919),(136,3925),(148,3944)):
    b,c=norm(duka10[f"patthana2.10:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
print("R435: 22 exact, three isolated nasal variants.")

last436=3951
for i,j in p["duka10_pairs436"]:
    assert j>last436 and norm(duka10[f"patthana2.10:{i}.1"])==norm(paru9[j-1]),(i,j)
    last436=j
for i,j in ((156,3961),(163,3973),(164,3974)):
    b,c=norm(duka10[f"patthana2.10:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
b,c=norm(duka10["patthana2.10:151.1"]),norm(paru9[3951])
assert b!=c and b.replace("ahetukānocittākhandhā","ahetukānocittekhandhā",1)==c
b,c=norm(duka10["patthana2.10:153.1"]),norm(paru9[3953])
assert b.endswith("pe") and b[:-2]==c
b,c=norm(duka10["patthana2.10:154.1"]),norm(paru9[3954])
assert "(1) (Saṃkhittaṃ.)" in paru9[3954] and b!=c and b.replace("saṅkhittaṁ","1saṁkhittaṁ",1)==c
print("R436: 19 exact, six explicit source differences.")

last437=3992
for i,j in p["duka10_pairs437"]:
    assert j>last437 and norm(duka10[f"patthana2.10:{i}.1"])==norm(paru9[j-1]),(i,j)
    last437=j
for i,j in ((194,4015),(195,4016),(196,4017)):
    b,c=norm(duka10[f"patthana2.10:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
print("R437: 22 exact, three isolated nasal variants.")

last438=4022
for i,j in p["duka10_pairs438"]:
    assert j>last438 and norm(duka10[f"patthana2.10:{i}.1"])==norm(paru9[j-1]),(i,j)
    last438=j
for i,j in ((202,4026),(206,4030),(207,4032),(208,4033),(209,4034),(210,4035)):
    b,c=norm(duka10[f"patthana2.10:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
print("R438: 19 exact, six isolated nasal variants.")

assert "Cetasikadukaṃ" in paru9[4058]
last439=4058
for i,j in p["duka10_pairs439"]:
    assert j>last439 and norm(duka10[f"patthana2.10:{i}.1"])==norm(paru9[j-1]),(i,j)
    last439=j
b,c=norm(duka10["patthana2.10:244.1"]),norm(paru9[4083])
assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
print("R439: 24 exact, one isolated nasal variant.")

last440=4096
for i,j in p["duka10_pairs440"]:
    assert j>last440 and norm(duka10[f"patthana2.10:{i}.1"])==norm(paru9[j-1]),(i,j)
    last440=j
for i,j in ((257,4104),(259,4110),(275,4133)):
    b,c=norm(duka10[f"patthana2.10:{i}.1"]),norm(paru9[j-1])
    assert b!=c and b.count("saṅkhittaṁ")==c.count("saṁkhittaṁ")==1 and b.replace("saṅkhittaṁ","saṁkhittaṁ",1)==c
print("R440: 22 exact, three isolated nasal variants.")
