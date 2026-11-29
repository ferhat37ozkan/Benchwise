# Privacy and network connections

Türkçesi [aşağıda](#gizlilik-ve-ağ-bağlantıları).

Benchwise is free and open-source software under the [MIT License](LICENSE). It has no paid
edition, no account, no advertising and no telemetry.

## How releases are built

Every release is built from a tagged commit of this repository by GitHub Actions
([`.github/workflows/build.yml`](.github/workflows/build.yml)), on GitHub's machines, and attached
to a draft release that is checked before it is published. Anyone can follow the chain: each
release links to its tag, the tag to its commit, and the workflow run is public in the
[Actions](https://github.com/ferhat37ozkan/Benchwise/actions) tab. The files are not code-signed;
GitHub shows the SHA-256 of every release file, so a download can be checked against it.

## Privacy

This program will not transfer any information to other networked systems unless specifically
requested by the user or the person operating it.

The one exception is the update check described first below; it is on by default and can be
turned off under **Settings** in the program. Every network connection Benchwise can make is listed
here. None of them carries personal data, files, disk contents or a user identifier.

| When | Connects to | What is sent |
|------|-------------|--------------|
| A few seconds after the window opens (update check) | `api.github.com` | A request for the latest release of this project, with the user agent `Benchwise/<version>`. Turned off under **Settings** ("Check for a new version at start"), or with the environment variable `BENCHWISE_NO_UPDATE_CHECK=1`. |
| The user chooses to install an update | `github.com` | Download of the release's `Benchwise.exe`. |
| The user runs PC Checkup | `1.1.1.1`; a DNS lookup of `www.msftconnecttest.com` | One connection that is closed at once, to see whether the internet answers; nothing is sent. Everything else the checkup looks at is read on the computer itself. |
| The user starts the speed test | `speed.cloudflare.com` | Test data for download and upload measurement. |
| The user starts a network check | the user's own router; `1.1.1.1` and its IPv6 address; `www.msftconnecttest.com` | Ping and route tests, DNS lookups, the same connection test Windows itself uses, UPnP discovery on the local network, and a check of which management services the user's own router exposes. No other device on the network or on the internet is examined. |
| The user turns on Passage | `github.com`; `cloudflare-dns.com` | One-time download of zapret (open source, SHA-256 checked). While Passage is on, the network adapters use encrypted DNS at `1.1.1.1`. |
| An AMD RAID array is found and the user agrees | `repo.thilmera.com` | One-time download of the AMD_RC2t7 library (SHA-256 and signature checked). |

### Changes to the system

Some tools change Windows settings. They always say what they are about to do, ask for
administrator rights through the normal Windows prompt, and can be undone:

- **Passage** saves the current DNS settings of the network adapters before changing them, and
  puts them back exactly when it is switched off. When needed it installs the `BenchwisePassage`
  service, which is removed again when Passage is switched off.
- **File Recovery** makes the source disk read-only during a recovery, so nothing is written to
  it, and removes the protection afterwards. If the computer stops mid-recovery, Benchwise offers
  to remove it on the next start.
- Tools that delete files (junk files, duplicates) show what will be affected and ask for
  confirmation first.

Benchwise is a portable program. It has no installer; deleting the exe removes the program, and
its data folder is `%LOCALAPPDATA%\Benchwise`.

### Third-party components

| Component | Author | License | Used for |
|-----------|--------|---------|----------|
| [zapret](https://github.com/bol-van/zapret) | bol-van | MIT | Passage |
| [WinDivert](https://github.com/basil00/WinDivert) (part of zapret) | basil00 | LGPL-3.0 | Passage |
| [AMD_RC2t7](https://thilmera.com/en/project/AMD_RC2t7/) | Gakuto Matsumura | [the author's terms](https://thilmera.com/en/project/AMD_RC2t7/page-help-3) | Disk Health on AMD RAID |

None of them is included in Benchwise. They are downloaded only on the user's request, from their
official addresses, and checked against pinned SHA-256 values. None of them sends data anywhere.

## Intended use of the network check

The network check exists so that people can understand their own connection and check it
quickly: why the internet is slow, whether the router is reachable, whether the DNS answers can
be trusted, and whether the router leaves a management service open that it should not.

- It looks only at the computer it runs on and at that computer's own router (the default
  gateway). It never scans address ranges and never examines any other device on the network or
  on the internet.
- It only asks whether a small, fixed list of well-known management ports on the router answers,
  the same thing the router's own settings page would tell its owner. It does not try passwords,
  send exploits or change anything on the router.
- What it finds is shown to the user in plain language, with advice on how to close it in the
  router's settings.

Benchwise is not designed or intended for attacking, breaking into or testing networks and
devices that belong to others. It should be used only on networks the user owns or is allowed to
check. Responsibility for any other use lies with the person who uses it, not with this project.

## Reporting a problem

If Benchwise behaves differently from what is described here, please open an
[issue](https://github.com/ferhat37ozkan/Benchwise/issues). For a security problem, please use
[private vulnerability reporting](https://github.com/ferhat37ozkan/Benchwise/security/advisories/new)
instead.

---

# Gizlilik ve ağ bağlantıları

Benchwise, [MIT Lisansı](LICENSE) ile yayınlanan ücretsiz ve açık kaynaklı bir yazılımdır. Ücretli
sürümü, hesap zorunluluğu, reklamı ve telemetrisi yoktur.

## Sürümler nasıl derlenir

Her sürüm, bu depodaki etiketli bir commit'ten GitHub Actions ile
([`.github/workflows/build.yml`](.github/workflows/build.yml)) GitHub'ın makinelerinde derlenir ve
önce taslak bir sürüme eklenip kontrol edildikten sonra yayınlanır. Bu zinciri herkes izleyebilir:
her sürüm kendi etiketine, etiket commit'ine bağlıdır ve iş akışı çalıştırmaları
[Actions](https://github.com/ferhat37ozkan/Benchwise/actions) sekmesinde herkese açıktır. Dosyalar
kod imzalı değildir; GitHub her sürüm dosyasının SHA-256 özetini gösterir, indirilen dosya bununla
karşılaştırılabilir.

## Gizlilik

Bu program, kullanıcı ya da programı çalıştıran kişi özellikle istemedikçe başka ağ sistemlerine
hiçbir bilgi aktarmaz.

Tek istisna, aşağıda ilk sırada anlatılan güncelleme kontrolüdür; varsayılan olarak açıktır ve
programdaki **Ayarlar** bölümünden kapatılabilir. Benchwise'ın kurabileceği bütün ağ bağlantıları
burada listelenmiştir. Hiçbiri kişisel veri, dosya, disk içeriği ya da kullanıcı kimliği taşımaz.

| Ne zaman | Nereye bağlanır | Ne gönderilir |
|----------|-----------------|---------------|
| Pencere açıldıktan birkaç saniye sonra (güncelleme kontrolü) | `api.github.com` | Bu projenin son sürümünü soran bir istek; tanıtıcı olarak yalnızca `Benchwise/<sürüm>`. **Ayarlar** bölümünden ("Açılışta yeni sürüm olup olmadığını kontrol et") ya da `BENCHWISE_NO_UPDATE_CHECK=1` ortam değişkeniyle kapatılır. |
| Kullanıcı bir güncellemeyi kurmayı seçerse | `github.com` | Sürümdeki `Benchwise.exe` indirilir. |
| Kullanıcı Bilgisayar Kontrolü'nü çalıştırırsa | `1.1.1.1`; `www.msftconnecttest.com` için bir DNS sorgusu | İnternetin cevap verip vermediğini görmek için hemen kapatılan tek bir bağlantı; hiçbir şey gönderilmez. Kontrolün baktığı diğer her şey bilgisayarın kendisinden okunur. |
| Kullanıcı hız testini başlatırsa | `speed.cloudflare.com` | İndirme ve yükleme ölçümü için test verisi. |
| Kullanıcı ağ kontrolünü başlatırsa | kullanıcının kendi modemi; `1.1.1.1` ve IPv6 adresi; `www.msftconnecttest.com` | Ping ve rota testleri, DNS sorguları, Windows'un kendi kullandığı bağlantı testi, yerel ağda UPnP keşfi ve kullanıcının kendi modeminin hangi yönetim hizmetlerini açık tuttuğunun kontrolü. Ağdaki ya da internetteki başka hiçbir cihaz incelenmez. |
| Kullanıcı Geçit'i açarsa | `github.com`; `cloudflare-dns.com` | zapret bir kez indirilir (açık kaynak, SHA-256 kontrollü). Geçit açıkken ağ bağdaştırıcıları `1.1.1.1` üzerinden şifreli DNS kullanır. |
| AMD RAID dizisi bulunur ve kullanıcı onaylarsa | `repo.thilmera.com` | AMD_RC2t7 kitaplığı bir kez indirilir (SHA-256 ve imza kontrollü). |

### Sistemde yapılan değişiklikler

Bazı araçlar Windows ayarlarını değiştirir. Bu araçlar ne yapacaklarını her zaman önceden söyler,
yönetici iznini Windows'un normal penceresiyle ister ve yaptıkları geri alınabilir:

- **Geçit**, ağ bağdaştırıcılarının DNS ayarlarını değiştirmeden önce kaydeder ve kapatıldığında
  birebir geri koyar. Gerekirse `BenchwisePassage` hizmetini kurar; bu hizmet Geçit kapatılınca
  kaldırılır.
- **Dosya Kurtarma**, kurtarma sırasında kaynak diske hiçbir şey yazılmasın diye diski salt okunur
  yapar ve iş bitince bu korumayı kaldırır. Bilgisayar kurtarma ortasında kapanırsa Benchwise bir
  sonraki açılışta korumayı kaldırmayı önerir.
- Dosya silen araçlar (gereksiz dosyalar, kopya dosyalar) neyin etkileneceğini gösterir ve önce
  onay ister.

Benchwise taşınabilir bir programdır. Kurulumu yoktur; exe silinince program kaldırılmış olur.
Veri klasörü `%LOCALAPPDATA%\Benchwise`'tır.

### Üçüncü taraf bileşenler

| Bileşen | Yazar | Lisans | Kullanıldığı yer |
|---------|-------|--------|------------------|
| [zapret](https://github.com/bol-van/zapret) | bol-van | MIT | Geçit |
| [WinDivert](https://github.com/basil00/WinDivert) (zapret'in parçası) | basil00 | LGPL-3.0 | Geçit |
| [AMD_RC2t7](https://thilmera.com/en/project/AMD_RC2t7/) | Gakuto Matsumura | [yazarın koşulları](https://thilmera.com/en/project/AMD_RC2t7/page-help-3) | AMD RAID'de Disk Sağlığı |

Hiçbiri Benchwise'ın içinde değildir. Yalnızca kullanıcı isteyince, resmi adreslerinden indirilir
ve sabitlenmiş SHA-256 değerleriyle karşılaştırılır. Hiçbiri bir yere veri göndermez.

## Ağ kontrolünün kullanım amacı

Ağ kontrolü, insanların kendi bağlantılarını anlayıp hızlıca kontrol edebilmesi için vardır:
internet neden yavaş, modeme ulaşılıyor mu, DNS cevaplarına güvenilebilir mi, modem açık
bırakmaması gereken bir yönetim hizmetini açık tutuyor mu.

- Yalnızca çalıştığı bilgisayara ve o bilgisayarın kendi modemine (varsayılan ağ geçidi) bakar.
  Hiçbir zaman adres aralığı taramaz; ağdaki ya da internetteki başka hiçbir cihazı incelemez.
- Modemde yalnızca sabit ve kısa bir listedeki bilinen yönetim portlarının cevap verip vermediğini
  sorar; modemin kendi ayar sayfasının sahibine göstereceği bilginin aynısı. Şifre denemez, açık
  istismar etmez, modemde hiçbir şeyi değiştirmez.
- Bulduklarını kullanıcıya sade bir dille, modem ayarlarından nasıl kapatılacağına dair önerilerle
  birlikte gösterir.

Benchwise, başkalarına ait ağlara ve cihazlara saldırmak, izinsiz girmek ya da onları sınamak için
tasarlanmamıştır ve bu amaçla kullanılmamalıdır. Yalnızca kullanıcıya ait ya da kontrol etme izni
olan ağlarda kullanılmalıdır. Bunun dışındaki her türlü kullanımın sorumluluğu bu projeye değil,
aracı kullanan kişiye aittir.

## Sorun bildirme

Benchwise burada anlatılandan farklı davranırsa lütfen bir
[issue](https://github.com/ferhat37ozkan/Benchwise/issues) açın. Güvenlik sorunları için bunun
yerine [gizli güvenlik açığı bildirimini](https://github.com/ferhat37ozkan/Benchwise/security/advisories/new)
kullanın.
