# IdlePose.com - Benchwise

By [IdlePose.com](https://idlepose.com). A free, open-source workbench of tools for your disks, hardware and
Windows. The window shows categories as big cards (Disk, System & Memory, Battery & Power, Display & Input,
Network, Windows Repair, Cleanup & Privacy); each holds its tools. Tools that need administrator rights are
marked with a shield and ask for them only when you open one.

Every category has working tools: disk health with live temperatures next to the clock, surface scan,
speed test, imaging and partitions; a one-click PC checkup, a second-hand check
for buying or selling a used computer, system information, memory and stress tests,
crash analysis; battery and sleep; display, keyboard, mouse, audio and camera tests; network diagnosis and speed test; Windows
repair; junk files, duplicates and space analysis. The best known one, **File Recovery** (formerly
RecoveryTool), gets files back from **formatted**, **deleted** or **invisible** disks with their
**original names and folder structure**.

**Passage**, the switch at the top right, opens sites and apps that your internet provider blocks, without a VPN
([see below](#passage)).

Most of the rest of this page describes File Recovery.

[Türkçe açıklama aşağıda](#türkçe)

![Main window](docs/screenshot-main.png)

## What it does

- Lists **every disk with its partitions and unallocated space**, the way Disk Management does,
  including disks that have no drive letter, are offline, or show up as RAW.
- Recovers from a **whole disk, a single partition, or a stretch of unallocated space**. Picking
  just the partition you lost is much faster than scanning the whole disk.
- **Scans first, then lets you choose.** The scan writes nothing and lists everything it found as
  a folder tree with tick boxes. You recover what you tick, as often as you like.
- **Does not need room for everything at once.** If the destination fills up, whatever fitted is
  kept and the rest stays ticked. Move the recovered files away, or pick another folder, and carry
  on. Recovered files show a **green check mark**, files not recovered yet a **grey ring**.
- **Every scan is saved.** Close the program and come back next week: "Saved scans" opens the list
  again, with the state of every file, without scanning the disk a second time.
- **Pause and continue** at any moment. A scan that is stopped half-way continues from where it
  was, even after the program was closed.
- **Live panel** next to the main window: progress, speed with a graph, time left, what the scan
  has found so far, per-status counts, free space in the destination, the last files written.
- **Write-protects the source disk** for the duration of the recovery and removes the protection
  again when it finishes, is cancelled, or fails. The source is only ever opened for reading.
- Rebuilds the folder tree of **FAT32, exFAT and NTFS** volumes from what is still on the disk:
  after a quick format, after files were deleted, when a partition vanished from the partition
  table, or after an installer image was written over the disk by mistake. The geometry of a lost
  volume is derived from the data itself, so no boot sector is needed.
- Restores names (long and Unicode), folder structure, timestamps and attributes.
- **Tells you the truth about every file.** Each file gets a status and a SHA-256 in the report.
  Files whose space was overwritten by a new filesystem or by a written image are detected and
  marked, not silently handed over as if they were fine.
- **Repairs from identical copies**: if a damaged file has an intact twin elsewhere on the same
  disk (backup folders are common), the damaged blocks are refilled from it.
- **Troubleshooter**: explains what is wrong with a disk in plain words, fixes what software can
  fix (offline disk, leftover write protection, missing drive letter) and says clearly when
  nothing can be done.
- **Right-click a disk or partition** for the everyday operations: assign, change or remove a
  drive letter, bring a disk online or take it offline, set or clear read-only, check or repair
  the filesystem, open in Explorer, properties.
- Can work on a **disk image** instead of the disk, and can create that image first, which is the
  safe way to handle a failing disk.
- Portable: one `.exe`, nothing to install, no Python needed. English and Turkish interface.

![File Recovery](docs/screenshot-result.png)

## Download and use

1. Download `Benchwise.exe` from the Releases page and run it. Open **Disk > File Recovery**; it
   asks to restart Benchwise as administrator, because reading raw disks requires it.
2. Select the disk you lost data on, or open it and select just the partition or the unallocated
   space where the data was.
3. Press **Start scan**. Nothing is written anywhere yet. **Pause** and **Stop** are next to it; a
   stopped scan can be continued later.
4. When the scan is done the files are listed. Tick the folders and files you want (everything is
   ticked to begin with), choose a destination folder **on a different disk**, and press
   **Recover ticked files**.
5. Not enough room? Recover anyway: what fits is written and marked green, the rest stays ticked.
   Move the recovered files elsewhere or choose another folder and press the button again. You
   can also close the program and continue another day from **Saved scans**.

The total a scan reports can be larger than the disk itself: deleted files whose space was reused
and old copies of the same file each count in full. That is why you choose, instead of having to
find that much free space.

Stop using the disk you lost data on as soon as you notice the loss. Every write to it can
destroy something that was still recoverable. Do not let Windows "initialise" or "format" it.

### Which row to select

| Situation | Select |
|---|---|
| Files deleted from a drive that still works | that partition |
| Partition shows as RAW / "you need to format" | that partition |
| Drive was formatted | that partition |
| A partition disappeared; there is unallocated space where it was | the unallocated row |
| An image (ISO, installer) was written over the disk, or the layout is unknown | the whole disk |

Files that Windows can still open normally are left out by default; tick "Also copy files that
are still accessible normally" if you want them too. A partition counts as accessible only when
Windows recognises its filesystem, so a lost or RAW partition is always recovered.

### What you get

```
<destination>\
  Volume 1 - FAT32 - LABEL\              the recovered tree, exactly as it was
  Volume 1 - FAT32 - LABEL (deleted)\    files that had been deleted earlier, original paths
  Volume 1 - FAT32 - LABEL (orphaned)\   folders whose parent folder no longer exists
  Benchwise-Report\
      report.csv            every file: path, size, date, status, details, SHA-256
      needs-attention.txt   everything that is not OK
      summary.txt
```

Every recovery run writes its own report folder. A file that was ticked but did not fit is listed
as `NOT_RECOVERED` and is still waiting in the saved scan.

| Status | Meaning |
|---|---|
| `OK` | Recovered intact. |
| `REPAIRED` | Damaged blocks were refilled from a copy whose remaining blocks matched byte for byte. |
| `FILLED_FROM_TWIN` | Completely overwritten; replaced by a copy with the same name, size and timestamp (content could not be compared). |
| `UNCERTAIN` | Recovered, but integrity cannot be proven: a deleted file, a cluster layout that had to be guessed, or a file lying under a partition this tool cannot look into (`MAYBE_OVERWRITTEN`). |
| `DAMAGED` | There is evidence of corruption; the details column says what (`OVERWRITTEN:bytes/size`, `CONTENT_MISMATCH`, `ARCHIVE_CRC_ERROR`, `READ_ERROR`, …). |
| `UNSUPPORTED` | NTFS-compressed file (not implemented yet). |
| `SKIPPED` | Nothing usable was left. |

## Troubleshooter and disk operations

![Troubleshooter](docs/screenshot-troubleshooter.png)

Select a disk and press **Troubleshoot**. It looks at what Windows reports and at the disk's
reliability counters, and lists what it finds:

| Finding | What the tool offers |
|---|---|
| Disk is offline | bring it online |
| Disk is write-protected (for example after an interrupted run) | remove the protection |
| Partition has a good filesystem but no drive letter | assign one |
| Volume reported unhealthy | read-only filesystem check |
| Partition is RAW, no partition table, or unallocated space where a partition used to be | select exactly that region for recovery |
| Uncorrectable I/O errors, failing health, worn-out flash | recover with the image option; replace the disk |
| Device shows 0 bytes / "No media" | nothing: this is a hardware or firmware fault, and the tool says so |

The same operations are in the right-click menu. Two rules are built in:

- There is **no** format, initialise, delete-partition or partition-table repair. Those destroy
  data and do not belong in a recovery tool.
- **Repair filesystem** (Windows chkdsk) writes to the volume and can delete damaged files while
  fixing things. The tool warns about this every time: recover first, repair afterwards.

## What it cannot do

Be clear about these before relying on it:

- **SSDs with TRIM.** When a file is deleted or a volume is formatted on an SSD, Windows tells
  the drive to discard the data and the drive returns zeros afterwards. No software can recover
  that. USB sticks, SD cards and hard disks generally do not trim.
- **Full (non-quick) format** and **overwritten data** are gone. An image written over a disk
  destroys everything under it; what lies beyond the end of the image is still there.
- A new filesystem always overwrites the beginning of the old one's metadata. NTFS formatted over
  NTFS loses the first 256 file records; a format over FAT32/exFAT can lose the root folder's
  names. Affected folders appear under `(orphaned)` with placeholder names; their contents are
  intact.
- After FAT32 is formatted as FAT32 again the allocation table is wiped, so fragmented files
  cannot be reassembled. They are marked `UNCERTAIN` or `DAMAGED`, never `OK`.
- If the disk now holds ext4, XFS, btrfs, HFS+, APFS or similar, the tool cannot tell which
  blocks that filesystem uses. Old files under it are marked `UNCERTAIN`.
- Not supported yet: FAT12/FAT16, ReFS, BitLocker-encrypted volumes, NTFS-compressed files, RAID
  reconstruction, raw "file carving" by signature without filesystem metadata.
- Physically failing disks need a professional lab. If the disk clicks or disappears, stop.

## How it works

1. **Lock** the disk read-only (`Set-Disk -IsReadOnly`).
2. **Scan** the selected disk, partition or region once, recording where filesystem metadata
   lives: boot sectors (primary and backup), FAT directory clusters, NTFS file records, exFAT
   directory entry sets.
3. **Rebuild** each filesystem:
   - *FAT32*: every sub-directory stores its own cluster number in its `.` entry; a few
     directories are enough to solve for cluster size and data-area offset. The FAT copies are
     then located in front of the data area and the tree is walked.
   - *exFAT*: each entry set is placed by the cluster it physically sits in. Without a boot
     sector, geometry is voted from directory positions and confirmed against file signatures.
   - *NTFS*: every file record is decoded on its own and the tree is rebuilt from parent
     references, including deleted records and records left over from before a format.
4. **Map what is on the disk now**: the space the current NTFS/FAT32/exFAT filesystems occupy,
   the extent of an ISO image written to the start of the disk, and partitions holding something
   the tool cannot read. Any old file overlapping these is damaged, or possibly damaged, in
   exactly those bytes.
5. **Save the catalogue** of everything found as a scan file and **unlock** the disk. Nothing has
   been written to the destination so far.
6. For the files the user ticks, with the disk locked again: **extract** each one to the
   destination, hashing as it goes, restore timestamps and attributes, then **verify** it at
   once: read it back, test ZIP-based documents (docx/xlsx/…) by CRC, compare the content against
   the file type's signature. Its outcome is recorded in the scan file before the next file
   starts. A file that does not fit into the free space is skipped and stays pending.
7. **Repair from twins**, write the **report** of this run, **unlock** the disk. Step 6 and 7
   can be repeated for other files or another destination at any time.

## Build from source

You only need this if you want to change the code or build the exe yourself. To just use the
program, download `Benchwise.exe` from the Releases page.

### What you need

| Tool | Why | Where |
|---|---|---|
| Windows 10 or 11, 64-bit | Benchwise is a Windows program | |
| Python 3.12 | runs the source and the build | [python.org/downloads](https://www.python.org/downloads/windows/): tick **"Add python.exe to PATH"** and keep the **py launcher** |
| Git (optional) | to clone instead of downloading the zip | [git-scm.com](https://git-scm.com/download/win) |

Everything else (customtkinter, Pillow, PyInstaller) is installed by the build script into a local
`.venv` folder; nothing is installed system-wide.

### Steps

Open PowerShell and run:

```powershell
git clone https://github.com/ferhat37ozkan/Benchwise.git      # or download and unzip the source
cd Benchwise
.\build.ps1
```

If PowerShell refuses to run the script (execution policy), use:

```powershell
powershell -ExecutionPolicy Bypass -File .\build.ps1
```

`build.ps1` creates `.venv` if it is missing, installs the requirements and PyInstaller, and writes:

- `dist\Benchwise.exe` - the window (about 20 MB)
- `dist\Benchwise-cli.exe` - the command line (about 9 MB)

It prints the size and SHA-256 of both at the end. A build takes a minute or two.

### Run without building

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\python run.py            # the window; start PowerShell as administrator for disk tools
.\.venv\Scripts\python -m benchwise --help   # the command line
```

To work on the interface without touching any disk, set `$env:BENCHWISE_FAKE_DISKS = "docs\demo-disks.json"`
first: the app then shows made-up disks and refuses every disk operation.

### If something goes wrong

- **"PyInstaller failed ... is Benchwise still running?"** - close Benchwise (also the icon next to the
  clock) and run the script again; a running exe cannot be overwritten.
- **`py` is not recognised** - Python was installed without the py launcher or PATH; reinstall it with
  both options ticked.
- **The antivirus removes the new exe** - some products flag PyInstaller one-file programs on principle.
  Add an exclusion for the `dist` folder while you build.

Official releases are built the same way by GitHub Actions ([`.github/workflows/build.yml`](.github/workflows/build.yml)).
More detail - tests, the release steps, where things are in the code - is in [BUILDING.md](BUILDING.md).

### Code map

File Recovery lives in `benchwise/recovery/`; the window and the other tools in `benchwise/`.

| File | Role |
|---|---|
| `disks.py` | Disk and partition enumeration, write-protection, drive letters, filesystem check |
| `troubleshoot.py` | Turns what Windows reports about a disk into findings and suggested fixes |
| `source.py` | Read-only access to a disk, a partition window or an image; unreadable sectors become zeros and are counted |
| `scanner.py` | Single-pass metadata scan |
| `fat32.py`, `exfat.py`, `ntfs.py` | Filesystem reconstruction |
| `allocation.py` | Current partition table and what currently occupies the disk (overwrite detection) |
| `engine.py` | Pipeline: scan and catalogue; then extract, verify, repair, report for the chosen files |
| `session.py` | Saved scans (SQLite): the catalogue and what has been recovered; checkpoints of interrupted scans |
| `catalog.py` | The catalogue as a folder tree with tick boxes and per-folder counters (model of the result browser) |
| `signatures.py` | File-type signatures |
| `gui.py`, `icons.py`, `cli.py`, `i18n.py` | Interfaces, row icons and translations |

## Tests

| Test | Needs | Covers |
|---|---|---|
| `tests\test_source.py` | nothing | reading from a failing disk: bad sectors, unplugged device |
| `tests\test_troubleshoot.py` | nothing | disk layout, troubleshooter findings, translations; uses a made-up disk list |
| `tests\test_layouts.py` | nothing; more with a disk image | MBR/GPT parsing, lost partitions, single-partition recovery, an image written over a disk |
| `tests\test_session.py` | nothing; more with a disk image | pause and stop, continuing an interrupted scan, saved scans, a destination that is too small, recovering in several goes |
| `tests\test_scenarios.py` | administrator, diskpart | real filesystems in virtual disks, destroyed and recovered, checked against original hashes |

The property the scenario suite enforces: **a file reported `OK` or `REPAIRED` is byte-identical
to the original.** Results of the last full run (version 1.0.2):

| Scenario | Recovered | False `OK` |
|---|---|---|
| FAT32 → NTFS format | 96 % | 0 |
| FAT32 → FAT32 format | 96 % | 0 |
| FAT32 → exFAT format | 100 % | 0 |
| exFAT → exFAT format | 96 % | 0 |
| exFAT → NTFS format | 100 % | 0 |
| NTFS → NTFS format | 100 % | 0 |
| NTFS → exFAT format | 100 % | 0 |
| FAT32 / exFAT / NTFS deleted files | 100 % | 0 |

These are small synthetic disks with a filler that absorbs the metadata a new filesystem always
overwrites; real-world rates depend on how much was written to the disk after the loss.

Note: the scenario suite attaches and detaches virtual disks many times in a row. Run it on a
machine you can afford to reboot; a buggy storage driver can react badly to that. The application
itself never attaches virtual disks.

What has **not** been tested on real hardware yet: the disk operations in the right-click menu
and the troubleshooter's fixes (they call the standard Windows storage cmdlets), and recovery
from a multi-partition physical disk. They were developed against image files and a made-up disk
list. Reports from real disks are welcome.

## If a run is interrupted

Nothing is lost. Files are finished one at a time and recorded in the saved scan as they are
written, so after a crash the scan opens with everything up to that point marked as recovered.
A scan that did not finish continues from its last checkpoint (taken every 20 seconds) when the
same disk is scanned again. Scans live in `%LOCALAPPDATA%\Benchwise`, never on the disk
that is being recovered.

If the computer loses power or crashes mid-recovery, the source disk stays write-protected.
Benchwise remembers this (by disk serial number) and offers to remove the protection the next
time it starts with that disk connected. You can also right-click the disk and choose "Remove
read-only", run `python -m benchwise --unlock-pending`, or do it by hand in an elevated
PowerShell: `Set-Disk -Number <n> -IsReadOnly $false`.

## Contributing

Issues and pull requests are welcome. If recovery fails on your disk, the most useful report is
the output of `python tests\inspect_image.py <image>` (it prints structure counts, no file
contents). Please do not attach disk images that contain personal data.

To work on the interface without touching any disk, point `BENCHWISE_FAKE_DISKS` at
`docs\demo-disks.json`; see [BUILDING.md](BUILDING.md).

## Passage

A switch at the top right of the window (and in the menu of the Benchwise icon next to the clock) opens
sites and apps that your internet provider blocks, without a VPN and without slowing anything else down.
It works with any provider that blocks through DNS or by reading the site name in the connection, in any
country. Blocks come in two layers, and Passage answers them one at a time, stopping at the first that is
enough:

1. **Encrypted DNS.** Most blocks are DNS answers that point to the provider's warning page. Passage
   sets the connected network adapters to Cloudflare DNS (1.1.1.1) and turns on Windows' own DNS over
   HTTPS for them, so the provider can neither read nor change the answers. This works for every site and
   with every provider. Nothing is installed. If a
   network refuses encrypted DNS, plain Cloudflare DNS is used and Passage says so.
2. **Packet engine**, only if layer 1 is not enough. Where the provider also reads the site name inside
   the connection (SNI), Passage runs [zapret](https://github.com/bol-van/zapret)'s `winws` as the Windows
   service `BenchwisePassage`. It reshapes only the packets of the affected sites (fake and split packets)
   so the provider's filter cannot match them, voice chat included. Several presets are tried in turn
   and the first that gets through is kept; they were tuned on providers in Türkiye, so with other
   providers one of them may or may not get through. zapret is downloaded once, on demand, from its
   official GitHub release (SHA-256 checked) into `%ProgramData%\Benchwise\Passage`, which standard users
   can read but not change, because the service runs as SYSTEM.

- **Stays on** after a restart (adapter settings and an automatic service); Benchwise starts next to the
  clock at sign-in.
- **Repairs itself without asking again.** Switching Passage on also registers a small Windows task
  (`Benchwise Passage`, runs as SYSTEM) that checks at start-up, whenever a network connects and every
  15 minutes: a network adapter that is not using Cloudflare (a new one is remembered first, so switching
  off puts its own settings back) is switched over, and a stopped or removed service is started again.
  It changes nothing when all is well. The task runs a script from the locked-down Passage folder, never
  Benchwise.exe itself. Next to the clock, Benchwise also checks once a minute (only reading); a problem
  seen twice in a row shows "Problem found, fixing" and is fixed through that task, with no UAC prompt
  and nothing interrupting a game. Only when the task cannot fix it does Benchwise ask for
  administrator rights once, and never while a full-screen game is running. "Fix Passage" in the tray
  menu does the same with one click.
- **Switching it off puts everything back**: the previous DNS settings of every adapter are restored
  exactly and the service is removed. Programs that were already open may keep their existing
  connection until they are restarted.
- **Its own icon next to the clock** in the shape of the connection (Wi-Fi or Ethernet): grey off, orange
  while switching, green on. Right-click it to switch. Click the name "Passage" in the window to hide it.
- **Command line**: `Benchwise-cli.exe --hideme` switches it on (administrator terminal), `--hideme off`
  switches it off, `--hideme status` prints the state and any problem, `--hideme repair` fixes it.
  `Benchwise.exe --hideme` does the same without a window and asks for administrator rights once.
- Changing network settings needs administrator rights; Benchwise asks with one UAC prompt.

The approach builds on [GoodbyeDPI](https://github.com/ValdikSS/GoodbyeDPI),
[GoodbyeDPI-Turkey](https://github.com/cagritaskn/GoodbyeDPI-Turkey) and
[SplitWire-Turkey](https://github.com/cagritaskn/SplitWire-Turkey). Third-party components and their
licences: zapret (MIT), WinDivert (LGPL-3.0), cygwin1.dll (LGPL-3.0); they are downloaded unchanged
from their publishers and are not part of Benchwise. Use Passage in line with the laws that apply to you.

## Updates, privacy and contact

- **Look.** Light (the default) or dark, under **Settings** at the top right; both have the same layout.
  The choice is kept across updates.
- **Updates.** A few seconds after the window opens, Benchwise asks the project's release page whether
  a newer version exists; only `Benchwise/<version>` is sent. If there is one, a card at the bottom right
  shows what is new and installs it with one click. Turn the check off under **Settings** at the top right.
- **Privacy.** No account, no advertising, no telemetry. Apart from that update check, Benchwise connects
  to the internet only when you start a tool that needs it (speed test, network check, Passage). Every
  connection is listed in the [privacy page](PRIVACY.md#privacy).
- **Network check.** It looks only at your own connection and your own router, so you can understand and
  check your network quickly. It is not meant for examining or attacking anyone else's network.
- **Contact.** [Benchwise@idlepose.com](mailto:Benchwise@idlepose.com), also shown at the bottom of the
  window. Bugs and suggestions are welcome as [issues](https://github.com/ferhat37ozkan/Benchwise/issues).

## Disclaimer and license

MIT License, see [LICENSE](LICENSE). The software is provided without warranty. It never writes
to the source disk during recovery, but no recovery tool can guarantee a result. For
irreplaceable data on a physically damaged disk, consult a professional recovery service first.

---

# Türkçe

**IdlePose.com - Benchwise** — diskleriniz, donanımınız ve Windows için ücretsiz, açık kaynak bir araç
tezgâhı. Pencere kategorileri büyük kartlar halinde gösterir (Disk, Sistem ve Bellek, Pil ve Güç, Ekran ve
Giriş, Ağ, Windows Onarımı, Temizlik ve Gizlilik); her kategorinin içinde kendi araçları vardır. Yönetici
yetkisi isteyen araçlar kalkanla işaretlidir ve yetkiyi yalnızca açıldıklarında sorar.

Her kategoride çalışan araçlar var: saatin yanında canlı sıcaklıkla disk sağlığı, yüzey taraması, hız
testi, imaj alma ve bölümler; tek tıkla bilgisayar kontrolü, ikinci el
bilgisayar alıp satarken kullanılacak ikinci el kontrolü, sistem bilgisi, bellek ve stres testleri, çökme
analizi; pil ve uyku; ekran, klavye, fare, ses ve kamera testleri; ağ tanılama ve hız testi; Windows onarımı; gereksiz dosyalar, kopya
dosyalar ve alan analizi. En bilineni **Dosya Kurtarma** (eski adıyla RecoveryTool),
**biçimlendirilmiş**, **silinmiş** veya Windows'ta **görünmeyen** disklerdeki dosyaları **özgün adları ve
klasör yapısıyla** geri getirir.

Sağ üstteki **Geçit** anahtarı, internet servis sağlayıcınızın engellediği site ve uygulamaları VPN olmadan açar
([aşağıda](#geçit)).

Bu sayfanın geri kalanının çoğu Dosya Kurtarma'yı anlatır.

## Neler yapar

- **Tüm diskleri bölümleri ve ayrılmamış alanlarıyla** Disk Yönetimi'ndeki gibi listeler: sürücü
  harfi olmayan, çevrimdışı veya RAW görünen diskler dahil.
- **Diskin tamamından, tek bir bölümden ya da ayrılmamış bir alandan** kurtarır. Yalnızca
  kaybettiğiniz bölümü seçmek, tüm diski taramaktan çok daha hızlıdır.
- **Önce tarar, sonra seçtirir.** Tarama hiçbir şey yazmaz; bulduğu her şeyi onay kutulu bir
  klasör ağacı olarak listeler. İşaretlediklerinizi, istediğiniz kadar seferde kurtarırsınız.
- **Her şeye aynı anda yer gerekmez.** Hedef dolarsa sığanlar kalır, sığmayanlar seçili bekler.
  Kurtarılanları başka yere taşıyın ya da başka klasör seçin ve devam edin. Kurtarılan dosyalarda
  **yeşil onay işareti**, henüz kurtarılmayanlarda **gri halka** görünür.
- **Her tarama kaydedilir.** Programı kapatıp haftaya dönün: "Kayıtlı taramalar" listeyi her
  dosyanın durumuyla birlikte, diski yeniden taramadan açar.
- **Duraklat ve devam et**: istediğiniz anda. Yarıda durdurulan tarama, program kapatılmış olsa
  bile kaldığı yerden sürer.
- **Canlı panel**: ilerleme, grafikli hız, kalan süre, taramanın o ana dek buldukları, duruma göre
  dosya sayıları, hedefteki boş alan, son yazılan dosyalar. Bir düğmeyle gizlenir ve açılır.
- Kurtarma süresince **kaynak diski yazmaya karşı kilitler**; işlem bitince, iptal edilince veya
  hata verince kilidi kendisi kaldırır. Kaynak yalnızca okunur.
- **FAT32, exFAT ve NTFS** birimlerinin klasör ağacını diskte kalan izlerden yeniden kurar: hızlı
  biçimlendirme sonrası, dosyalar silindikten sonra, bölüm tablodan kaybolduğunda ya da diskin
  üzerine yanlışlıkla bir kurulum imajı yazıldığında.
- Adları (uzun ve Türkçe karakterli), klasör yapısını, tarihleri ve öznitelikleri geri yükler.
- **Her dosya için doğruyu söyler.** Raporda her dosyanın durumu ve SHA-256 özeti bulunur. Yeni
  dosya sisteminin ya da yazılan imajın ezdiği dosyalar tespit edilip işaretlenir.
- **Özdeş kopyadan onarım**: hasarlı bir dosyanın aynı diskte sağlam bir kopyası varsa hasarlı
  bloklar ondan doldurulur.
- **Sorun giderici**: diskte neyin yanlış olduğunu sade bir dille açıklar, yazılımla
  düzeltilebilenleri düzeltir (çevrimdışı disk, açık kalmış yazma koruması, eksik sürücü harfi),
  düzeltilemeyenleri açıkça söyler.
- **Disk ya da bölüme sağ tıklayarak**: sürücü harfi atama, değiştirme, kaldırma; çevrimiçi /
  çevrimdışı yapma; salt okunuru açıp kapatma; dosya sistemini denetleme ya da onarma; Gezgin'de
  açma; özellikler.
- Disk yerine **disk imajı** üzerinde çalışabilir; istenirse önce imajı kendisi alır.
- Taşınabilir: tek `.exe`, kurulum yok, Python gerekmez. Türkçe ve İngilizce arayüz.

## Kullanım

1. Releases sayfasından `Benchwise.exe` dosyasını indirip çalıştırın. **Disk > Dosya Kurtarma**'yı
   açın; ham diskleri okuyabilmek için Benchwise'ı yönetici olarak yeniden başlatmayı önerir.
2. Veri kaybettiğiniz diski seçin; ya da diski açıp yalnızca verinin bulunduğu bölümü veya
   ayrılmamış alanı seçin.
3. **Taramayı başlat**'a basın. Bu aşamada hiçbir yere bir şey yazılmaz. Yanında **Duraklat** ve
   **Durdur** vardır; durdurulan tarama sonra kaldığı yerden sürdürülebilir.
4. Tarama bitince dosyalar listelenir. İstediğiniz klasör ve dosyaları işaretleyin (başlangıçta
   hepsi işaretlidir), **başka bir diskte** bir hedef klasör seçin ve **Seçilenleri kurtar**'a
   basın.
5. Yer yetmiyor mu? Yine de başlatın: sığanlar yazılıp yeşil işaretlenir, kalanlar seçili bekler.
   Kurtarılanları başka yere taşıyın ya da başka klasör seçip düğmeye yeniden basın. Programı
   kapatıp başka bir gün **Kayıtlı taramalar**'dan da devam edebilirsiniz.

Taramanın bildirdiği toplam, diskin kendisinden büyük olabilir: yeri yeniden kullanılmış silinmiş
dosyalar ve aynı dosyanın eski kopyaları ayrı ayrı sayılır. Bu yüzden o kadar boş yer aramak
yerine neyi kurtaracağınızı siz seçersiniz.

Veri kaybını fark ettiğiniz anda o diski kullanmayı bırakın. Windows "diski başlat" ya da
"biçimlendir" derse kabul etmeyin.

### Hangi satırı seçmeli

| Durum | Seçilecek satır |
|---|---|
| Çalışan bir sürücüden dosya silindi | o bölüm |
| Bölüm RAW görünüyor / "biçimlendirmeniz gerekiyor" diyor | o bölüm |
| Sürücü biçimlendirildi | o bölüm |
| Bir bölüm kayboldu; yerinde ayrılmamış alan var | ayrılmamış alan satırı |
| Diskin üzerine imaj (ISO, kurulum) yazıldı ya da düzen bilinmiyor | diskin tamamı |

Windows'un hâlâ normal açabildiği dosyalar varsayılan olarak kopyalanmaz; isterseniz "Hâlâ normal
erişilebilen dosyaları da kopyala" kutusunu işaretleyin. Bir bölüm ancak Windows dosya sistemini
tanıyorsa erişilebilir sayılır; kayıp ya da RAW bölüm her zaman kurtarılır.

### Durum kodları

| Durum | Anlamı |
|---|---|
| `OK` | Eksiksiz kurtarıldı. |
| `REPAIRED` | Hasarlı bloklar, kalan blokları bayt bayt eşleşen bir kopyadan dolduruldu. |
| `FILLED_FROM_TWIN` | Tamamen ezilmişti; adı, boyutu ve tarihi aynı olan kopya yerine kondu (içerik karşılaştırılamadı). |
| `UNCERTAIN` | Kurtarıldı ama bütünlüğü kanıtlanamıyor: silinmiş dosya, tahmini yerleşim ya da aracın içine bakamadığı bir bölümün altında kalan dosya. |
| `DAMAGED` | Bozulma kanıtı var; ayrıntı sütunu nedenini yazar. |
| `UNSUPPORTED` | NTFS sıkıştırılmış dosya (henüz desteklenmiyor). |
| `SKIPPED` | Kullanılabilir veri kalmamış. |

## Sorun giderici ve disk işlemleri

Bir disk seçip **Sorun giderici**'ye basın. Windows'un bildirdiklerine ve diskin sağlık
sayaçlarına bakar, bulduklarını listeler: çevrimdışı diski çevrimiçi yapar, açık kalmış yazma
korumasını kaldırır, harfi olmayan sağlam bölüme harf atar, RAW bölüm ya da kayıp bölüm için tam o
alanı kurtarmaya seçer. Aygıt 0 bayt ya da "Ortam yok" gösteriyorsa bunun donanım arızası
olduğunu ve yazılımla düzeltilemeyeceğini açıkça söyler.

İki kural yerleşiktir:

- Biçimlendirme, disk başlatma, bölüm silme ve bölüm tablosu onarma **yoktur**. Bunlar veri yok
  eder ve bir kurtarma aracında yeri yoktur.
- **Dosya sistemini onar** (Windows chkdsk) birime yazar ve düzeltirken hasarlı dosyaları
  silebilir. Araç her seferinde uyarır: önce kurtarın, sonra onarın.

## Yapamadıkları

- **TRIM destekli SSD'ler.** SSD'de dosya silindiğinde veya birim biçimlendirildiğinde sürücü
  veriyi gerçekten siler. Bunu hiçbir yazılım kurtaramaz. USB bellekler, SD kartlar ve klasik
  diskler genellikle TRIM yapmaz.
- **Tam biçimlendirme** ve **üzerine yazılmış veri** geri gelmez. Diske yazılan bir imaj altındaki
  her şeyi yok eder; imajın bittiği yerden sonrası durur.
- Yeni dosya sistemi, eskisinin meta verisinin başını her zaman ezer. Etkilenen klasörler
  `(orphaned)` altında geçici adlarla çıkar; içerikleri sağlamdır.
- Diskte artık ext4, XFS, btrfs, HFS+, APFS gibi bir dosya sistemi varsa araç onun hangi blokları
  kullandığını bilemez; altında kalan eski dosyalar `UNCERTAIN` olarak işaretlenir.
- Henüz desteklenmeyenler: FAT12/FAT16, ReFS, BitLocker, NTFS sıkıştırma, RAID, dosya sistemi izi
  olmadan imzaya göre ham kurtarma.
- Sağ tık menüsündeki disk işlemleri ve sorun gidericinin düzeltmeleri gerçek donanımda henüz
  denenmedi; standart Windows depolama komutlarını çağırırlar.
- Fiziksel arızalı diskler profesyonel laboratuvar işidir. Disk tıkırdıyor ya da kayboluyorsa durun.

## Geçit

Pencerenin sağ üstündeki anahtar (ve saatin yanındaki Benchwise simgesinin menüsü), internet servis
sağlayıcınızın engellediği site ve uygulamaları VPN olmadan, başka hiçbir şeyi yavaşlatmadan açar. DNS ile
ya da bağlantıdaki site adını okuyarak engelleyen her sağlayıcıda, her ülkede çalışır. Engeller iki
katmanlıdır; Geçit bunlara sırayla cevap verir ve yeten ilk katmanda durur:

1. **Şifreli DNS.** Engellerin çoğu, siteyi servis sağlayıcının uyarı sayfasına yönlendiren DNS
   cevaplarıdır. Geçit bağlı ağ kartlarını Cloudflare DNS'e (1.1.1.1) çevirir ve Windows'un kendi şifreli
   DNS'ini (DNS over HTTPS) açar; sağlayıcı cevapları ne okuyabilir ne değiştirebilir. Bu her sitede ve her
   sağlayıcıda çalışır. Hiçbir şey kurulmaz.
   Ağ şifreli DNS'e izin vermezse şifresiz Cloudflare DNS kullanılır ve Geçit bunu söyler.
2. **Paket motoru**, yalnızca 1. katman yetmezse. Sağlayıcı bağlantının içindeki site adını da (SNI)
   okuyorsa Geçit, [zapret](https://github.com/bol-van/zapret)'in `winws` programını `BenchwisePassage`
   adlı Windows hizmeti olarak çalıştırır. Yalnızca ilgili sitelere giden paketlerin şeklini değiştirir
   (sahte ve bölünmüş paketler), sağlayıcının filtresi onları tanıyamaz; sesli sohbet de dahildir.
   Birkaç hazır ayar sırayla denenir, engeli aşan ilk ayar kalır. Ayarlar Türkiye'deki sağlayıcılarda
   denenerek hazırlandı; başka sağlayıcılarda içlerinden biri işe yarayabilir de yaramayabilir de.
   zapret yalnızca gerektiğinde, resmi GitHub sürümünden bir kez indirilir (SHA-256 kontrollü) ve
   `%ProgramData%\Benchwise\Passage` klasörüne konur; hizmet SYSTEM olarak çalıştığı için standart
   kullanıcılar bu klasörü okuyabilir ama değiştiremez.

- Bilgisayar yeniden başlasa da **açık kalır**; Benchwise oturum açılışında saatin yanında başlar.
- **Bir daha sormadan kendini onarır.** Geçit açılırken küçük bir Windows görevi de kurulur
  (`Benchwise Passage`, SYSTEM olarak çalışır). Bu görev açılışta, her ağ bağlantısında ve 15 dakikada bir
  kontrol eder: Cloudflare kullanmayan bir ağ kartını geçirir (yeni bir kartın kendi ayarları önce
  kaydedilir, kapatınca onlar geri gelir), durmuş ya da silinmiş hizmeti yeniden başlatır. Her şey
  yolundaysa hiçbir şeyi değiştirmez. Görev, kilitli Geçit klasöründeki bir betiği çalıştırır,
  Benchwise.exe'yi asla. Saatin yanındaki Benchwise de dakikada bir yalnızca okuyarak kontrol eder; üst
  üste iki kez görülen bir sorunda "Sorun algılandı, düzeltiliyor" der ve bu görevle, UAC sorusu
  olmadan, oyunu bölmeden düzeltir. Görev düzeltemezse Benchwise bir kez yönetici izni ister; tam ekran
  bir oyun açıkken asla. Tray menüsündeki "Geçit'i onar" aynı işi tek tıkla yapar.
- **Kapatınca her şey geri gelir**: her ağ kartının önceki DNS ayarları aynen geri yüklenir, hizmet
  kaldırılır. Zaten açık olan programlar, yeniden başlatılana kadar mevcut bağlantılarını kullanabilir.
- **Saatin yanında kendi simgesi** bağlantının şeklindedir (Wi-Fi ya da Ethernet): gri kapalı, turuncu
  geçiş sırasında, yeşil açık. Sağ tıkla açılıp kapanır. Gizlemek için penceredeki "Geçit" yazısına
  tıklayın.
- **Komut satırı**: `Benchwise-cli.exe --hideme` açar (yönetici terminali), `--hideme off` kapatır,
  `--hideme status` durumu ve varsa sorunu yazar, `--hideme repair` onarır.
  `Benchwise.exe --hideme` aynı işi pencere açmadan yapar ve bir kez yönetici izni ister.
- Ağ ayarlarını değiştirmek yönetici yetkisi ister; Benchwise tek bir UAC sorusuyla ister.

Yaklaşım [GoodbyeDPI](https://github.com/ValdikSS/GoodbyeDPI),
[GoodbyeDPI-Turkey](https://github.com/cagritaskn/GoodbyeDPI-Turkey) ve
[SplitWire-Turkey](https://github.com/cagritaskn/SplitWire-Turkey) projelerine dayanır. Üçüncü taraf
bileşenler ve lisansları: zapret (MIT), WinDivert (LGPL-3.0), cygwin1.dll (LGPL-3.0); yayıncılarından
değiştirilmeden indirilir, Benchwise'ın parçası değildir. Geçit'i size uygulanan yasalara uygun kullanın.

## Kaynaktan derleme

Bu bölüm yalnızca kodu değiştirmek ya da exe'yi kendiniz derlemek istiyorsanız gerekli. Programı
sadece kullanmak için Releases sayfasından `Benchwise.exe` dosyasını indirin.

### Gerekenler

| Araç | Ne için | Nereden |
|---|---|---|
| Windows 10 ya da 11, 64 bit | Benchwise bir Windows programı | |
| Python 3.12 | kaynak kodu çalıştırmak ve derlemek için | [python.org/downloads](https://www.python.org/downloads/windows/): kurarken **"Add python.exe to PATH"** kutusunu işaretleyin, **py launcher** seçili kalsın |
| Git (isteğe bağlı) | zip indirmek yerine klonlamak için | [git-scm.com](https://git-scm.com/download/win) |

Geri kalan her şeyi (customtkinter, Pillow, PyInstaller) derleme betiği proje içindeki `.venv`
klasörüne kendisi kurar; sisteme hiçbir şey kurulmaz.

### Adımlar

PowerShell'i açıp şunları çalıştırın:

```powershell
git clone https://github.com/ferhat37ozkan/Benchwise.git      # ya da kaynak kodu zip olarak indirip açın
cd Benchwise
.\build.ps1
```

PowerShell betiği çalıştırma ilkesi yüzünden reddederse:

```powershell
powershell -ExecutionPolicy Bypass -File .\build.ps1
```

`build.ps1`, `.venv` yoksa oluşturur, gereksinimleri ve PyInstaller'ı kurar ve şunları üretir:

- `dist\Benchwise.exe` - pencere (yaklaşık 20 MB)
- `dist\Benchwise-cli.exe` - komut satırı (yaklaşık 9 MB)

Sonunda ikisinin boyutunu ve SHA-256 özetini yazar. Derleme bir iki dakika sürer.

### Derlemeden çalıştırma

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\python run.py            # pencere; disk araçları için PowerShell'i yönetici olarak açın
.\.venv\Scripts\python -m benchwise --help   # komut satırı
```

Hiçbir diske dokunmadan arayüz üzerinde çalışmak için önce
`$env:BENCHWISE_FAKE_DISKS = "docs\demo-disks.json"` ayarlayın: uygulama örnek diskler gösterir ve bütün
disk işlemlerini reddeder.

### Bir sorun çıkarsa

- **"PyInstaller failed ... is Benchwise still running?"** - Benchwise'ı (saatin yanındaki simgesi dahil)
  kapatıp betiği yeniden çalıştırın; çalışan bir exe'nin üzerine yazılamaz.
- **`py` tanınmıyor** - Python, py launcher ya da PATH seçeneği olmadan kurulmuş; iki seçenek de işaretli
  olarak yeniden kurun.
- **Antivirüs yeni exe'yi siliyor** - bazı antivirüsler PyInstaller ile yapılmış tek dosyalık programları
  ilke olarak işaretler. Derleme sırasında `dist` klasörü için istisna ekleyin.

Resmi sürümler de aynı şekilde GitHub Actions ile derlenir ([`.github/workflows/build.yml`](.github/workflows/build.yml)).
Testler, sürüm yayınlama adımları ve kodda neyin nerede olduğu [BUILDING.md](BUILDING.md) dosyasının
Türkçe bölümünde anlatılıyor.

## Güncellemeler, gizlilik ve iletişim

- **Görünüm.** Açık (varsayılan) ya da koyu; sağ üstteki **Ayarlar**'dan seçilir, ikisinin düzeni aynıdır.
  Seçim güncellemelerde korunur.
- **Güncellemeler.** Pencere açıldıktan birkaç saniye sonra Benchwise, projenin sürüm sayfasına daha yeni
  bir sürüm olup olmadığını sorar; yalnızca `Benchwise/<sürüm>` gönderilir. Yeni sürüm varsa sağ altta
  çıkan kart nelerin değiştiğini gösterir ve tek tıkla kurar. Kontrol, sağ üstteki **Ayarlar**'dan kapatılır.
- **Gizlilik.** Hesap, reklam ve telemetri yok. Bu güncelleme kontrolü dışında Benchwise internete yalnızca
  siz bağlantı gerektiren bir araç başlatınca bağlanır (hız testi, ağ kontrolü, Geçit). Bütün bağlantılar
  [gizlilik sayfasında](PRIVACY.md#gizlilik) listelenmiştir.
- **Ağ kontrolü.** Yalnızca kendi bağlantınıza ve kendi modeminize bakar; amacı ağınızı hızlıca anlamanızı
  ve kontrol etmenizi sağlamaktır. Başkasının ağını incelemek ya da ona saldırmak için değildir.
- **İletişim.** [Benchwise@idlepose.com](mailto:Benchwise@idlepose.com); adres pencerenin altında da
  görünür. Hata bildirimleri ve öneriler [issue](https://github.com/ferhat37ozkan/Benchwise/issues) olarak
  açılabilir.

## Lisans

MIT. Yazılım garantisiz sunulur; kurtarma sırasında kaynak diske asla yazmaz, ancak hiçbir
kurtarma aracı sonuç garantisi veremez.
