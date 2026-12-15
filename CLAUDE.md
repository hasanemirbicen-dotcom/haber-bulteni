# haber-bulteni – kurallar

- Sayfa `python3 build.py data/daily/<YYYY-MM-DD>.json` ile üretilir. index.html'i elle düzenleme.
- `build.py` içindeki `render_internships()` fonksiyonu, Fırsat Etkinlikleri kutusunun hemen altında "Staj İlanları – İnşaat Mühendisliği" bölümünü `data/internships.json` dosyasından üretir. Bu bölümü ve fonksiyon çağrısını silme veya kaldırma.
- `data/internships.json` dosyası 3 günde bir çalışan ayrı bir staj tarama göreviyle güncellenir. Günlük bülten görevi bu dosyayı değiştirmez.
- Commit etmeden önce `__pycache__` klasörünü sil. Doğrudan `main` dalına push et (önce `git pull --rebase`).

## Fırsat Etkinlikleri – okuyucu tercihleri (2026-12-11, okuyucunun kendi isteği)
- Öncelik: başvurulup **kabul/davet mektubu** alınabilen ÖĞRENCİ etkinlikleri (vize için). Profesyonel/sektör konferanslarını ve öğrenci ücreti ~150 €'yu aşan etkinlikleri ekleme; varsa listeden çıkar.
- **Almanya ve Hollanda** öncelikli; sayfada ayrı "Öncelikli: Almanya ve Hollanda" grubunda gösterilir (`build.py` bunu `yer` alanında "Almanya"/"Hollanda" geçmesine göre yapar – `yer` alanını "Şehir, Almanya" biçiminde yaz).
- Üniversitelerde yapılan ücretsiz/ucuz etkinlikler (yaz/bahar okulları, hackathonlar, öğrenci kongreleri) tercih edilir.
- Mutlaka takip edilecek öğrenci birliği etkinlikleri: **IGSM** (IGSO – Uluslararası Jeodezi Öğrencileri Buluşması; 2027'de Polonya), **IACES** (kamplar, genel kurul, yerel komite etkinlikleri), **BEST** yaz kursları (başvuru genelde Şubat–Mart), YSEM (FIG Young Surveyors), EGEA, ESTIEM, ISPRS Student Consortium. Tarihi henüz açıklanmamış ama 2027'de yapılacağı resmi kaynakta teyitli etkinlikler `tarih: null` ile eklenebilir; her gün açıklanmış mı diye kontrol et.
- Okuyucu vizeye Şubat–Mart 2027'de başvurmak istiyor: Mart–Eylül 2027 arası etkinlikler öncelikli.
- (2026-12-15, okuyucunun isteği) Taramayı derinleştir: **tüm Avrupa**'da ara, konu yalnızca geomatik değil **çevre ve inşaat** da dahil. **Şubat–Mart 2027** etkinliklerine ağırlık ver. **Üniversitelerdeki hackathonlar** ve ücretsiz etkinlikler tercih edilir. Okuyucu çok sayıda seçenek görmek istiyor: her taramada çok sayıda sorgu çalıştır (İngilizce/Almanca/Felemenkçe), yeni çıkan 2027 edisyonlarını (TUM.ai Makeathon, TUM Science Hackathon, HackUPC, CASSINI, BEST yaz kursları (başvuru Şubat–Mart), IACES MTM/Delft International Week, Hasselt CEAD Spring School, IGSM kesin tarihleri) düzenli kontrol et.
- (2026-12-14, okuyucunun kendi isteği) Konular yalnızca geomatik olmasın: **inşaat/yapı mühendisliği, beton/yapı malzemeleri, çevre mühendisliği, su, iklim, sürdürülebilirlik, ulaşım** etkinliklerini de her gün ara ve listede dengeli tut. **Şubat 2027**'de yapılan etkinlikler okuyucu için ayrıca iyi; (45 gün kuralına uyan) Şubat etkinliklerini özellikle ara.
- 2026-12-14 taramasında Şubat 2027 için açık başvurulu uygun etkinlik bulunamadı (çoğunun başvurusu Kasım'da kapandı ya da yalnızca ortak üniversitelere açık). Ocak–Şubat 2027'de tekrar kontrol et: Bauhaus Summer School NextGen Engineers 2027 ücreti, ChargeUp 2.0 (Šibenik) 2027 çağrısı, AEGEE Summer University 2027, BEST yaz kursları çağrısı.

## Yüksek Lisans Programları – okuyucu tercihleri (2026-12-11)
- Sıralama `build.py` içinde: Almanya > Hollanda > Belçika; ülke içinde TUM Management, IELTS gerektirmeyenler, transkript uyumu yüksek olanlar önce.
- `data/programs.json` girdilerine ek alanlar: `ielts_gerekmez` (true/false/null), `ingilizce_kanit` (resmi sayfaya göre İngilizce kanıtı), `uyum` (1–5, İnşaat+Geomatik transkriptine uyum), `uyum_not`. Yeni programlarda bunları doldur.
- İşletme/ekonomi lisansı, GMAT veya ön yüksek lisans (pre-master) gerektiren, uyumu ≤2 olan programları ekleme.

## Kuzey Amerika hocaları
- `data/professors.json` dosyasındaki ABD/Kanada hocaları `render_professors()` ile sayfanın sonunda listelenir; her kartta hazır e-posta (mailto) butonu var. Bu bölümü silme. E-postaları yalnızca resmi sayfadan kopyala, asla tahmin etme.
