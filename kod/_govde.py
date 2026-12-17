"""Rapor ve site sayfasi icin ortak govde (TR / EN). Rakamlar cikti/*.json'dan."""
import json
from pathlib import Path
K = Path(__file__).resolve().parents[1]
A = json.load(open(K / "cikti" / "analiz.json", encoding="utf8")); G = json.load(open(K / "cikti" / "grafik.json", encoding="utf8"))
def tr(x, n=1): return f"{x:,.{n}f}".replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")
def en(x, n=1): return f"{x:,.{n}f}".replace("-", "−")
P = {int(c): p for c, p in A["profil"].items()}; M = A["moran"]; D = A["deger"]; KAD = G["kume_ad"]
LK = {t: sum(x["tip"] == t for x in A["lisa"]["ln_kb"]) for t in ("YY", "DD", "ns")}
LT = {t: sum(x["tip"] == t for x in A["lisa"]["dogurganlik"]) for t in ("YY", "DD", "ns")}
YY = [x["il"] for x in A["lisa"]["ln_kb"] if x["tip"] == "YY"]; DD = [x["il"] for x in A["lisa"]["ln_kb"] if x["tip"] == "DD"]
pc = A["pca_aciklanan"]; S = A["silhouette"]
ist, urf = D["TR100"], D["TRC21"]
def fig(b, svg): return f'<figure class="post-visual"><figcaption class="post-visual-title">{b}</figcaption><div class="cog-chart">{svg}</div></figure>'
def govde(dil):
    g = G[dil]; T = dil == "tr"; f = tr if T else en; p = (lambda x, n=1: "%" + tr(x, n)) if T else (lambda x, n=1: en(x, n) + "%")
    sira = [0, 4, 2, 3, 1]
    hd = (["Küme", "İl", "Nüfus (milyon)", "Kişi başına GSYH (bin TL)", "Medyan yaş", "Doğurganlık", "Tarım payı", "Sanayi payı"] if T else
          ["Cluster", "Provinces", "Population (m)", "GDP per capita (TL '000)", "Median age", "Fertility", "Agriculture share", "Industry share"])
    rows = "".join(f'<tr><th scope="row">{KAD[dil][c]}</th><td>{len(P[c]["il"])}</td><td>{f(P[c]["nufus"]/1e6)}</td><td>{f(P[c]["kb_gsyh"]/1e3,0)}</td><td>{f(P[c]["medyan_yas"])}</td><td>{f(P[c]["dogurganlik"],2)}</td><td>{p(P[c]["tarim_pay"])}</td><td>{p(P[c]["sanayi_pay"])}</td></tr>' for c in sira)
    tablo = f'<div class="table-wrap"><table class="sg-num"><thead><tr>{"".join(f"<th scope=col>{h}</th>" for h in hd)}</tr></thead><tbody>{rows}</tbody></table></div>'
    liste = "".join(f'<li><strong>{KAD[dil][c]}</strong> ({len(P[c]["il"])}): {", ".join(P[c]["il"])}</li>' for c in sira)
    if T: return f'''
<p id="giris">Türkiye'yi tek bir ortalamayla anlatmak zor: İstanbul'da kişi başına GSYH Şanlıurfa'nın {f(ist["kb_gsyh"]/urf["kb_gsyh"])} katı, Şanlıurfa'da medyan yaş İstanbul'dan {f(ist["medyan_yas"]-urf["medyan_yas"])} yıl genç. Bu projede 81 ili TÜİK'in il düzeyinde yayımladığı on gösterge ile karşılaştırdım, benzer illeri kümeledim ve bu farkların haritada nasıl öbeklendiğini mekânsal istatistikle ölçtüm.</p>
<div class="stat-grid">
<div class="stat-item"><strong>5 küme</strong><span>Ekonomi ve demografiye göre birbirine benzeyen il grupları</span></div>
<div class="stat-item"><strong>{f(M["medyan_yas"]["I"],2)}</strong><span>Medyan yaşta Moran's I: komşu iller birbirine çok benziyor</span></div>
<div class="stat-item"><strong>{LK["YY"]} + {LK["DD"]}</strong><span>Gelirde anlamlı sıcak ve soğuk nokta ili</span></div>
<div class="stat-item"><strong>{f(ist["kb_gsyh"]/urf["kb_gsyh"])}×</strong><span>İstanbul ile Şanlıurfa arasındaki kişi başına GSYH farkı</span></div>
</div>
<h2 id="veri">Veri ve göstergeler</h2>
<p>Bütün göstergeler TÜİK'in yeni veri portalının açık veri tarayıcısından, il düzeyinde (İBBS-3) ve programla çekildi. On göstergenin hepsi <strong>2025</strong> yılına ait:</p>
<ul>
<li><strong>Ekonomi:</strong> kişi başına GSYH (cari fiyatlarla, TL), tarımın ve sanayinin GSYH içindeki payı.</li>
<li><strong>Demografi:</strong> medyan yaş, toplam doğurganlık hızı, yıllık nüfus artış hızı (binde), nüfus yoğunluğu.</li>
<li><strong>Yaşam ve eğitim:</strong> bebek ölüm hızı (binde), okul hayat beklentisi (ilkokuldan yükseköğretime, yıl).</li>
<li><strong>Kentleşme:</strong> Eurostat'ın kentsel-kırsal sınıflamasına göre yoğun kentsel alanda yaşayan nüfusun payı.</li>
</ul>
<p>Kişi başına GSYH ve nüfus yoğunluğu çok çarpık dağıldığı için logaritmaları alındı; sonra on göstergenin hepsi standartlaştırıldı. 2022 tarihli beşeri kalkınma endeksi kümelemeye girmedi; sonuçları kontrol etmek için yanında tutuldu. İl sınırları OpenStreetMap'ten.</p>
<h2 id="kume">Beş Türkiye: il kümeleri</h2>
<p>K-means ile 2'den 8'e kadar küme sayılarını denedim. Siluet skoru en yüksek iki kümede ({f(S["2"],3)}): Türkiye'nin en keskin ayrımı batı ile doğu arasında. Ama iki küme çok kaba; beş kümede siluet {f(S["5"],3)}'a iniyor, buna karşılık her küme ayrı bir hikâye anlatıyor. Beş kümeyi seçtim ve sağlamlığını iki yolla sınadım: Ward hiyerarşik kümelemesiyle uyum (düzeltilmiş Rand {f(A["ari_ward"],2)}) ve 200 bootstrap örnekleminde aynı kümedeki il çiftlerinin birlikte kalma oranı ({p(A["kararlilik"]*100,0)}).</p>
{fig("81 il, beş küme", g["kume"])}
{tablo}
<p class="sg-note">Tablodaki değerler küme medyanı; nüfus küme toplamı.</p>
<p><strong>Sanayi ve hizmet merkezleri</strong> Türkiye nüfusunun yarısını taşıyor: kişi başına GSYH'nin en yüksek, tarımın en küçük olduğu Marmara, Ankara, İzmir ve Antalya çevresi. <strong>Güneydoğu'nun büyüyen şehirleri</strong> (Gaziantep, Adana, Diyarbakır…) sanayi payı yüksek ama gelir düşük, nüfusu hızla artan genç iller. <strong>Genç ve hızlı doğuran doğu</strong> kümesinde medyan yaş {f(P[1]["medyan_yas"])}, doğurganlık {f(P[1]["dogurganlik"],2)}; ama on ilin yedisi nüfus kaybediyor; yüksek doğurganlığa rağmen küçülme, ancak dışarıya göçle açıklanabilir. <strong>Seyrek ve küçülen iller</strong> yedi ilden oluşuyor: altısında yoğun kentsel alan yok ve yedisi de nüfus kaybediyor. Geriye kalan 37 il, Türkiye ortalamasına en yakın ama yaşlanan Anadolu.</p>
<ul>{liste}</ul>
<p>Kümeler, kümelemeye girmeyen beşeri kalkınma endeksiyle de tutarlı: medyan endeks sanayi merkezlerinde {f(P[0]["bke"],2)}, doğu kümesinde {f(P[1]["bke"],2)}.</p>
<h2 id="pca">İki eksen her şeyi özetliyor</h2>
<p>Temel bileşenler analizi on göstergenin varyansının <strong>{p((pc[0]+pc[1])*100,0)}</strong>'ini iki eksende topluyor. Birinci eksen ({p(pc[0]*100,0)}) bir kalkınma ekseni: gelir, medyan yaş ve okul hayat beklentisi bir yönde, doğurganlık, bebek ölümü ve tarım payı öbür yönde. İkinci eksen ({p(pc[1]*100,0)}) yoğunlaşma ekseni: nüfus artışı, yoğunluk ve kentleşme. Güneydoğu'nun büyüyen şehirlerini doğudaki kümeden ayıran bu ikinci eksen.</p>
<h2 id="moran">Komşu iller birbirine benziyor mu?</h2>
<p>Kümeleme illerin haritadaki yerini bilmiyor; buna rağmen kümeler haritada bitişik bloklar oluşturuyor. Bunu ölçmek için Moran's I hesapladım: komşu illerin (ortak sınırı olan iller; il başına ortalama {f(A["komsu_ort"])} komşu) değerleri birbirine benziyorsa I pozitif ve büyük çıkar, rastgele dağılımda beklenen değer {f(M["ln_kb"]["beklenen"],3)}.</p>
{fig("Moran's I: göstergelerin mekânsal öbeklenmesi", g["moran"])}
<p>On bir göstergenin hepsinde I pozitif ve 9.999 rastgele permütasyonun hiçbiri gözlenen değere ulaşmadı (p &lt; 0,001). En güçlü öbeklenme <strong>medyan yaşta ({f(M["medyan_yas"]["I"],2)})</strong> ve doğurganlıkta ({f(M["dogurganlik"]["I"],2)}); kişi başına GSYH {f(M["ln_kb"]["I"],2)} ile üçüncü. Demografi, ekonomiden daha &ldquo;coğrafi&rdquo;. En zayıf öbeklenme yoğun kentte yaşayan nüfus payında ({f(M["kent_pay"]["I"],2)}): büyük kentler komşularından ayrışan adalar gibi.</p>
<h2 id="lisa">Sıcak ve soğuk noktalar</h2>
<p>Moran's I tek bir sayı verir; yerel Moran (LISA) her il için ayrı test yapar. Kişi başına GSYH'de <strong>{LK["YY"]} il yüksek–yüksek</strong> (kendisi ve komşuları zengin), <strong>{LK["DD"]} il düşük–düşük</strong> öbeğinde; {LK["ns"]} ilde anlamlı bir yerel öbek yok.</p>
{fig("Kişi başına GSYH: yerel öbekler (LISA, p &lt; 0,05)", g["lisa"])}
<p>Yüksek–yüksek öbek Marmara'dan İç Anadolu'ya uzanan kuşak: {", ".join(YY)}. Düşük–düşük öbek doğu ve güneydoğuda kesintisiz bir blok: {", ".join(DD)}. Konya sınırda bir üye: kendi geliri log ölçekte ortalamanın hemen üstünde, öbeğe asıl zengin komşuları sayesinde giriyor; ham değerle hesaplanınca “kendisi düşük, komşuları yüksek” grubuna geçiyor. Doğurganlıkta {LT["YY"]} ilin yüksek–yüksek öbeği var. Bu testte düşük–düşük öbek çıkmıyor; ancak GeoDa ve PySAL'ın varsayılan tek yönlü testinde Karadeniz'den İç Anadolu'nun kuzeyine uzanan 15 illik bir düşük–düşük kuşak beliriyor: Zonguldak, Bartın, Karabük, Kastamonu, Çankırı, Çorum, Bolu, Yozgat, Kırıkkale, Trabzon, Ordu, Tekirdağ, Balıkesir, Manisa, Afyonkarahisar. Doğudaki yüksek doğurganlık öbeği iki testte de aynı.</p>
{fig("Doğurganlık: yerel öbekler (LISA, p &lt; 0,05)", g["lisa_tdh"])}
<h2 id="sinirlar">Sınırlar</h2>
<ul>
<li><strong>Yıllar aynı değil.</strong> Göstergeler 2025'e ait; beşeri kalkınma endeksi 2022. Kümeleme yalnızca 2025 göstergeleriyle yapıldı.</li>
<li><strong>Kişi başına GSYH cari fiyatlarla.</strong> İller arası fiyat farkı düzeltilmedi.</li>
<li><strong>Komşuluk sınırla tanımlı.</strong> Deniz aşırı bağlantılar (İstanbul–Yalova gibi) sayılmadı; Kilis'in tek komşusu Gaziantep.</li>
<li><strong>LISA testi temkinli.</strong> İki yönlü permütasyon testi (9.999 permütasyon) kullanıldı, çoklu karşılaştırma düzeltmesi yapılmadı. Yaygın yazılımların tek yönlü testinde öbekler büyüyor: kişi başına GSYH'de 15 yüksek–yüksek ve 16 düşük–düşük il, doğurganlıkta ayrıca 15 illik bir düşük–düşük kuşak.</li>
<li><strong>Küme sayısı bir tercih.</strong> İstatistik en net ayrımı iki kümede veriyor; beş küme yorum için seçildi ve kararlılığı raporlandı.</li>
</ul>
<h2 id="sonuc">Sonuç</h2>
<p>On gösterge ve 81 il, Türkiye'nin beş farklı ekonomik-demografik profile ayrıldığını gösteriyor ve bu profiller haritada rastgele dağılmıyor. Demografi ekonomiden daha güçlü öbekleniyor; gelirde ise batıda bir sıcak kuşak, doğuda kesintisiz bir soğuk blok var. Bölgesel politika için anlamı açık: iller tek tek değil, komşularıyla birlikte değerlendirilmeli.</p>
<p>Teslimat tek dosyalık, çevrimdışı çalışan bir HTML rapor ve TÜİK'ten veriyi çekmekten haritayı çizmeye kadar beş Python betiği. 2025 il GSYH verisinin ayrıntısı için <a href="turkiye-ekonomik-haritasi-2025">Türkiye'nin ekonomik haritası</a> yazısına bakılabilir.</p>
'''
    return f'''
<p id="en-intro">Türkiye is hard to describe with a single average: GDP per capita in İstanbul is {f(ist["kb_gsyh"]/urf["kb_gsyh"])} times that of Şanlıurfa, while Şanlıurfa's median age is {f(ist["medyan_yas"]-urf["medyan_yas"])} years younger. In this project I compared all 81 provinces on ten province-level indicators published by TurkStat, clustered similar provinces and used spatial statistics to measure how these differences cluster on the map.</p>
<div class="stat-grid">
<div class="stat-item"><strong>5 clusters</strong><span>Groups of provinces alike in economy and demography</span></div>
<div class="stat-item"><strong>{f(M["medyan_yas"]["I"],2)}</strong><span>Moran's I for median age: neighbours are strikingly alike</span></div>
<div class="stat-item"><strong>{LK["YY"]} + {LK["DD"]}</strong><span>Significant income hot-spot and cold-spot provinces</span></div>
<div class="stat-item"><strong>{f(ist["kb_gsyh"]/urf["kb_gsyh"])}×</strong><span>GDP per capita gap between İstanbul and Şanlıurfa</span></div>
</div>
<h2 id="en-data">Data and indicators</h2>
<p>All indicators were pulled programmatically, at province level (NUTS-3), from the open data browser of TurkStat's new data portal. All ten refer to <strong>2025</strong>:</p>
<ul>
<li><strong>Economy:</strong> GDP per capita (current prices, TL), agriculture's and industry's share of GDP.</li>
<li><strong>Demography:</strong> median age, total fertility rate, annual population growth (per thousand), population density.</li>
<li><strong>Health and education:</strong> infant mortality (per thousand), school life expectancy (primary to tertiary, years).</li>
<li><strong>Urbanisation:</strong> share of population living in densely populated areas under Eurostat's degree of urbanisation.</li>
</ul>
<p>GDP per capita and density are heavily skewed, so I used their logarithms and then standardised all ten. The 2022 human development index was kept out of the clustering and used only as a check. Province boundaries come from OpenStreetMap.</p>
<h2 id="en-clusters">Five Türkiyes: province clusters</h2>
<p>I ran K-means for 2 to 8 clusters. The silhouette score peaks at two clusters ({f(S["2"],3)}): Türkiye's sharpest divide is west versus east. But two clusters are too coarse; at five the silhouette falls to {f(S["5"],3)} while each cluster tells a distinct story. I chose five and tested robustness two ways: agreement with Ward hierarchical clustering (adjusted Rand {f(A["ari_ward"],2)}) and the share of same-cluster province pairs that stay together across 200 bootstrap samples ({p(A["kararlilik"]*100,0)}).</p>
{fig("81 provinces, five clusters", g["kume"])}
{tablo}
<p class="sg-note">Values are cluster medians; population is the cluster total.</p>
<p><strong>Industry and service hubs</strong> hold half of Türkiye's population: the Marmara region, Ankara, İzmir and Antalya, with the highest GDP per capita and the smallest farm sector. <strong>Growing south-eastern cities</strong> (Gaziantep, Adana, Diyarbakır…) have a high industry share but low income and fast-growing, young populations. In the <strong>young, high-fertility east</strong> the median age is {f(P[1]["medyan_yas"])} and fertility {f(P[1]["dogurganlik"],2)}, yet seven of the ten are losing population; shrinking despite high fertility can only mean out-migration. The <strong>sparse, shrinking provinces</strong> are seven provinces, six of them with no densely populated area, all of them losing population. The remaining 37 form the ageing Anatolian middle, closest to the national average.</p>
<ul>{liste}</ul>
<p>The clusters also line up with the human development index, which was not used to build them: the median index is {f(P[0]["bke"],2)} in the hubs and {f(P[1]["bke"],2)} in the eastern cluster.</p>
<h2 id="en-pca">Two axes summarise it</h2>
<p>Principal component analysis packs <strong>{p((pc[0]+pc[1])*100,0)}</strong> of the variance of the ten indicators into two axes. The first ({p(pc[0]*100,0)}) is a development axis: income, median age and school life expectancy on one side, fertility, infant mortality and farm share on the other. The second ({p(pc[1]*100,0)}) is a concentration axis: population growth, density and urbanisation. It is this second axis that separates the growing south-eastern cities from the eastern cluster.</p>
<h2 id="en-moran">Are neighbouring provinces alike?</h2>
<p>The clustering knows nothing about location, yet the clusters form contiguous blocks on the map. To measure this I computed Moran's I: if neighbouring provinces (sharing a border; {f(A["komsu_ort"])} neighbours on average) have similar values, I is large and positive; under a random layout its expected value is {f(M["ln_kb"]["beklenen"],3)}.</p>
{fig("Moran's I: spatial clustering of the indicators", g["moran"])}
<p>I is positive for all eleven indicators, and none of 9,999 random permutations reached the observed value (p &lt; 0.001). Clustering is strongest for <strong>median age ({f(M["medyan_yas"]["I"],2)})</strong> and fertility ({f(M["dogurganlik"]["I"],2)}); GDP per capita is third at {f(M["ln_kb"]["I"],2)}. Demography is more &ldquo;geographic&rdquo; than the economy. The weakest is the share living in dense cities ({f(M["kent_pay"]["I"],2)}): big cities stand out from their neighbours like islands.</p>
<h2 id="en-lisa">Hot spots and cold spots</h2>
<p>Moran's I gives one number; local Moran (LISA) tests each province. For GDP per capita, <strong>{LK["YY"]} provinces are high–high</strong> (rich and surrounded by rich neighbours) and <strong>{LK["DD"]} are low–low</strong>; {LK["ns"]} show no significant local cluster.</p>
{fig("GDP per capita: local clusters (LISA, p &lt; 0.05)", g["lisa"])}
<p>The high–high cluster is a belt running from Marmara into Central Anatolia: {", ".join(YY)}. The low–low cluster is an unbroken block in the east and south-east: {", ".join(DD)}. Konya is a borderline member: its own income is just above the mean on the log scale, and it gets into the cluster mainly through its rich neighbours; on raw values it moves to the “low itself, high neighbours” group. For fertility, {LT["YY"]} provinces form a high–high cluster. This test finds no low–low cluster, but the default one-sided test in GeoDa and PySAL shows a 15-province low–low belt from the Black Sea into northern Central Anatolia: Zonguldak, Bartın, Karabük, Kastamonu, Çankırı, Çorum, Bolu, Yozgat, Kırıkkale, Trabzon, Ordu, Tekirdağ, Balıkesir, Manisa, Afyonkarahisar. The high-fertility cluster in the east is the same under both tests.</p>
{fig("Fertility: local clusters (LISA, p &lt; 0.05)", g["lisa_tdh"])}
<h2 id="en-limits">Limits</h2>
<ul>
<li><strong>Years differ.</strong> Indicators refer to 2025; the human development index to 2022. Clustering uses only the 2025 indicators.</li>
<li><strong>GDP per capita is at current prices.</strong> Price-level differences between provinces are not adjusted.</li>
<li><strong>Neighbourhood is defined by land borders.</strong> Links across the sea (İstanbul–Yalova) are ignored; Kilis has only one neighbour, Gaziantep.</li>
<li><strong>The LISA test is conservative.</strong> A two-sided permutation test (9,999 permutations) was used, with no multiple-comparison correction. The one-sided test in common software gives larger clusters: 15 high–high and 16 low–low provinces for GDP per capita, plus a 15-province low–low belt for fertility.</li>
<li><strong>The number of clusters is a choice.</strong> Statistically the cleanest split is two; five was chosen for interpretation and its stability is reported.</li>
</ul>
<h2 id="en-conclusion">Conclusion</h2>
<p>Ten indicators across 81 provinces show Türkiye splitting into five economic-demographic profiles, and these profiles are not scattered randomly on the map. Demography clusters more strongly than the economy; income has a hot belt in the west and an unbroken cold block in the east. The implication for regional policy is clear: provinces should be judged together with their neighbours, not one by one.</p>
<p>The deliverable is a single-file, offline HTML report and five Python scripts, from pulling the data from TurkStat to drawing the maps.</p>
'''
