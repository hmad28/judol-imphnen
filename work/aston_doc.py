#!/usr/bin/env python3
"""Dossier PDF builder — ASTONBET (Hackathon 303, submission baru)."""
import os, datetime, json
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import stringWidth

W, H = A4
M = 38.0
CW = W - 2 * M

C_BG = (0.05, 0.07, 0.10)
C_FG = (0.09, 0.10, 0.12)
C_MUT = (0.40, 0.43, 0.48)
C_ACC = (0.70, 0.11, 0.14)
C_LINE = (0.80, 0.82, 0.85)
C_OK = (0.10, 0.42, 0.25)


def wrap(text, font, size, width):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if stringWidth(t, font, size) <= width:
            cur = t
        else:
            if cur:
                out.append(cur)
            cur = w
            while stringWidth(cur, font, size) > width and len(cur) > 1:
                cut = len(cur)
                while cut > 1 and stringWidth(cur[:cut], font, size) > width:
                    cut -= 1
                out.append(cur[:cut])
                cur = cur[cut:]
    if cur:
        out.append(cur)
    return out


def para(c, text, x, y, w, font="Helvetica", size=8.4, lead=11.2, color=C_FG, gap=0):
    c.setFont(font, size)
    c.setFillColorRGB(*color)
    for ln in wrap(text, font, size, w):
        if y < M + 24:
            break
        c.drawString(x, y, ln)
        y -= lead
    return y - gap


def h1(c, tag, title, page, seed, team):
    c.setFillColorRGB(*C_ACC)
    c.rect(M, H - 62, CW, 3, stroke=0, fill=1)
    c.setFillColorRGB(*C_FG)
    c.setFont("Helvetica-Bold", 13.2)
    c.drawString(M, H - 82, title)
    c.setFont("Helvetica", 7.3)
    c.setFillColorRGB(*C_MUT)
    c.drawString(M, H - 94, f"{team}  ·  {seed}  ·  Hackathon 303")
    c.setFont("Helvetica-Bold", 7.4)
    c.setFillColorRGB(*C_ACC)
    c.drawRightString(W - M, H - 82, tag)
    footer(c, page, seed)


def footer(c, page, seed):
    c.setStrokeColorRGB(*C_LINE)
    c.setLineWidth(0.4)
    c.line(M, M + 14, W - M, M + 14)
    c.setFont("Helvetica", 6.4)
    c.setFillColorRGB(*C_MUT)
    c.drawString(M, M + 4, f"Hackathon 303 · IMPHNEN · {seed} · read-only")
    c.drawRightString(W - M, M + 4, f"Halaman {page} / 10")


def kv(c, x, y, pairs, w1=104, size=7.8):
    for k, v in pairs:
        c.setFont("Helvetica-Bold", size)
        c.setFillColorRGB(*C_MUT)
        c.drawString(x, y, k)
        c.setFont("Helvetica", size)
        c.setFillColorRGB(*C_FG)
        c.drawString(x + w1, y, str(v))
        y -= size + 4.2
    return y


def table(c, x, y, cols, rows, size=6.9, pad=3.6, header=True):
    widths = [w for _, w in cols]
    c.setFont("Helvetica-Bold", size)
    c.setFillColorRGB(0.94, 0.95, 0.96)
    c.rect(x, y - size - 2, sum(widths), size + 6, stroke=0, fill=1)
    cx = x
    c.setFillColorRGB(*C_FG)
    for (name, w) in cols:
        c.drawString(cx + 2, y - size + 1, name)
        cx += w
    y -= size + 7
    for r in rows:
        cells = []
        for (name, w), val in zip(cols, r):
            cells.append(wrap(str(val), "Helvetica", size, w - 5) or [""])
        rh = max(len(cl) for cl in cells) * (size + 2.0) + 1.6
        cx = x
        c.setFont("Helvetica", size)
        c.setFillColorRGB(*C_FG)
        for (name, w), lines in zip(cols, cells):
            yy = y
            for ln in lines:
                c.drawString(cx + 2, yy, ln)
                yy -= size + 2.0
            cx += w
        y -= rh
        c.setStrokeColorRGB(*C_LINE)
        c.setLineWidth(0.2)
        c.line(x, y + 1.2, x + sum(widths), y + 1.2)
    return y


