"""Kumeleme (K-means + Ward), PCA, komsuluk matrisi, Moran's I ve LISA -> cikti/analiz.json"""
import json, re, numpy as np, pandas as pd
from pathlib import Path
from shapely.geometry import shape
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score, adjusted_rand_score
K = Path(__file__).resolve().parents[1]; C = K / "cikti"
d = pd.read_csv(C / "iller.csv", index_col="kod")
d["ln_kb"] = np.log(d.kb_gsyh); d["ln_yog"] = np.log(d.yogunluk)
OZ = ["ln_kb", "tarim_pay", "sanayi_pay", "medyan_yas", "dogurganlik", "okul_omru", "bebek_olum", "nufus_artis", "ln_yog", "kent_pay"]
X = StandardScaler().fit_transform(d[OZ]); rng = 42
pca = PCA().fit(X); pc = pca.transform(X)
sil = {k: float(silhouette_score(X, KMeans(k, n_init=50, random_state=rng).fit_predict(X))) for k in range(2, 9)}
k = 5
km = KMeans(k, n_init=200, random_state=rng).fit(X); lab = km.labels_
ward = AgglomerativeClustering(k, linkage="ward").fit_predict(X); ari = adjusted_rand_score(lab, ward)
# kararlilik: 200 bootstrap, ayni ciftin ayni kumede kalma orani
B = 200; ayni = np.zeros((81, 81)); say = np.zeros((81, 81)); R = np.random.default_rng(rng)
for _ in range(B):
    i = np.unique(R.choice(81, 81)); m = KMeans(k, n_init=10, random_state=int(R.integers(1e9))).fit(X[i]); p = m.predict(X)
    ayni += (p[:, None] == p[None, :]); say += 1
ko = (ayni / say)[lab[:, None] == lab[None, :]].mean()
# komsuluk (queen) OSM sinirlarindan
g = json.load(open(K / "veri" / "tr-iller-osm.geojson", encoding="utf8"))
TRL = str.maketrans("İIŞĞÜÖÇışğüöç", "iisguocisguoc")
nrm = lambda s: re.sub(r"[^a-z]", "", s.translate(TRL).lower())
ad2kod = {nrm(a): k_ for k_, a in d.il.items()}; ad2kod["afyon"] = ad2kod[nrm("Afyonkarahisar")]
geo = {ad2kod[nrm(f["properties"]["name"])]: shape(f["geometry"]).buffer(0) for f in g["features"]}
assert len(geo) == 81, len(geo)
kod = list(d.index); n = 81
W = np.zeros((n, n))
for a in range(n):
    for b in range(a + 1, n):
        if geo[kod[a]].buffer(0.01).intersects(geo[kod[b]]): W[a, b] = W[b, a] = 1
assert (W.sum(1) > 0).all()
Wr = W / W.sum(1, keepdims=True)
def moran(y, perm=9999):
    z = (y - y.mean()) / y.std(); I = float(z @ Wr @ z / n)
    P = np.array([(zp := R.permutation(z)) @ Wr @ zp / n for _ in range(perm)])
    return I, float((np.sum(P >= I) + 1) / (perm + 1)), float(-1 / (n - 1))
def lisa(y, perm=9999):
    z = (y - y.mean()) / y.std(); lag = Wr @ z; Ii = z * lag; p = np.zeros(n)
    for i in range(n):
        others = np.delete(np.arange(n), i); k_ = int(W[i].sum())
        sims = np.array([z[R.choice(others, k_, replace=False)].mean() for _ in range(perm)]) * z[i]
        p[i] = (np.sum(np.abs(sims) >= abs(Ii[i])) + 1) / (perm + 1)
    q = np.where(z > 0, np.where(lag > 0, "YY", "YD"), np.where(lag > 0, "DY", "DD"))
    return [{"kod": kod[i], "il": d.il.iloc[i], "z": float(z[i]), "lag": float(lag[i]), "I": float(Ii[i]), "p": float(p[i]), "tip": str(q[i]) if p[i] < .05 else "ns"} for i in range(n)]
GOS = OZ + ["bke"]
mor = {c: dict(zip(("I", "p", "beklenen"), moran(d[c].values))) for c in GOS}
L = {c: lisa(d[c].values) for c in ("ln_kb", "dogurganlik", "medyan_yas")}
prof = d.assign(kume=lab).groupby("kume").agg({**{c: "median" for c in OZ + ["kb_gsyh", "yogunluk", "bke"]}, "nufus": "sum", "il": list})
out = {"ozellik": OZ, "pca_aciklanan": pca.explained_variance_ratio_.round(4).tolist(),
       "pca_yuk": {c: pca.components_[:2, j].round(3).tolist() for j, c in enumerate(OZ)},
       "pc": {kod[i]: pc[i, :2].round(3).tolist() for i in range(n)},
       "silhouette": sil, "k": k, "ari_ward": float(ari), "kararlilik": float(ko),
       "kume": {kod[i]: int(lab[i]) for i in range(n)},
       "profil": {int(c): {**{kk: (float(v) if not isinstance(v, list) else v) for kk, v in r.items()}} for c, r in prof.iterrows()},
       "komsu_ort": float(W.sum(1).mean()), "komsu_min": int(W.sum(1).min()), "komsu_max": int(W.sum(1).max()),
       "moran": mor, "lisa": L, "il": d.il.to_dict(),
       "deger": d[OZ + ["kb_gsyh", "yogunluk", "nufus", "bke"]].round(4).to_dict(orient="index")}
json.dump(out, open(C / "analiz.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
np.save(C / "komsuluk.npy", W)
print("sil", {k_: round(v, 3) for k_, v in sil.items()}, "ari", round(ari, 3), "kararlilik", round(ko, 3), "pca", pca.explained_variance_ratio_[:3].round(3))
print("komsu", W.sum(1).mean(), W.sum(1).min(), W.sum(1).max())
for c, r in prof.iterrows(): print(c, len(r.il), round(r.kb_gsyh), r.dogurganlik, r.medyan_yas, r.tarim_pay, r.sanayi_pay, r.il[:12])
for c, m in mor.items(): print(c, round(m["I"], 3), m["p"])
for c, l in L.items(): import collections; print(c, collections.Counter(x["tip"] for x in l), [x["il"] for x in l if x["tip"] == "YY"], [x["il"] for x in l if x["tip"] == "DD"][:15])
