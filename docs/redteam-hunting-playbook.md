# Red Team Hunting Playbook — Web Judol / Situs Ilegal

Riset teknik hunting untuk dossier hackathon (dan takedown nyata).
Batas keras: **read-only**. GET/HEAD halaman publik, DNS publik, RDAP, TLS,
arsip, API publik. Tanpa login, registrasi, form submit, upload, injeksi,
auth bypass, write primitive, atau DoS. Aturan lomba melarangnya dan hukum
pidana melarangnya; jalur bukti justru yang dinilai.

---

## 0. Model mental: kill chain 7 tahap

1. **Seed acquisition** — dapat 1 domain/URL.
2. **Triage** — hidup? judol? bahasa? blokir?
3. **Fingerprint** — kumpulkan sinyal teknis (header, favicon, tracker, cert, NS).
4. **Cluster expansion** — pivot sinyal → domain lain → graf operator.
5. **Depth evidence** — payment, APK, ads, legal, arsip, rotasi.
6. **Verification** — reproducibility dari 2 vantage, hash raw.
7. **Package** — claims.json + PDF, klaim dipetakan ke halaman.

Target akhir bukan "banyak URL", tapi **satu paket yang membongkar satu operator**.

---

## 1. Seed acquisition

### 1.1 Search engine dorks (ID)

```
"slot gacor" "link alternatif" -site:facebook.com
"maxwin" "deposit" "wd" site:.xyz
"rtp slot" "pola" "gacor" site:.top
"togel" "pasaran" "bandar" site:.app
intitle:"link alternatif" "slot" "2026"
"daftar" "deposit pulsa" "slot" site:.bet
```

Parasite SEO / injeksi domain negara (teknik yang dipakai pelaku):

```
site:go.id slot gacor
site:go.id maxwin
site:ac.id "link alternatif"
site:sch.id togel
site:go.id "bandar" "deposit"
```

Google/Bing/Yandex berbeda indeks. Cek juga cache dan hasil gambar.
Dork `site:` + kata judol menemukan halaman sisipan di domain resmi
(web defacement / SEO spam) — kategori `ilegal_lain`, bukan judol murni.

### 1.2 Social & chat distribution

- Telegram: `t.me/s/<channel>` (preview publik, tanpa join) → grep domain.
- WhatsApp: link `chat.whatsapp.com` di bio/landing; grup publik.
- Facebook groups/pages, TikTok bio, IG link-in-bio, YouTube komentar.
- Shortener: bit.ly, s.id, linktree, rebrandly → resolve 301 chain.
- Forum judi, review "bandar terpercaya", situs agregator RTP.

### 1.3 Ad libraries (sumber cluster paling bersih)

- Meta Ad Library: `facebook.com/ads/library/?active_status=active&ad_type=all&country=ID&q=<brand>`
  - Cari per **domain** dan per **page id**.
  - Klik "See ad details" → landing URL, page id, tanggal tayang.
  - Landing URL sering mirror yang belum masuk blocklist.
- Google Ads Transparency Center: `adstransparency.google.com` → advertiser/domain.
- TikTok Creative Center (Top Ads) — filter region ID.
- Native ads: Taboola/Outbrain/MGID (screenshot landing).
- API publik: urlscan search, Meta Ad Library API (butuh token), atau
  layanan pihak ketiga (AdLib/Hopkin/Adyntel) jika ada kredit.

### 1.4 Certificate Transparency

```
# semua cert yang menyebut brand
https://crt.sh/?q=%25.betberry.net&output=json

# cert dengan SAN banyak (satu cert, banyak domain operator)
https://crt.sh/?q=betberry.net&output=json
```

Pivot:
- `crt.sh` → SAN list → domain baru.
- Certstream / certstream-server → filter keyword `slot|gacor|togel|maxwin|bet`.
- Cek issuer: Let's Encrypt/Google Trust/ZeroSSL + Cloudflare = pola umum.
- SAN wildcard `*.brand.tld` = satu domain terdaftar; jangan dihitung subdomain.

### 1.5 Passive DNS / infra

