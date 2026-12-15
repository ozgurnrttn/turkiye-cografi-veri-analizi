# Veri kaynakları

## TÜİK Veri Portalı

Tablolar `kod/01_indir.py` ile https://veriportali.tuik.gov.tr sayfalarının kullandığı açık veri tarayıcısından (databrowser2.tuik.gov.tr, oturum gerektirmeyen JSON-stat uç noktası) indirildi. İndirme tarihi: 15 Aralık 2026. İl kodları İBBS-3 (NUTS-3) kodlarıdır.

| Dosya | Tablo | Kullanılan alan |
|---|---|---|
| `DF_ADNKS_T30` | İllerin yıllara göre nüfusu | 2025 nüfusu |
| `DF_ADNKS_T23` | İl ve cinsiyete göre medyan yaş | 2025, toplam |
| `DF_ADNKS_T29` | İllerin yıllık nüfus artış hızı ve nüfus yoğunluğu | 2025 |
| `DF_ADNKS_T37` | Kentsel-kırsal sınıflamaya göre nüfus | 2025, yoğun kentsel alan payı |
| `DF_DOGUM_IL_TDH_C` | İllere göre toplam doğurganlık hızı | 2025 |
| `DF_OLUM_IL_BOH_C` | İllere göre bebek ölüm hızı | 2025 |
| `DF_MUHTEMEL_EGITIM_SURE_ISCED_1_8` | İl ve cinsiyete göre okul hayat beklentisi (ISCED 1-8) | 2025, toplam |
| `DF_UH_BH_KISI_BASI` | Bölgesel kişi başına GSYH | 2025, İBBS-3, TL |
| `DF_UH_BH_PAY_SEKTOREL` | GSYH'nin sektörel payları | 2025, A3 kırılımı: tarım (A), sanayi (BTF) |
| `DF_BESERI_KALKINMA_ENDEKS` | İllere göre beşeri kalkınma endeksi | 2022, endeks değeri |

TÜİK verileri kaynak gösterilerek kullanılabilir.

## İl sınırları

`veri/tr-iller-osm.geojson`: 81 il sınırı, © OpenStreetMap katkıcıları, Open Database License (ODbL) ile. Dosyada Afyonkarahisar "Afyon" olarak geçiyor; eşleştirme kodda yapılıyor.
