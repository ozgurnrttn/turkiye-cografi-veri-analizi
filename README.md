# Türkiye Coğrafi Veri Analizi

TÜİK'in il düzeyinde yayımladığı on göstergeyle 81 ilin kümelenmesi ve mekânsal öbeklenmenin Moran's I ve LISA ile ölçülmesi.
Site sayfası: https://ozgurnurettinozturk.com/turkiye-cografi-veri-analizi

<!-- ozet -->
## Özet

| | |
|---|---|
| **Sorun** | Türkiye'yi tek bir ortalamayla anlatmak zor: İstanbul'da kişi başına GSYH Şanlıurfa'nın 4,3 katı. Hangi iller birbirine benziyor ve bu benzerlik haritada öbekleniyor mu? |
| **Yaklaşım** | TÜİK'in 2025 il verisinden on göstergeyi programla çektim, illeri K-means ile kümeledim ve öbeklenmeyi Moran's I ile yerel LISA testleriyle ölçtüm. |
| **Bulgu** | 81 il beş ekonomik-demografik profile ayrılıyor ve profiller haritada rastgele dağılmıyor: bütün göstergelerde Moran's I anlamlı. Gelirde batıda 12 illik bir sıcak kuşak, doğuda 14 illik kesintisiz bir soğuk blok var. |
| **Önerilen aksiyon** | Bölgesel politikada iller tek tek değil komşularıyla birlikte ele alınmalı: destek programları il sınırına değil, doğudaki soğuk blok gibi bölgesel öbeklere göre tasarlanmalı. |
<!-- /ozet -->

## Rapor ne yapıyor?

- TÜİK Veri Portalı'nın açık veri tarayıcısından on tabloyu programla indirir (JSON-stat) ve 81 il × 13 sütunluk tek tabloya indirir.
- Ekonomi, demografi, sağlık, eğitim ve kentleşmeden on göstergeyi standartlaştırır. Çarpık dağılan kişi başına GSYH ile nüfus yoğunluğunun logaritması alınır.
- K-means ile illeri beş kümeye ayırır. Kümelerin sağlamlığını Ward hiyerarşik kümelemesiyle uyum ve 200 bootstrap örneklemiyle sınar.
- Temel bileşenler analiziyle göstergelerin iki eksene nasıl toplandığını gösterir.
- OpenStreetMap il sınırlarından komşuluk matrisi (ortak sınır) kurar. Her gösterge için global Moran's I'yı, kişi başına GSYH ve doğurganlık için yerel Moran'ı (LISA) hesaplar. Anlamlılık 9.999 permütasyonla, kütüphane kullanmadan numpy ile test edilir.

## Öne çıkan bulgular

- İstatistik olarak en net ayrım iki kümede (siluet 0,317): batı ve doğu. Yorum için seçilen beş kümede siluet 0,230, Ward ile düzeltilmiş Rand 0,60, bootstrap kararlılığı %69.
- **Sanayi ve hizmet merkezleri** (18 il) Türkiye nüfusunun yarısını taşıyor. **Genç ve hızlı doğuran doğu** (10 il) kümesinde medyan yaş 25,6, doğurganlık 2,05. **Seyrek ve küçülen iller** (7 il) hep nüfus kaybediyor.
- İlk iki temel bileşen varyansın %72'sini açıklıyor: bir kalkınma ekseni (%41) ve bir yoğunlaşma ekseni (%31).
- On bir göstergenin hepsinde Moran's I pozitif ve anlamlı (p < 0,001). En güçlü öbeklenme medyan yaşta (0,80) ve doğurganlıkta (0,72); kişi başına GSYH 0,68.
- Kişi başına GSYH'de 12 il yüksek–yüksek, 14 il düşük–düşük öbeğinde. Doğurganlıkta 13 ilin yüksek–yüksek öbeği var, düşük–düşük öbek yok.

| Gösterge | Moran's I |
|---|---|
| Medyan yaş | 0,80 |
| Doğurganlık hızı | 0,72 |
| Kişi başına GSYH (log) | 0,68 |
| Beşeri kalkınma endeksi | 0,61 |
| Sanayinin GSYH payı | 0,55 |
| Okul hayat beklentisi | 0,49 |
| Nüfus yoğunluğu (log) | 0,48 |
| Nüfus artış hızı | 0,46 |
| Bebek ölüm hızı | 0,40 |
| Tarımın GSYH payı | 0,31 |
| Yoğun kentte yaşayan nüfus payı | 0,29 |

## Çalıştırma

```bash
pip install -r requirements.txt
cd kod
python 01_indir.py     # TÜİK'ten veri/tuik/*.json (depoda hazır, tekrar indirmek isteğe bağlı)
python 02_hazirla.py   # cikti/iller.csv
python 03_analiz.py    # kümeleme, PCA, komşuluk, Moran's I, LISA -> cikti/analiz.json
python 04_grafik.py    # SVG haritalar -> cikti/grafik.json
python 05_rapor.py     # rapor.html
```

Bütün rastgele adımlar sabit tohumla çalışır; aynı veriyle `analiz.json` birebir aynı çıkar.

## Dosyalar

- `rapor.html`: tek dosyalık, çevrimdışı çalışan rapor.
- `cikti/iller.csv`: 81 il ve göstergeler.
- `cikti/analiz.json`: küme atamaları, profiller, PCA, Moran's I ve LISA sonuçları.
- `cikti/komsuluk.npy`: 81×81 komşuluk matrisi.
- `VERI.md`: kaynaklar, tablolar ve lisanslar.

## Sınırlar

Göstergeler 2025'e, beşeri kalkınma endeksi 2022'ye ait. Kişi başına GSYH cari fiyatlarla; iller arası fiyat farkı düzeltilmedi. Komşuluk kara sınırıyla tanımlı, deniz bağlantıları sayılmadı.