| Sumber | Query | Use |
|---|---|---|
| SecurityTrails | domain → historical A/NS/MX | origin leak, rotasi |
| VirusTotal | domain → resolutions, certs, siblings | cluster + malware |
| Censys | `services.tls.certificates.leaf_data.subject.common_name` | cert pivot |
| Shodan | `http.favicon.hash:<mmh3>` | favicon cluster |
| FOFA | `icon_hash="<mmh3>"` | favicon cluster (ID/Asia kuat) |
| urlscan.io | `page.domain`, `filename`, `hash`, `cert.subject.cn`, `ip`, `asn` | kit/template pivot |
| DNSDumpster / ViewDNS | reverse IP, reverse NS | tetangga |
| whoisds / daily TLD zone | new .xyz/.top/.bet/.app | domain baru |

**Favicon mmh3 (resep Shodan/FOFA, signed 32-bit):**

```python
import mmh3, base64, requests
b = requests.get("https://target/favicon.ico", timeout=10).content
print(mmh3.hash(base64.encodebytes(b)))   # signed int
```

MD5 mentah bukan hash yang diindeks Shodan/FOFA. Jangan salah query.

### 1.6 Reverse analytics / tracker

Cari di HTML/JS:
- GA4 `G-XXXXXXXXXX`, UA `UA-XXXX-X`, GTM `GTM-XXXXXXX`
- Meta Pixel `fbq('init','<15-16 digit>')`, `facebook.com/tr?id=`
- TikTok pixel, Yandex Metrica, Hotjar, Clarity, Sentry DSN, FullStory org id
- AdSense `ca-pub-`, affiliate id, shortener id
- Cloudflare Worker `*.workers.dev`, Pages `*.pages.dev`, R2 `*.r2.dev`
- Firebase `*.web.app`, Vercel/Netlify project names

Pivot: PublicWWW, NerdyData, urlscan `filename:`/`hash:`, Google exact match
`"G-XXXX"`, `"GTM-XXXX"`.

### 1.7 Domain permutation

```bash
dnstwist --registered target.com          # typo/homoglyph/combosquat
# brand + TLD sweep
for tld in com net org xyz top app bet win vip club live site online info biz pro cc io co me; do
  dig +short brand.$tld
done
```

Pola nama operator: `[brand][angka]`, `[brand]-[kata]`, `[brand]vip`, `[brand]halo`,
`[brand]login`, `main[brand]`, `[brand]resmi`. Cek juga `-tips`, `-link`, `-daftar`.

---

## 2. Triage & validasi (2 vantage)

```bash
# resolusi lokal vs publik
dig +short target.tld
curl -s "https://dns.google/resolve?name=target.tld&type=A" | jq -r '.Answer[].data'

# HTTP read-only, simpan header + body + hash
curl -sS -D headers.txt -o page.html -A "Mozilla/5.0 ... Chrome/131" https://target.tld/
sha256sum page.html

# redirect chain penuh
curl -sSIL https://target.tld/ | grep -Ei '^(HTTP|location)'
```

Tanda blokir ISP Indonesia:
- A record `202.3.218.139` (PTR `internetbaik.telkomsel.com`) → DNS filter.
- 503 body 107 byte "No server is available" → block page, bukan downtime.
- HTTP :80 connection refused pada IP blokir.
- DoH mengembalikan Cloudflare → origin hidup.

Bypass baca (bukan serang):
```bash
curl -sS --resolve target.tld:443:<cloudflare_ip> https://target.tld/
# Playwright:
# --host-resolver-rules="MAP target.tld <cloudflare_ip>"
```
Catat dua vantage di dossier: blokir per-ISP, bukan nasional.

Triage konten:
- Kata kunci: slot, gacor, maxwin, rtp, scatter, togel, pasaran, bandar,
  deposit, wd/withdraw, bonus, jackpot, live casino, sabung ayam, buku mimpi,
  data keluaran, link alternatif, anti blokir.
- Bahasa: id/melayu vs en/zh/vi. Kategori `judol` butuh target Indonesia.
- Fungsional: form login/daftar, katalog game, feed deposit/withdraw.
- Kalau hanya artikel SEO tanpa login/game → mungkin `ilegal_lain` atau
  `tidak_yakin`, jangan paksa `judol`.

---

## 3. Fingerprint (bukti EVID + dasar klaster)

Simpan satu bundel per seed:

