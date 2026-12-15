"""SVG haritalar ve grafikler -> cikti/grafik.json (renkler CSS degiskenlerinden)"""
import json, math, re
from pathlib import Path
from shapely.geometry import shape
K = Path(__file__).resolve().parents[1]; A = json.load(open(K / "cikti" / "analiz.json", encoding="utf8"))
TRL = str.maketrans("İIŞĞÜÖÇışğüöç", "iisguocisguoc"); nrm = lambda s: re.sub(r"[^a-z]", "", s.translate(TRL).lower())
ad2kod = {nrm(a): k for k, a in A["il"].items()}; ad2kod["afyon"] = ad2kod[nrm("Afyonkarahisar")]
G = {ad2kod[nrm(f["properties"]["name"])]: shape(f["geometry"]).simplify(0.02, preserve_topology=True) for f in json.load(open(K / "veri" / "tr-iller-osm.geojson", encoding="utf8"))["features"]}
W, L0, LA, CS = 730, 25.6, 42.15, math.cos(math.radians(39)); SK = (W - 20) / ((44.85 - L0) * CS)
def xy(x, y): return 10 + (x - L0) * CS * SK, 8 + (LA - y) * SK
HM = 8 + (LA - 35.8) * SK + 8
def yol(g):
    polys = g.geoms if g.geom_type == "MultiPolygon" else [g]; s = ""
    for p in polys:
        if p.area < 0.004: continue
        for ring in [p.exterior] + list(p.interiors):
            pts = [xy(*c) for c in ring.coords]; s += "M" + "L".join(f"{a:.0f} {b:.0f}" for a, b in pts) + "Z"
    return s
def harita(renk, baslik, efsane, etiket, alt=""):
    s = "".join(f'<path d="{yol(G[k])}" fill="{renk(k)}" stroke="var(--ch-panel)" stroke-width="0.8"><title>{A["il"][k]}{alt and (" — " + alt(k))}</title></path>' for k in G)
    e = "".join(f'<li><i style="background:{c}"></i>{t}</li>' for c, t in efsane)
    return f'<svg class="grafik harita" viewBox="0 0 {W} {HM:.0f}" width="100%" role="img" aria-label="{etiket}" xmlns="http://www.w3.org/2000/svg" font-family="inherit">{s}</svg><ul class="cog-legend" role="list">{e}</ul>'
KR = ["var(--ch-a)", "var(--ch-c)", "var(--ch-tx2)", "var(--ch-w)", "var(--ch-b)"]
KAD = {"tr": ["Sanayi ve hizmet merkezleri", "Genç ve hızlı doğuran doğu", "Anadolu'nun yaşlanan ortası", "Seyrek ve küçülen iller", "Güneydoğu'nun büyüyen şehirleri"],
       "en": ["Industry and service hubs", "Young, high-fertility east", "Ageing Anatolian middle", "Sparse, shrinking provinces", "Growing south-eastern cities"]}
def kume(dil):
    n = {int(c): len(p["il"]) for c, p in A["profil"].items()}
    return harita(lambda k: KR[A["kume"][k]], "", [(KR[c], f"{KAD[dil][c]} ({n[c]})") for c in range(5)], "Il kumeleri", lambda k: KAD[dil][A["kume"][k]])
def lisa(dil, alan="ln_kb"):
    T = {x["kod"]: x["tip"] for x in A["lisa"][alan]}
    R = {"YY": "var(--ch-c)", "DD": "var(--ch-b)", "YD": "var(--ch-w)", "DY": "var(--ch-a)", "ns": "var(--ch-grid)"}
    E = {"tr": {"YY": "Yüksek–yüksek", "DD": "Düşük–düşük", "ns": "Anlamlı değil"}, "en": {"YY": "High–high", "DD": "Low–low", "ns": "Not significant"}}[dil]
    say = {t: sum(v == t for v in T.values()) for t in E}
    return harita(lambda k: R[T[k]], "", [(R[t], f"{E[t]} ({say[t]})") for t in ("YY", "DD", "ns")], "LISA haritasi", lambda k: E.get(T[k], T[k]))
AD = {"tr": {"medyan_yas": "Medyan yaş", "dogurganlik": "Doğurganlık hızı", "ln_kb": "Kişi başına GSYH", "bke": "Beşeri kalkınma endeksi", "sanayi_pay": "Sanayinin GSYH payı",
             "okul_omru": "Okul hayat beklentisi", "ln_yog": "Nüfus yoğunluğu", "nufus_artis": "Nüfus artış hızı", "bebek_olum": "Bebek ölüm hızı", "tarim_pay": "Tarımın GSYH payı", "kent_pay": "Yoğun kentte yaşayan nüfus"},
      "en": {"medyan_yas": "Median age", "dogurganlik": "Fertility rate", "ln_kb": "GDP per capita", "bke": "Human development index", "sanayi_pay": "Industry share of GDP",
             "okul_omru": "School life expectancy", "ln_yog": "Population density", "nufus_artis": "Population growth", "bebek_olum": "Infant mortality", "tarim_pay": "Agriculture share of GDP", "kent_pay": "Population in dense cities"}}
def moran(dil):
    M = sorted(A["moran"].items(), key=lambda kv: -kv[1]["I"]); rh, L, X1 = 26, 230, 640; H = 20 + rh * len(M) + 26
    sx = lambda v: L + (X1 - L) * v; s = ""
    for v in (0, .2, .4, .6, .8):
        s += f'<line x1="{sx(v):.1f}" x2="{sx(v):.1f}" y1="10" y2="{H-24}" stroke="var(--ch-grid)"/><text x="{sx(v):.1f}" y="{H-8}" fill="var(--ch-tx2)" font-size="11" text-anchor="middle">{str(v).replace(".", ",") if dil=="tr" else v}</text>'
    for i, (c, m) in enumerate(M):
        y = 14 + rh * i; v = m["I"]; lab = f"{v:.2f}".replace(".", ",") if dil == "tr" else f"{v:.2f}"
        s += f'<text x="{L-10}" y="{y+13}" fill="var(--ch-tx)" font-size="12" text-anchor="end">{AD[dil][c]}</text><rect x="{L}" y="{y+2}" width="{sx(v)-L:.1f}" height="{rh-10}" rx="2" fill="{"var(--ch-a)" if v>=.5 else "var(--ch-tx2)"}"/><text x="{sx(v)+6:.1f}" y="{y+13}" fill="var(--ch-tx)" font-size="11.5" font-weight="600">{lab}</text>'
    return f'<svg class="grafik" viewBox="0 0 730 {H}" width="100%" role="img" aria-label="Moran I" xmlns="http://www.w3.org/2000/svg" font-family="inherit">{s}</svg>'
out = {d: {"kume": kume(d), "lisa": lisa(d), "lisa_tdh": lisa(d, "dogurganlik"), "moran": moran(d)} for d in ("tr", "en")}
out["kume_ad"] = KAD; out["gosterge_ad"] = AD
json.dump(out, open(K / "cikti" / "grafik.json", "w", encoding="utf8"), ensure_ascii=False)
print({k: len(v) for k, v in out["tr"].items()}, HM)
