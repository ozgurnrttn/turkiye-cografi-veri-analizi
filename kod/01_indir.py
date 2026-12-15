"""TUIK databrowser (anonim, JSON-stat) uzerinden il gostergelerini indirir -> veri/tuik/<dataflow>.json"""
import json, sys, urllib.request
from pathlib import Path
V = Path(__file__).resolve().parents[1] / "veri" / "tuik"; V.mkdir(parents=True, exist_ok=True)
B = "https://databrowser2.tuik.gov.tr/api/core/nodes/1/datasets/%s/%s"
def al(df, govde=None):
    r = urllib.request.Request(B % (df, "data"), data=json.dumps(govde or []).encode(), method="POST",
                               headers={"Content-Type": "application/json", "Accept-Language": "tr"})
    return json.load(urllib.request.urlopen(r, timeout=120))
VARSAYILAN = ["TR,DF_ADNKS_T30,1.1", "TR,DF_ADNKS_T23,1.1", "TR,DF_ADNKS_T29,1.1", "TR,DF_ADNKS_T37,1.1",
             "TR,DF_DOGUM_IL_TDH_C,1.0", "TR,DF_OLUM_IL_BOH_C,1.0", "TR,DF_MUHTEMEL_EGITIM_SURE_ISCED_1_8,1.0",
             "TR,DF_UH_BH_KISI_BASI,1.0", "TR,DF_UH_BH_PAY_SEKTOREL,1.0", "TR,DF_BESERI_KALKINMA_ENDEKS,1.0"]
if __name__ == "__main__":
    for df in sys.argv[1:] or VARSAYILAN:
        j = al(df); (V / (df.split(",")[1] + ".json")).write_text(json.dumps(j, ensure_ascii=False), encoding="utf8")
        print(df, j["id"], j["size"], {d: list(j["dimension"][d]["category"]["label"].values())[:4] for d in j["id"] if j["size"][j["id"].index(d)] < 6})