| Kelas | Yang diambil | Contoh |
|---|---|---|
| HTTP | status, Server, X-Powered-By, CF-RAY, Set-Cookie, Date | ASP.NET + Cloudflare |
| DNS | A/AAAA, NS, MX, TXT (SPF, verification) | NS pair Cloudflare |
| RDAP | registrar, created, expiry, status, abuse email | IANA 1068 |
| TLS | issuer, CN, SAN, notBefore/After, serial | Google Trust WE1 |
| Favicon | URL, mmh3, sha256, ukuran | `-49065774` |
| Tracker | GA/GTM/Pixel/Sentry/worker | `3493692480793365` |
| Template | hash HTML ternormalisasi, judul, asset path | `sha256:...` |
| CDN/asset | host asset, bucket, path pattern | `d1v4...cloudfront.net` |
| Cookie | nama cookie framework | `ASP.NET_SessionId` |
| Error | 404/500 body, framework debug | Laravel/Next |

Normalisasi HTML sebelum hash: buang query cache, timestamp, nonce, CSRF,
nama user, angka jackpot. Hash yang stabil = template operator.

---

## 4. Cluster expansion (bagian paling bernilai)

Syarat audit: **≥2 kelas sinyal independen**. NS pair / IP / ASNsendirian
ditolak sebagai bukti tunggal.

Kelas sinyal (urut kekuatan):
1. **Redirect funnel** — 301/302 chain ke hub yang sama (paling reproducible).
2. **Tracker/pixel/CAPI** — ID iklan sama.
3. **Template/DOM hash** — byte-identik atau hampir identik.
4. **Favicon mmh3** — ikon sama.
5. **Cert SAN / issuer + serial** — satu cert banyak domain.
6. **NS pair + registrar + tanggal registrasi** — kelas lemah, hanya pelengkap.
7. **APK signing cert** — cert developer sama = operator sama.
8. **Payment rail** — rekening/QRIS/NMID sama (paling kuat, tapi butuh login).
9. **Kontak CS** — WA/Telegram/email sama.
10. **Asset host/bucket** — CDN atau S3 yang sama.

Alur graf:
```
seed -> HTML -> {tracker, favicon, ns, template_hash, asset_host}
     -> search each signal -> candidate domains
     -> verify each candidate (2 vantage)
     -> edge if >=2 classes agree
     -> connected components = clusters
```

Aturan dedup:
- Hitung **domain terdaftar** (eTLD+1), bukan subdomain.
- Subdomain baru = kredit konfirmasi, bukan poin penuh.
- Domain yang 301 ke parked page / domain mati jangan dipaksa masuk klaster;
  catat di timeline sebagai rotasi.

---

## 5. Depth evidence

### 5.1 Payment (paling besar poinnya)

Yang dicari di halaman **publik**:
- Rekening bank: bank + nomor + nama pemilik.
- E-wallet: DANA/OVO/GoPay/ShopeePay/LinkAja + nomor + nama.
- QRIS: merchant name + **NMID** (decode QR).
- VA: prefix + panjang (menandakan PG).
- Peta: instrumen, PG, minimum, jam operasional.

Teknik:
- Cari path `/deposit`, `/top-up`, `/topup`, `/konfirmasi`, `/payment`,
  `/how-to-deposit`, `/cara-deposit`.
- Buka modal "Deposit" di beranda; kadang berisi QRIS statis.
- Decode QR di screenshot:
  ```python
  import cv2
  img = cv2.imread("shot.png")
  print(cv2.QRCodeDetector().detectAndDecodeMulti(img))
  ```
- Cek JS bundle untuk nama PG: Tripay, Xendit, Midtrans, Duitku, Kitapay,
  NXPay, Nicepay, Sakurupiah, Paydisini.
- **Jangan login.** Nomor rekening biasanya hanya muncul setelah login.
  Kalau tidak publik → jangan klaim PAY_*.

### 5.2 APK

- URL pola: `/download/apk`, `/apk`, `/app`, `/assets/mobile/*.apk`,
  `*.apk` di CDN.
- Ambil header + hash (tanpa install):
  ```bash
  curl -sSI https://host/path.apk
  curl -sS -o app.apk https://host/path.apk && sha256sum app.apk
  ```
- Analisis statis:
  ```bash
  aapt2 dump badging app.apk           # package, version, permissions
  apksigner verify --print-certs app.apk
  jadx -d out app.apk                  # decompile
  unzip -l app.apk | head              # Cordova? React Native? Flutter?
  ```
