"""JSON-stat 2.0 okuyucu: her gozlem icin {boyut: kod} + deger."""
import json, itertools
from pathlib import Path
V = Path(__file__).resolve().parents[1] / "veri" / "tuik"
def oku(ad):
    j = json.load(open(V / (ad + ".json"), encoding="utf8")); ids, size = j["id"], j["size"]
    kod = [sorted(j["dimension"][d]["category"]["index"], key=j["dimension"][d]["category"]["index"].get) if isinstance(j["dimension"][d]["category"]["index"], dict) else j["dimension"][d]["category"]["index"] for d in ids]
    etiket = {d: j["dimension"][d]["category"]["label"] for d in ids}; val = j["value"]; out = []
    for n, c in enumerate(itertools.product(*kod)):
        v = val.get(str(n)) if isinstance(val, dict) else val[n]
        if v not in (None, ""): out.append({**dict(zip(ids, c)), "deger": float(v)})
    return out, etiket
