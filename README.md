# ATFC Edition • LMB launcher

ATFC bağımsız launcher arayüzü, introlar, kişisel mod katmanı ve otomatik güncelleme kanalı. LMB motorunun geliştiricisi değiliz; resmî LMB dağıtımını olduğu gibi kullanıyoruz.

## Kurulum / güncelleme

- Temiz kurulumda Releases içindeki **ATFC-Full-<LMB>-R<revizyon>.zip** tam port paketini çıkarıp larp-launcher.exe çalıştır; oyun verileri ayrı. Kişisel medya dahil değildir.
- [Releases](https://github.com/Tolgahandmr/ATFC-Edition/releases/latest) içinden **ATFC-Setup.exe** çalıştır. Bir üst klasör seç. Setup son doğrulanmış ATFC sürümünü ve onun resmî LMB tam paketini indirir, SHA-256 kontrolünden geçirir ve yeni ATFC-Edition klasörünü oluşturur. Oyunun kendi verileri dahil değildir. Bu imzasız Windows x64 programıdır; güvenlik denetimlerini kapatma.
- Mevcut ATFC kurulumu: launcher ayarları değiştirmeden tek tıkla LMB ve ATFC sürümünü birleştirir. Ana sayfada **Güncelle**; eski sürümü atlamış olsan da tam paketi indirir. ATFC revizyonu LMB değişmeden de yükseltilebilir. Oyun açıksa güncelleme engellenir. İşlem eski dosyaları yedekler; Araçlar'da geri alma seçeneği bulunur.
- Kişisel kurulum: kullanıcının izinli medya ve yama dosyaları ayrı `ATFC-personal.zip` olarak Setup yanında yer alabilir. Mevcut LMB kökünü seçerek, ya da temiz kurulum üst klasörünü seçerek içeri aktar. Paket **sadece belirtilen motor sürümüne** kurulabilir. Mevcut kişiselleştirilmiş radyo müzikleri/ayarları ve intro korunur. Değiştirilen dosyalar `ATFC-backups/personal-*/` içine yedeklenir. Launcher ana sayfasındaki **TR Kur / TR Kaldır** ve **MFG Kur / MFG Kaldır** isteğe bağlıdır. TR için Calypso V3 orijinal ZIP/EXE dosyasını seç; MFG isteğe bağlı olarak resmi kaynağından doğrulanarak indirilir. TR dosyaları `bin/winmm.dll` (Calypso proxy), `bin/CalypsoTR.dll`, `bin/CalypsoCeviri.bin`, `bin/CalypsoTRFont.gfx`; MFG ayrı `bin/mfg/MFGUnlocker.dll`.
- **TR ve kişisel medya halka açık pakette bulunmaz**: Calypso ekibinin ve müzik/diğer üçüncü taraf dosyalarının yeniden dağıtım izni doğrulandıktan sonra ayrı izinli bileşen dağıtımı eklenebilir. Kullanıcı bunları yerel olarak sağlayabilir. Sürüm güncellemeleri yerel bileşenleri silmez, ancak oyunda uyumluluğunu garanti etmez.

## Otomasyon / geliştirme

- `revision.txt`: yeni ATFC özelliğinde sayı artırılır. GitHub'da `v8.<LMB patch>.<ATFC revizyon>` bağımsız birleşik sürüm kimliğidir. Örn. `v8.1.3` = LMB 0.8.1 / ATFC R3.
- `brand.py`: ATFC görsel katmanı. `atfc.rs`: intro. `channel.rs`: indirme ve birleştirme. `personal.rs`: yerel bileşen yükleme. `stock-files.txt`: motorun onaylı dosya listesi. `apply.py`: upstream kaynağına deterministik, anchor doğrulamalı değişiklikler.
- `unified.py`: resmî LMB tam ZIP'i, SHA-256, manifest, motor şeması ve dosya listesi kontrol edilir. Yeniden dağıtılan ZIP yalnızca ATFC launcher'ı ve doğrulanmış kaynak manifestidir. İstemci motoru resmî kaynağından alır.
- Actions → ATFC • Unified release → Run workflow, rehearsal açık. Derleme, Windows self-test, tam paket kurulum/geri alma testleri, tüm launcher birim ve GUI testleri geçmeden yayın olmaz.
- Geliştirici tarafından ilk Windows oyun testi onaylandıktan sonra Settings → Secrets and variables → Actions → Variables: `ATFC_AUTOPUBLISH=yes`. Bundan sonra saatlik yoklama ve yeni sürüm için otomatik test/yayın. Değişkeni silmek otomatik yayını durdurur. GitHub saatlik çalışmanın tam zamanını garanti etmez.
- Şu an güvenli kapsam: LMB 0.8.x, v080-a cache epoch, aynı shader/config şeması, onaylı dosya listesi. Gelecekte farklı şema, yeni bileşen ya da kod mimarisi gelirse otomasyon yayınlamayı durdurur; yeni uyumluluk kuralları ve testler gerekir. Otomatik test fiziksel PC'de oyun oynama/GPU testi değildir. Kullanıcı kaydı, modları ve yapılandırması kanala yüklenmez.
- ATFC kaynak değişiklikleri GPL-3.0. Derleme kaynağı her release ile birlikte sunulur.

## Yerelde derleme
Python 3.11+, Windows x64, Rust stable MSVC, Windows SDK:
```powershell
git clone --depth 1 --branch v0.8.1 https://github.com/larp-more-better/larp-more-better.git upstream
python apply.py upstream/launcher
cd upstream/launcher
cargo build --release --locked -p larp-launcher
cargo test --locked -p larp-launcher --lib
cargo test --locked -p larp-launcher --bin larp-launcher
```

R4: Windows küçük/büyük pencere ikonu korunmuş yerel LMB-ATFC.ico dosyasından, yoksa gömülü ATFC kaynağından yüklenir. Özel EXE derlemesinde ATFC_PRIVATE_ICON ortam değişkeni tam ICO yoluna ayarlanabilir. Eski görev çubuğu sabitlemesini kaldırıp yeni EXE üzerinden yeniden sabitle.

## R5 — dengeli bellek ve Türkçe arayüz
- Ana sayfadaki **8 GB VRAM / 16 GB RAM → Uygula** tek işlemde LMB'nin desteklediği bellek profilini kaydeder: Series X temel, 85% VRAM tavanı, 3600 MiB doku akışı, düşük bellek modu, gerekli shader hazırlığı, orta gölge/yansımalar/hacimsel efekt, RR kapalı, DLSS Quality (RTX) veya FSR Quality, otomatik 2× kare üretimi. Kişisel çözünürlük, kontroller, kayıtlar ve MFG kurulum tercihi korunur. Ayar değişikliklerinden önce otomatik yedek alınır. Gerçek RAM/VRAM/FPS kazancı Windows oyun içi ölçüm ister; yeni motor ikilisi değiştirilmemiştir.
- Sekmeler arası ~360 ms yumuşak geçiş. Yerel artwork klasöründe atfc_tab_graphics.jpg, atfc_tab_display.jpg, atfc_tab_controls.jpg, atfc_tab_overlay.jpg, atfc_tab_experimental.jpg, atfc_tab_prelaunch.jpg, atfc_tab_mods.jpg, atfc_tab_tools.jpg varsa kullanılır. Yoksa özgün renkli varsayılan fonlar.
- Özel GitHub deposunda tek tık güncelleme için GitHub CLI'yi resmi kaynağından bir kez yükleyip `gh auth login` çalıştır. Launcher yalnızca ATFC deposunun doğrulanmış adreslerinde CLI kullanır; hiçbir parola veya erişim anahtarı arşive gömülmez.