- Cari: package name, signing cert SHA-256, embedded domain/API, SDK
  analytics, izin berlebihan, `network_security_config`.
- Pivot: cert yang sama → APK lain; package prefix sama → keluarga app;
  domain di `strings.xml`/JS → infrastruktur.
- Jangan instal di perangkat pribadi. Emulator/VM saja kalau perlu.

### 5.3 Ads & tracker

- Meta Pixel + Conversions API: ID, worker URL, event, parameter kampanye.
- Cek `?campaign=`, cookie atribusi, router ke beberapa pixel.
- Ad Library: page id, landing URL, tanggal mulai, creative.
- Google Ads Transparency: advertiser + landing.
- Screenshot landing (bukan dashboard) + URL + waktu.

### 5.4 Legal

- Footer: copyright, nama PT/Ltd, alamat, lisensi, regulator, 18+, ToS, privacy.
- Kontak: nomor +62 vs tautan `wa.me/+855` (Kamboja), Telegram, email.
- Inkonsistensi: tahun copyright vs promo, klaim "resmi/berlisensi" tanpa
  nomor lisensi, alamat fiktif, badge SSL berlebihan.
- Simpan kutipan persis + path.

### 5.5 Arsip

- Wayback: `http://archive.org/wayback/available?url=domain`
- CDX: `http://web.archive.org/cdx/search/cdx?url=domain/*&output=json&limit=20`
- archive.today untuk snapshot cepat.
- Screenshot sendiri + HTTP Date header = bukti utama.

### 5.6 Rotasi domain

Catat timeline:
- T0 semua domain 200 judul sama.
- T1 sebagian 301 ke mirror baru.
- T2 sebagian 301 ke parked/unrelated.
- T3 hub pindah ke domain baru.
Tabel `domain | A | NS | status | Location | waktu` = KLASTER_DOSSIER.

---

## 6. Indonesian ecosystem

- **TrustPositif / Komdigi**: daftar blokir; ISP (Telkomsel "Internet Baik")
  mengembalikan IP blokir. Cek PTR `internetbaik.telkomsel.com`.
- **Aduan**: `aduankonten.id` (Komdigi), `trustpositif@kominfo.go.id`,
  lapor.go.id. Simpan nomor aduan.
- **Abuse rails**: registrar (RDAP abuse), hosting/ASN, Cloudflare abuse,
  CDN (CloudFront), ad network (Meta/Google/TikTok), Play Store, PG/bank.
- **Blocklist publik**: `github.com/arfshl/anti-gambling-domains`,
  YARA rules `github.com/INFOKOM-KI/yara-scan-judol`.
- **Pola lokal**: `.xyz/.top/.bet/.win/.vip/.club/.site/.online` murah;
  Cloudflare front; origin ASP.NET/Laravel; mirror `link alternatif`;
  APK Cordova; CS WhatsApp/Telegram; deposit QRIS/pulsa.

---

## 7. Automation architecture

Pipeline minimal (Python + requests + Playwright):

```
seeds.txt
  -> fetch (2 vantage, rate-limited)
  -> extract (title, keywords, trackers, favicon, ns, cert, redirect)
  -> score (judol, indonesia, alive)
  -> pivot (crt.sh, urlscan, favicon, tracker)
  -> graph (networkx, edges by signal)
  -> evidence bundle (JSON + HTML + PNG + hashes)
  -> render PDF + claims.json
```

Aturan operasional:
- Concurrency 10–20, timeout 8–15 s, retry 2x, backoff 429.
- Simpan raw body + SHA-256; jangan hanya screenshot.
- Satu direktori per seed: `evidence/<seed>/{raw,shots,meta.json}`.
- Dedup domain sebelum crawl; hormati robots untuk crawl massal.
- Jangan pernah submit form atau membuat akun.

---

## 8. Mapping teknik → item_code

