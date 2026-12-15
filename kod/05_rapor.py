"""Tek dosyalik, cevrimdisi rapor -> rapor.html"""
from pathlib import Path
from _govde import govde
K = Path(__file__).resolve().parents[1]; css = (K / "kod" / "stil.css").read_text(encoding="utf8")
css += "\n.cog-legend{list-style:none;margin:10px 0 0;padding:0;display:flex;flex-wrap:wrap;gap:6px 18px;font-size:.85rem;color:var(--tx2)}.cog-legend li{display:flex;align-items:center;gap:7px;margin:0}.cog-legend i{width:12px;height:12px;border-radius:3px}"
g = govde("tr").replace('href="turkiye-ekonomik-haritasi-2025"', 'href="https://ozgurnurettinozturk.com/turkiye-ekonomik-haritasi-2025"')
html = f'''<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Türkiye Coğrafi Veri Analizi — 81 il, beş Türkiye</title><style>{css}</style></head><body>
<header class="ust"><div class="ic"><p class="etiket">Python · Mekânsal istatistik · 81 il</p><h1>Türkiye Coğrafi Veri Analizi</h1>
<p>Ekonomi ve demografiyle 81 il, beş Türkiye. Özgür Nurettin Öztürk · 17 Aralık 2026</p></div></header>
<main>{g}</main>
<footer>Kaynaklar: TÜİK Veri Portalı, il düzeyinde göstergeler (2025; beşeri kalkınma endeksi 2022); il sınırları © OpenStreetMap katkıcıları (ODbL).
Bu rapor <code>kod/01_indir.py → 05_rapor.py</code> ile yeniden üretilir.</footer></body></html>'''
(K / "rapor.html").write_text(html, encoding="utf8"); print(len(html))