def mono(c, x, y, text, size=6.1, lead=7.4, maxlines=60):
    c.setFillColorRGB(0.95, 0.96, 0.97)
    lines = text.splitlines()[:maxlines]
    hgt = len(lines) * lead + 8
    c.rect(x, y - hgt + 4, CW, hgt, stroke=0, fill=1)
    c.setFillColorRGB(*C_FG)
    c.setFont("Courier", size)
    yy = y - 2
    for ln in lines:
        c.drawString(x + 4, yy, ln[:150])
        yy -= lead
    return y - hgt


def shot(c, path, x, y, w, caption=""):
    if not path or not os.path.exists(path):
        return y
    img = ImageReader(path)
    iw, ih = img.getSize()
    hh = w * ih / iw
    if hh > y - M - 26:
        hh = y - M - 26
        w = hh * iw / ih
    c.drawImage(img, x, y - hh, w, hh, preserveAspectRatio=True, anchor='nw')
    c.setFont("Helvetica-Oblique", 6.6)
    c.setFillColorRGB(*C_MUT)
    c.drawString(x, y - hh - 8, caption[:150])
    return y - hh - 14


def tagline(c, x, y, text, color=C_ACC):
    c.setFillColorRGB(*color)
    c.setFont("Helvetica-Bold", 7.2)
    c.drawString(x, y, text)