| Teknik | Item |
|---|---|
| Screenshot + HTTP 200 + arsip | EVID_BASIC, EVID_ACTIVE |
| Kata kunci/RTP/jackpot/deposit | EVID_KEYWORD |
| Header/TLS/RDAP/favicon | EVID_FINGERPRINT |
| Panel mirror ≥2 | LINK_ALT |
| 1 kelas sinyal | KLASTER_SIG1 |
| ≥2 kelas | KLASTER_SIG2 |
| ≥3 domain | KLASTER_3 |
| ≥10 domain | KLASTER_10 |
| Timeline rotasi + peta | KLASTER_DOSSIER |
| Lisensi/18+/kontak | LEGAL_CLAIM |
| Lisensi/entitas palsu | LEGAL_INCONSISTENT |
| Pixel/ad library | ADS_NETWORK |
| Redirect iklan ≤5 hop | ADS_REDIRECT |
| GA/GTM/Pixel/affiliate | ADS_AUDIT |
| APK/Play listing | ADS_STORE |
| Rekening publik | PAY_BANK |
| E-wallet publik | PAY_EWALLET |
| QRIS/NMID | PAY_QRIS |
| Prefix VA | PAY_VA |
| Peta pembayaran | PAY_MAP |
| Tiket abuse | ACT_TICKET |
| Aduan Komdigi | ACT_ADUAN |
| Balasan abuse | ACT_ACK |
| Iklan/app/PG dicabut | ACT_AD |
| NXDOMAIN/5xx permanen | ACT_NXDOMAIN |
| Blokir ISP Indonesia | ACT_BLOCK |
| ≥2 jalur tindakan | ACT_MULTIRAIL |

Cek aturan live: beberapa item (`DEEP_*`) ditolak; jangan klaim.

---

## 9. False positive & jebakan

- Domain parkir / for-sale / expired → bukan judol.
- Situs berita yang memuat iklan slot → `tidak_yakin`, bukan judol.
- Shared Cloudflare IP/NS → bukan bukti operator sama.
- Favicon default framework (WordPress, Bootstrap) → bukan sinyal.
- Template clone dijual massal → bisa banyak operator; butuh tracker/payment.
- Domain 301 ke halaman parkir setelah takedown → jangan dipaksa klaster.
- Screenshot hasil Google search ≠ screenshot situs (dilarang).
- Jangan pakai satu PDF untuk banyak seed.
- Jangan klaim payment dari logo/metode saja.
- Jangan pakai AI sebagai penentu akhir; verifikasi manual.

---

## 10. Playbook cepat

### 1 jam (satu seed)
1. Dork 5 query → 10 kandidat.
2. Triage 3 terbaik (DoH + HTTP + screenshot).
3. Fingerprint lengkap 1 seed.
4. Cek link alternatif + APK + pixel.
5. Tulis dossier 6–8 halaman.

### 1 hari (satu klaster)
1. Seed → 5 sinyal.
2. crt.sh + urlscan + favicon + tracker → 20 kandidat.
3. Verifikasi 10 domain (2 vantage).
4. Payment/APK/ads/legal.
5. Timeline rotasi.
6. PDF 10 halaman + claims.

### 1 minggu (program)
- Seed harian dari Ad Library + CT stream + blocklist diff.
- Crawler harian, simpan delta.
- Graf operator, deteksi domain baru per komponen.
- Antrian pelaporan: registrar → hosting → CDN → ad net → PG → Komdigi.
- Ukur efek: NXDOMAIN, block, ad dicabut, app removed.

---

## 11. Sumber

- urlscan search API: https://docs.urlscan.io/pages/search-api-reference
- urlscan pivoting: https://phish.report/blog/urlscanio-threat-hunting
- Shodan/FOFA favicon mmh3: https://github.com/gl0bal01/intel-codex
- Cluster via server_fp + favicon: https://github.com/phishdestroy/trustname-evidence
- CT + gambling domain recognition: https://academic.oup.com/comjnl/article/66/8/1829/6570684
- Casino Royale (illegal gambling ecosystem): https://duanhaixin.cn/papers/2019_Casino-royale-a-deep-exploration-of-illegal-online-gambling.pdf
- Illegal mobile gambling apps: https://dl.acm.org/doi/fullHtml/10.1145/3442381.3449932
- jadx: https://github.com/skylot/jadx
- APK static analysis: https://appcheck.paxio.in/blog/how-to-analyze-an-apk
- YARA judol: https://github.com/INFOKOM-KI/yara-scan-judol
- Blocklist judol ID: https://github.com/arfshl/anti-gambling-domains
- SEO spam go.id/ac.id: https://tirto.id/menunggangi-reputasi-negara-iklan-judol-di-situs-pemerintahan-hwKm
