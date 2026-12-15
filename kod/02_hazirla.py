"""Il gostergelerini tek tabloya indirir -> cikti/iller.csv, cikti/hazirlik.json"""
import json, pandas as pd, numpy as np
from pathlib import Path
from _jstat import oku
K = Path(__file__).resolve().parents[1]; C = K / "cikti"
def il(ad, alan, **f):
    r, e = oku(ad); s = {}
    for x in r:
        if all(x.get(k) == v for k, v in f.items()) and len(x[alan]) == 5: s[x[alan]] = x["deger"]
    return pd.Series(s), e[alan]
seriler, adlar = {}, {}
def ekle(ad, s): seriler[ad] = s[0]; adlar.update(s[1])
ekle("nufus", il("DF_ADNKS_T30", "IKAMET_YERI", ADNKS_GOSTERGE="NUFUS", TIME_PERIOD="2025"))
ekle("kb_gsyh", il("DF_UH_BH_KISI_BASI", "REF_AREA", DUZEY_SEVIYE="3", UNIT_MEASURE="TRY"))
ekle("tarim_pay", il("DF_UH_BH_PAY_SEKTOREL", "REF_AREA", DUZEY_SEVIYE="3", KIRILIM_SEVIYE="A3", FAALIYET_KOD="A"))
ekle("sanayi_pay", il("DF_UH_BH_PAY_SEKTOREL", "REF_AREA", DUZEY_SEVIYE="3", KIRILIM_SEVIYE="A3", FAALIYET_KOD="BTF"))
ekle("medyan_yas", il("DF_ADNKS_T23", "IKAMET_YERI", SEX="_T", TIME_PERIOD="2025"))
ekle("dogurganlik", il("DF_DOGUM_IL_TDH_C", "REF_AREA"))
ekle("okul_omru", il("DF_MUHTEMEL_EGITIM_SURE_ISCED_1_8", "REF_AREA", DUZEY_SEVIYE="3", CINSIYET="_T"))
ekle("bebek_olum", il("DF_OLUM_IL_BOH_C", "REF_AREA"))
ekle("nufus_artis", il("DF_ADNKS_T29", "IKAMET_YERI", ADNKS_GOSTERGE="NUFUS_ARTIS_HIZ_YIL"))
ekle("yogunluk", il("DF_ADNKS_T29", "IKAMET_YERI", ADNKS_GOSTERGE="NUFUS_YOG"))
kent = il("DF_ADNKS_T37", "IKAMET_YERI", SEX="_T", ADNKS_GOSTERGE="YOG_KENT_NUFUS")[0]
top = sum(il("DF_ADNKS_T37", "IKAMET_YERI", SEX="_T", ADNKS_GOSTERGE=g)[0].reindex(kent.index.union(seriler["nufus"].index)).fillna(0) for g in ("YOG_KENT_NUFUS", "ORTA_KENT_NUFUS", "KIR_NUFUS"))
seriler["kent_pay"] = kent.reindex(top.index).fillna(0) / top * 100
ekle("bke", il("DF_BESERI_KALKINMA_ENDEKS", "REF_AREA", DUZEY_SEVIYE="3", INDICATOR="E_BKE", ENDEKS_DEGISIM="1"))
d = pd.DataFrame(seriler); d.index.name = "kod"
d.insert(0, "il", [adlar[k] for k in d.index])
print(d.shape, d.isna().sum().to_dict()); print(d.describe().T[["min", "50%", "max"]].round(2))
d.to_csv(C / "iller.csv", encoding="utf-8-sig")