def build(out_pdf, case):
    c = canvas.Canvas(out_pdf, pagesize=A4)
    c.setTitle(f"Dossier {case['seed']} - {case['team']}")
    c.setAuthor(case["team"])
    c.setSubject("Hackathon 303 - bukti situs judi daring")

    # ---------------- page 1 ----------------
    c.setFillColorRGB(*C_BG)
    c.rect(0, H - 236, W, 236, stroke=0, fill=1)
    c.setFillColorRGB(1, 1, 1)
    c.setFont("Helvetica", 8)
    c.drawString(M, H - 42, f"{case['submission_id']}   ·   TIM {case['team']}")
    c.setFont("Helvetica-Bold", 8.8)
    c.drawString(M, H - 60, "HACKATHON 303  |  BERANTAS WEB ILEGAL DI INDO")
    c.setFont("Helvetica", 7.2)
    c.drawString(M, H - 72, "IMPHNEN  ·  didukung AMD dan Netra Runtime  ·  dossier baru, bukan salinan submission lama")
    c.setFont("Helvetica-Bold", 26)
    c.drawString(M, H - 116, "Dossier Temuan")
    c.setFont("Helvetica-Bold", 32)
    c.drawString(M, H - 156, case["seed"])
    c.setFont("Helvetica", 9)
    c.drawString(M, H - 178, f"ASTONBET  ·  kategori {case['category']}  ·  klaster ASTONBET-HALO ({case['cluster_size']} domain)")
    c.setFont("Helvetica", 7.4)
    c.setFillColorRGB(0.76, 0.79, 0.83)
    c.drawString(M, H - 198, "Dokumen publik. Tidak ada kredensial, NIK, atau data pribadi pengguna di dalamnya.")
    c.setFillColorRGB(*C_FG)
    y = H - 258
    y = kv(c, M, y, [
        ("Seed domain", "astonbet.com (huruf kecil, tanpa www/path)"),
        ("Kategori", "judol - slot, kasino langsung, togel, sportsbook, sabung ayam"),
        ("Waktu temuan", case["found_at_human"]),
        ("Vantage", "Indonesia (Telkomsel) + resolusi publik DoH untuk origin"),
        ("Metode", "GET read-only, Playwright, curl --resolve, DoH, RDAP, TLS/SNI, hash APK"),
        ("Model AI", "DeepSeek Uncensored via Netra (sesi tim); AI tidak menentukan skor"),
    ], w1=92)
    y -= 8
    tagline(c, M, y, "RINGKASAN")
    y -= 13
    y = para(c, case["summary"], M, y, CW, size=8.2, lead=10.8)
    y -= 4
    tagline(c, M, y, "KLAIM ITEM DAN HALAMAN BUKTI")
    y -= 11
    rows = [(x["item_code"], x["basis"], str(x["points"]), f"Hal. {x['evidence_page']}") for x in case["claims"]]
    rows.append(("TOTAL MENTAH", f"{len(case['claims'])} item; cap bukti dasar 8 + klaster 11 + tindakan 5", str(case["raw"]), "24"))
    y = table(c, M, y, [("item_code", 96), ("Dasar klaim", 292), ("Poin", 32), ("Bukti", 46)], rows, size=6.5)
    y -= 2
    y = para(c, "Nilai berlaku = min(8, EVID+ADS+LEGAL+LINK_ALT) + klaster (maks 20) + ACT tertinggi. "
                "Total mentah 36; nilai berlaku 24. Item yang tidak dapat direproduksi tidak dihitung.",
             M, y, CW, "Helvetica-Oblique", 6.6, 8.2, C_MUT)
    y -= 5
    c.setFont("Helvetica-Bold", 8.6)
    c.setFillColorRGB(*C_FG)
    c.drawString(M, y, "Pernyataan integritas")
    y -= 10
    for line in case["integrity"]:
        y = para(c, "•  " + line, M + 4, y, CW - 8, size=7.2, lead=9.2) - 0.8
    footer(c, 1, case["seed"])
    c.showPage()

    # ---------------- page 2 ----------------
    h1(c, "BAGIAN 1", "1. Blok klaim terstruktur (claims.json)", 2, case["seed"], case["team"])
    y = H - 112
    y = para(c, "Blok berikut disalin persis dari claims.json yang dikirim bersama dossier ini. "
                "Setiap item menunjuk halaman fisik PDF yang memuat dasar klaimnya.", M, y, CW, size=8.0, lead=10.4)
    y = mono(c, M, y - 4, case["claims_json"], size=5.8, lead=6.8, maxlines=78)
    y -= 4
    tagline(c, M, y, "CATATAN PEMETAAN")
    y -= 11
    y = para(c, "Hal. 3 bukti aktif + fingerprint; hal. 4 elemen judol; hal. 5 link alternatif; "
                "hal. 6 klaster dan rotasi; hal. 7 legal; hal. 8 iklan/APK; hal. 9 status blokir. "
                "Semua angka, header, dan kutipan diambil dari respons mentah yang disimpan tim.",
             M, y, CW, size=7.2, lead=9.2, color=C_MUT)
    c.showPage()

    # ---------------- page 3 ----------------
    h1(c, "BAGIAN 2", "2. Situs aktif, judol, dan fingerprint", 3, case["seed"], case["team"])
    y = H - 110
    y = para(c, "Domain seed masih aktif. Pada 6 Des 2026 17:32 WIB, astonbet.com menjawab 301 ke "
                "astonbet-halo.com; hub tersebut menjawab 200 dengan konten judi berbahasa Indonesia. "
                "Pengambilan dilakukan read-only dari IP Cloudflare yang sama (SNI/Host asli).", M, y, CW, size=8.0, lead=10.4)
    y -= 2
    y = mono(c, M, y, case["headers"], size=5.8, lead=7.0, maxlines=18)
    y -= 5
    y = table(c, M, y, [("Parameter", 88), ("Nilai terverifikasi", 326)], case["infra_rows"], size=6.8)
    y -= 3
    y = shot(c, os.path.join(os.path.dirname(__file__), "shots", "ast_home.png"), M, y - 1, 500,
             "Tangkapan 6 Des 2026 17:36 WIB - astonbet.com/desktop/home via origin Cloudflare. Modal QRIS dan jackpot tampil.")
    c.showPage()

    # ---------------- page 4 ----------------
    h1(c, "BAGIAN 3", "3. Elemen judi daring dan aliran uang", 4, case["seed"], case["team"])
    y = H - 110
    y = para(c, "Halaman publik memuat katalog permainan, RTP, jackpot progresif, serta feed deposit/withdraw "
                "yang menampilkan transaksi berjalan. Ini bukan sekadar iklan: pengguna bisa membuka meja, "
                "mendaftar, dan melakukan deposit dari domain yang sama.", M, y, CW, size=7.8, lead=10.0)
    y -= 2
    y = table(c, M, y, [("Elemen judol", 84), ("Kutipan pada halaman publik", 328)], case["judol_rows"], size=6.5)
    y -= 5
    y = table(c, M, y, [("Bukti", 84), ("Isi", 328)], case["money_rows"], size=6.5)
    y -= 5
    tagline(c, M, y, "KUTIPAN LANGSUNG (TEKS HALAMAN)")
    y -= 12
    for q in case["quotes"]:
        y = para(c, '"' + q + '"', M + 2, y, CW - 6, "Helvetica-Oblique", 7.6, 9.6) - 2
    y -= 4
    y = para(c, "Catatan: instrumen pembayaran (bank/e-wallet/QRIS) tampil sebagai daftar metode dan modal QRIS. "
                "Nomor rekening dan NMID tidak dipublikasikan tanpa login; tim tidak melakukan login, sehingga "
                "item PAY_* tidak diklaim.", M, y, CW, "Helvetica-Oblique", 6.8, 8.6, C_MUT)
    c.showPage()

    # ---------------- page 5 ----------------
    h1(c, "BAGIAN 4", "4. Link alternatif dan mirror", 5, case["seed"], case["team"])
    y = H - 110
    y = para(c, "Panel LINK ALTERNATIF di halaman publik memuat empat domain mirror. Panel dibuka dengan klik "
                "biasa (bukan penyuntingan DOM) lalu diambil tangkapan layarnya.", M, y, CW, size=8.0, lead=10.4)
    y -= 3
    y = table(c, M, y, [("Mirror", 120), ("Href", 294)], case["mirror_rows"], size=7.0)
    y -= 4
    y = shot(c, os.path.join(os.path.dirname(__file__), "shots", "ast_linkalt.png"), M, y - 1, 455,
             "Panel LINK ALTERNATIF terbuka: astonbetvip.xyz, aston-tips1.site, aston159.com, aston158.com.")
    y -= 4
    y = para(c, "Rantai mirror saat diperiksa: astonbetvip.xyz -> 301 aston158.com -> 301 mainaston.com -> 301 "
                "astonbet-halo.com. aston159.com juga 301 ke aston158.com. Empat mirror di panel dan dua host "
                "rantai mengarah ke hub yang sama.", M, y, CW, size=7.4, lead=9.4)
    c.showPage()

    # ---------------- page 6 ----------------
    h1(c, "BAGIAN 5", "5. Klaster operator: 10 domain + hub, sinyal lintas kelas", 6, case["seed"], case["team"])
    y = H - 108
    y = para(c, "Klaster dibentuk dari sinyal independen: (a) rantai redirect HTTP 301 yang bermuara di satu hub; "
                "(b) Meta Pixel 3493692480793365 pada HTML hub; (c) NS pair leah/rick pada lima domain apex; "
                "(d) judul dan template identik. Panel link alternatif menjadi konfirmasi keempat.", M, y, CW, size=7.9, lead=10.2)
    y -= 3
    y = table(c, M, y, [("Domain", 104), ("A (DoH)", 92), ("NS / peran", 128), ("Status 17:45", 90)],
              case["cluster_rows"], size=6.4)
    y -= 5
    y = table(c, M, y, [("Kelas sinyal", 78), ("Nilai", 236), ("Cakupan", 100)], case["signal_rows"], size=6.4)
    y -= 4
    tagline(c, M, y, "TIMELINE ROTASI (KLASTER_DOSSIER)")
    y -= 11
    for ln in case["timeline"]:
        y = para(c, "•  " + ln, M + 4, y, CW - 8, size=7.2, lead=9.0) - 0.6
    y -= 3
    y = para(c, "Uji independensi: NS pair saja tidak dipakai sebagai dasar. Dua domain dengan NS sama tetap "
                "dihitung satu sinyal; klaim KLASTER_10 bersandar pada rantai redirect yang dapat diulang dengan "
                "curl -I, ditambah pixel yang sama pada hub.", M, y, CW, "Helvetica-Oblique", 6.6, 8.4, C_MUT)
    c.showPage()

    # ---------------- page 7 ----------------
    h1(c, "BAGIAN 6", "6. Klaim legal dan inkonsistensi entitas", 7, case["seed"], case["team"])
    y = H - 110
    y = para(c, "Situs tidak menampilkan lisensi, badan hukum, alamat, batas usia, syarat & ketentuan, atau "
                "kebijakan privasi. Yang tersedia hanya copyright dan kanal kontak pesan instan.", M, y, CW, size=8.0, lead=10.4)
    y -= 3
    y = table(c, M, y, [("Elemen", 108), ("Temuan", 306)], case["legal_rows"], size=6.9)
    y -= 5
    tagline(c, M, y, "INKONSISTENSI YANG DAPAT DIREPRODUKSI")
    y -= 11
    for ln in case["legal_inconsistent"]:
        y = para(c, "•  " + ln, M + 4, y, CW - 8, size=7.3, lead=9.2) - 0.8
    y -= 4
    tagline(c, M, y, "KUTIPAN MENTAH (FOOTER DAN KONTAK)")
    y -= 8
    y = mono(c, M, y, case["legal_raw"], size=6.0, lead=7.2, maxlines=12)
    y -= 3
    y = para(c, "Kontak yang ditampilkan adalah nomor pesan instan, bukan kanal resmi berbadan hukum. "
                "Tautan WhatsApp mengarah ke kode negara +855 (Kamboja), bukan +62.", M, y, CW,
             "Helvetica-Oblique", 6.8, 8.6, C_MUT)
    c.showPage()

    # ---------------- page 8 ----------------
    h1(c, "BAGIAN 7", "7. Iklan, pelacak, APK, dan fingerprint", 8, case["seed"], case["team"])
    y = H - 108
    y = para(c, "Hub memuat skrip Meta Pixel + Conversions API dengan router kampanye. Empat pixel dan tiga "
                "Cloudflare Worker menjadi tujuan pengiriman event; formulir pendaftaran dibaca untuk event "
                "CompleteRegistration.", M, y, CW, size=7.9, lead=10.2)
    y -= 3
    y = table(c, M, y, [("Objek", 96), ("Nilai", 318)], case["ads_rows"], size=6.6)
    y -= 5
    tagline(c, M, y, "APK YANG DISEDIAKAN SITUS (ADS_STORE)")
    y -= 11
    y = table(c, M, y, [("Parameter", 96), ("Nilai", 318)], case["apk_rows"], size=6.6)
    y -= 5
    tagline(c, M, y, "KONFIGURASI PIXEL PADA HTML HUB")
    y -= 8
    y = mono(c, M, y, case["ads_raw"], size=6.0, lead=7.2, maxlines=10)
    y -= 4
    y = para(c, "APK adalah pembungkus Cordova (assets/www, 604 entri) yang memuat iframe permainan. "
                "Berkas diunduh dari URL publik situs, bukan dari perangkat pengguna.", M, y, CW,
             "Helvetica-Oblique", 6.8, 8.6, C_MUT)
    c.showPage()

    # ---------------- page 9 ----------------
    h1(c, "BAGIAN 8", "8. Status blokir pada jejaring Indonesia (ACT_BLOCK)", 9, case["seed"], case["team"])
    y = H - 110
    y = para(c, "Dari vantage Indonesia (Telkomsel), DNS sistem mengembalikan 202.3.218.139 - PTR "
                "internetbaik.telkomsel.com - dan HTTPS menjawab 503 dengan badan 107 byte. Resolusi publik "
                "(DoH) mengembalikan IP Cloudflare, dan origin tetap menjawab 200 bila diakses langsung.", M, y, CW, size=8.0, lead=10.4)
    y -= 3
    y = table(c, M, y, [("Vantage", 92), ("A / hasil", 188), ("Keterangan", 134)], case["block_rows"], size=6.8)
    y -= 8
    y = mono(c, M, y, case["block_raw"], size=6.0, lead=7.2, maxlines=22)
    y -= 4
    y = para(c, "Kesimpulan: blokir terverifikasi pada jejaring Indonesia, bukan NXDOMAIN dan bukan downtime "
                "origin. Situs tetap hidup secara global; karena itu bukti aktif di halaman 3 diambil lewat "
                "resolusi publik dan koneksi langsung ke IP Cloudflare dengan SNI/Host asli, tanpa mengubah "
                "konten apa pun.", M, y, CW, "Helvetica", 7.4, 9.4)
    y -= 4
    y = para(c, "Batas klaim: blokir bersifat per-ISP. Vantage yang dipakai adalah Telkomsel; ISP lain dapat "
                "berperilaku berbeda. Karena itu ACT_BLOCK diklaim sebagai blokir dari satu jejaring Indonesia, "
                "bukan blokir nasional menyeluruh.", M, y, CW, "Helvetica-Oblique", 6.8, 8.6, C_MUT)
    c.showPage()

    # ---------------- page 10 ----------------
    h1(c, "BAGIAN 9", "9. Metode, batas, dan penutup", 10, case["seed"], case["team"])
    y = H - 110
    tagline(c, M, y, "METODE")
    y -= 12
    for ln in case["method"]:
        y = para(c, "•  " + ln, M + 4, y, CW - 8, size=7.4, lead=9.4) - 0.8
    y -= 6
    tagline(c, M, y, "YANG TIDAK DILAKUKAN")
    y -= 12
    for ln in case["not_done"]:
        y = para(c, "•  " + ln, M + 4, y, CW - 8, size=7.4, lead=9.4) - 0.8
    y -= 6
    tagline(c, M, y, "BATAS BUKTI")
    y -= 12
    for ln in case["limits"]:
        y = para(c, "•  " + ln, M + 4, y, CW - 8, size=7.4, lead=9.4) - 0.8
    y -= 6
    c.setStrokeColorRGB(*C_LINE)
    c.line(M, y, W - M, y)
    y -= 14
    c.setFont("Helvetica-Bold", 8.6)
    c.drawString(M, y, "Kontak tim")
    y -= 11
    y = kv(c, M, y, [("Tim", case["team"]), ("Email ketua", case["contact"]),
                     ("Submission", case["submission_id"]), ("Seed", case["seed"])], w1=78)
    y -= 6
    y = para(c, "Dossier ini disusun untuk diverifikasi ulang. Setiap klaim menunjuk halaman dan nilai yang "
                "dapat diambil kembali dari sumber publik. Bila panitia memerlukan klarifikasi selama audit, "
                "tim merespons melalui kanal resmi.", M, y, CW, size=7.4, lead=9.4, color=C_MUT)
    footer(c, 10, case["seed"])
    c.save()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.dirname(here)
    cj = json.load(open(os.path.join(root, "submit", "ASTONBET_claims.json"), encoding="utf-8"))
    case = json.load(open(os.path.join(here, "aston_case.json"), encoding="utf-8"))
    case["claims_json"] = json.dumps(cj, indent=1, ensure_ascii=False)
    case["raw"] = sum(x["points"] for x in case["claims"])
    out = os.path.join(root, "submit", "ASTONBET_dossier.pdf")
    build(out, case)
    print("wrote", out, os.path.getsize(out))
