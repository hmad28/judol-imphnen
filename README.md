# judol-imphnen

Dossier bukti dan pipeline riset untuk **Hackathon 303 — Berantas Web Ilegal di Indo** (IMPHNEN).
Repo ini berisi 21 paket submission (20 seed awal + 1 dossier final ASTONBET), generator PDF,
skrip pengumpulan bukti, dan playbook teknik hunting read-only.

> **Batas kerja:** seluruh aktivitas bersifat **read-only** — GET/HEAD halaman publik, DNS/DoH,
> RDAP, TLS, arsip, dan API publik. Tidak ada login, registrasi, submit form, injeksi, auth bypass,
> perubahan data, atau serangan ke layanan. Aturan lomba dan hukum pidana melarangnya; jalur bukti
> justru yang dinilai.

---

## Ringkasan hasil

| Paket | Seed | Item | Poin mentah | Catatan |
|---|---|---:|---:|---|
| ASTONBET (final) | `astonbet.com` | 15 | 36 → **24 berlaku** | Klaster 10 domain + hub, Meta Pixel/CAPI, APK, blokir Telkomsel |
| BETBERRY | `betberry.website` | 8 | 15 | EVID + ADS + LEGAL + dossier |
| BET2SLOT | `bet2slot.xyz` | 7 | 11 | EVID + LINK_ALT + dossier |
| 18 seed lain | lihat `submit/INDEX.txt` | 5–6 | 8–9 | EVID + LEGAL + dossier |

Nilai berlaku mengikuti aturan live: bukti dasar (EVID/ADS/LEGAL/LINK_ALT) maksimal 8,
klaster maksimal 20, PAY/ACT di luar cap, ACT diambil yang tertinggi.

Dossier final menyoroti:
- funnel **10 domain + hub** (`astonbet.com` → `astonbet-halo.com`, mirror `astonbetvip.xyz` → `aston158.com` → `mainaston.com`);
- **4 Meta Pixel** + 3 Cloudflare Worker CAPI + router kampanye `?campaign=`;
- **APK** 4.538.489 byte, SHA-256 `7f03557f133d3abec5a96318753cf53eeac17036e4835b016341caa1952edd8d`;
- **blokir ISP Indonesia**: DNS `202.3.218.139` (PTR `internetbaik.telkomsel.com`), HTTPS 503,
  sementara origin tetap 200 via DoH/`--resolve`;
- inkonsistensi legal: nomor tampil `+62`, tautan WhatsApp `+855` (Kamboja), tanpa lisensi/18+/ToS.

---

## Struktur repo

```
judol-imphnen/
├─ README.md
├─ docs/
│  ├─ redteam-hunting-playbook.md   # playbook lengkap: seed → cluster → evidence → report
│  └─ skills-security-catalog.md    # katalog skill red team / pentest / bug bounty / OSINT
├─ submit/
│  ├─ INDEX.txt                     # urutan upload + poin
│  ├─ <BRAND>_claims.json           # 21 claims.json
│  └─ <BRAND>_dossier.pdf           # 21 dossier PDF (text layer, ≤25 MB)
└─ work/
   ├─ collect.py / discover.py      # seed & crawl awal
   ├─ enrich.py / infra.py / fp.py  # DNS, TLS, favicon, tracker
   ├─ deep.py / final.py            # crawl dalam + builder dossier per brand
   ├─ aston_doc.py                  # builder dossier final ASTONBET
   ├─ aston_case.json               # data + narasi dossier final
   ├─ cases/*.json                  # snapshot per brand
   ├─ manifest.json                 # hasil render + poin
   └─ shots/ast_*.png               # tangkapan layar yang dipakai di PDF final
```

Raw crawl (HTML mentah, screenshot massal, arsip APK) tidak di-commit karena besar dan
regenerable. Yang di-commit adalah artefak final + input yang cukup untuk membangun ulang PDF.

---

## Metodologi

Playbook lengkap: [`docs/redteam-hunting-playbook.md`](docs/redteam-hunting-playbook.md).

Tujuh tahap:

1. **Seed acquisition** — dork, Meta/Google Ad Library, Telegram/WhatsApp, certificate
   transparency (`crt.sh`), passive DNS, favicon/tracker reverse search, domain permutation.
2. **Triage** — liveness dari dua vantage (resolver lokal + DoH), deteksi blokir ISP vs downtime,
   verifikasi konten judol dan bahasa.
3. **Fingerprint** — header, DNS/NS, RDAP, TLS/SAN, favicon mmh3, GA/GTM/Pixel, template hash.
4. **Cluster expansion** — wajib ≥2 kelas sinyal independen; dedup ke domain terdaftar.
5. **Depth evidence** — payment publik, APK, ads/CAPI, legal, arsip, timeline rotasi.
6. **Verification** — reproducibility, hash raw, dua vantage, tanpa data pribadi.
7. **Package** — `claims.json` + PDF; setiap item menunjuk halaman fisik yang memuat buktinya.

### Reproduksi

```bash
python -m venv .venv
.venv/Scripts/pip install requests playwright mmh3 pypdf reportlab pymupdf opencv-python-headless
.venv/Scripts/python -m playwright install chromium

# bangun ulang dossier final
.venv/Scripts/python work/aston_doc.py
# validasi text layer + halaman klaim
.venv/Scripts/python work/check_pdf.py
```

Skrip crawl memakai `requests` + Playwright dan menyimpan raw body ke `work/` (di-ignore).
Jalankan dengan concurrency rendah dan backoff 429; jangan pernah mengirim form.

---

## Etika, legal, dan data

- Tidak ada kredensial, NIK, nomor HP pengguna, atau email pengguna di dossier.
- Username pada feed deposit/withdraw sudah ter-mask oleh situs; dossier tidak menambah data pribadi.
- Nomor rekening/NMID hanya diklaim bila benar-benar tampil publik; jika butuh login, tidak diklaim.
- Screenshot diambil dari halaman publik; tidak ada DOM yang disunting untuk membuat bukti.
- Repo ini bukan afiliasi IMPHNEN, Komdigi, atau operator mana pun. Materi untuk verifikasi dan
  pelaporan; bukan ajakan mengakses atau bertransaksi.

## Lisensi

Kode: MIT. Dossier dan data bukti: CC BY 4.0, dengan catatan merek pihak ketiga tetap milik pemiliknya.
